import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlmodel import col, func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import (
    Message,
    UseCase,
    UseCaseCreate,
    UseCasePublic,
    UseCasesPublic,
    UseCaseScoreResult,
    UseCaseStatus,
    UseCaseUpdate,
)
from app.scoring import score_use_case

router = APIRouter(prefix="/use-cases", tags=["use-cases"])


@router.get("/portfolio/summary", response_model=dict)
def portfolio_summary(session: SessionDep, current_user: CurrentUser) -> Any:
    """Get portfolio summary statistics."""
    if current_user.is_superuser:
        stmt = select(UseCase)
    else:
        stmt = select(UseCase).where(UseCase.owner_id == current_user.id)

    use_cases = session.exec(stmt).all()

    total = len(use_cases)
    pilot_count = sum(1 for uc in use_cases if uc.recommendation and uc.recommendation.value == "pilot")
    incubate_count = sum(1 for uc in use_cases if uc.recommendation and uc.recommendation.value == "incubate")
    defer_count = sum(1 for uc in use_cases if uc.recommendation and uc.recommendation.value == "defer")
    unscored = sum(1 for uc in use_cases if uc.recommendation is None)

    scored = [uc for uc in use_cases if uc.total_score is not None]
    avg_score = round(sum(uc.total_score for uc in scored) / len(scored), 2) if scored else None

    return {
        "total": total,
        "pilot": pilot_count,
        "incubate": incubate_count,
        "defer": defer_count,
        "unscored": unscored,
        "average_score": avg_score,
    }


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
    from datetime import datetime, timezone
    use_case.updated_at = datetime.now(timezone.utc)
    session.add(use_case)
    session.commit()
    session.refresh(use_case)

    return result
