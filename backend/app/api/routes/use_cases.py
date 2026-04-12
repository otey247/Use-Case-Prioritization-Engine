import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlalchemy import case
from sqlmodel import col, func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import (
    Message,
    Recommendation,
    UseCase,
    UseCaseCreate,
    UseCasePublic,
    UseCasesPublic,
    UseCasesPortfolioSummary,
    UseCaseScoreResult,
    UseCaseStatus,
    UseCaseUpdate,
)
from app.scoring import score_use_case

router = APIRouter(prefix="/use-cases", tags=["use-cases"])


@router.get("/portfolio/summary", response_model=UseCasesPortfolioSummary)
def portfolio_summary(
    session: SessionDep, current_user: CurrentUser
) -> UseCasesPortfolioSummary:
    """Get portfolio summary statistics."""
    summary_query = select(
        func.count(UseCase.id),
        func.sum(case((UseCase.recommendation == Recommendation.pilot, 1), else_=0)),
        func.sum(
            case((UseCase.recommendation == Recommendation.incubate, 1), else_=0)
        ),
        func.sum(case((UseCase.recommendation == Recommendation.defer, 1), else_=0)),
        func.sum(case((UseCase.recommendation.is_(None), 1), else_=0)),
        func.avg(UseCase.total_score),
    )

    if not current_user.is_superuser:
        summary_query = summary_query.where(UseCase.owner_id == current_user.id)

    total, pilot, incubate, defer, unscored, average_score = session.exec(
        summary_query
    ).one()

    rounded_average = round(average_score, 2) if average_score is not None else None
    return UseCasesPortfolioSummary(
        total=total or 0,
        pilot=pilot or 0,
        incubate=incubate or 0,
        defer=defer or 0,
        unscored=unscored or 0,
        average_score=rounded_average,
    )


@router.get("/", response_model=UseCasesPublic)
def read_use_cases(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
    status: UseCaseStatus | None = None,
) -> Any:
    """Retrieve use cases."""
    if current_user.is_superuser:
        count_stmt = select(func.count()).select_from(UseCase)
        stmt = select(UseCase).order_by(col(UseCase.created_at).desc())
        if status:
            count_stmt = count_stmt.where(UseCase.status == status)
            stmt = stmt.where(UseCase.status == status)
    else:
        count_stmt = (
            select(func.count())
            .select_from(UseCase)
            .where(UseCase.owner_id == current_user.id)
        )
        stmt = (
            select(UseCase)
            .where(UseCase.owner_id == current_user.id)
            .order_by(col(UseCase.created_at).desc())
        )
        if status:
            count_stmt = count_stmt.where(UseCase.status == status)
            stmt = stmt.where(UseCase.status == status)

    count = session.exec(count_stmt).one()
    use_cases = session.exec(stmt.offset(skip).limit(limit)).all()
    data = [UseCasePublic.model_validate(uc) for uc in use_cases]
    return UseCasesPublic(data=data, count=count)


@router.get("/{id}", response_model=UseCasePublic)
def read_use_case(session: SessionDep, current_user: CurrentUser, id: uuid.UUID) -> Any:
    """Get a use case by ID."""
    use_case = session.get(UseCase, id)
    if not use_case:
        raise HTTPException(status_code=404, detail="Use case not found")
    if not current_user.is_superuser and use_case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return use_case


@router.post("/", response_model=UseCasePublic)
def create_use_case(
    *, session: SessionDep, current_user: CurrentUser, use_case_in: UseCaseCreate
) -> Any:
    """Create a new use case (saved as draft)."""
    from app import crud
    return crud.create_use_case(session=session, use_case_in=use_case_in, owner_id=current_user.id)


@router.patch("/{id}", response_model=UseCasePublic)
def update_use_case(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    use_case_in: UseCaseUpdate,
) -> Any:
    """Update a use case."""
    use_case = session.get(UseCase, id)
    if not use_case:
        raise HTTPException(status_code=404, detail="Use case not found")
    if not current_user.is_superuser and use_case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    from app import crud
    return crud.update_use_case(session=session, db_use_case=use_case, use_case_in=use_case_in)


@router.delete("/{id}")
def delete_use_case(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    """Delete a use case."""
    use_case = session.get(UseCase, id)
    if not use_case:
        raise HTTPException(status_code=404, detail="Use case not found")
    if not current_user.is_superuser and use_case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    session.delete(use_case)
    session.commit()
    return Message(message="Use case deleted successfully")


@router.post("/{id}/score", response_model=UseCaseScoreResult)
def score_use_case_endpoint(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Any:
    """Score a use case and update its recommendation."""
    use_case = session.get(UseCase, id)
    if not use_case:
        raise HTTPException(status_code=404, detail="Use case not found")
    if not current_user.is_superuser and use_case.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")

    result = score_use_case(use_case)

    # Persist score results
    use_case.total_score = result.total_score
    use_case.recommendation = result.recommendation
    use_case.score_rationale = result.rationale
    if use_case.status == UseCaseStatus.draft:
        use_case.status = UseCaseStatus.submitted
    use_case.updated_at = datetime.now(timezone.utc)
    session.add(use_case)
    session.commit()
    session.refresh(use_case)

    return result
