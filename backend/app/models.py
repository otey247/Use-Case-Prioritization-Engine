import enum
import uuid
from datetime import datetime, timezone

from pydantic import EmailStr
from sqlalchemy import DateTime
from sqlmodel import Field, Relationship, SQLModel


def get_datetime_utc() -> datetime:
    return datetime.now(timezone.utc)


# Shared properties
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


# Properties to receive via API on update, all are optional
class UserUpdate(UserBase):
    email: EmailStr | None = Field(default=None, max_length=255)  # type: ignore[assignment]
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


# Database model, database table inferred from class name
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    items: list["Item"] = Relationship(back_populates="owner", cascade_delete=True)
    use_cases: list["UseCase"] = Relationship(back_populates="owner", cascade_delete=True)


# Properties to return via API, id is always required
class UserPublic(UserBase):
    id: uuid.UUID
    created_at: datetime | None = None


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


# Shared properties
class ItemBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


# Properties to receive on item creation
class ItemCreate(ItemBase):
    pass


# Properties to receive on item update
class ItemUpdate(ItemBase):
    title: str | None = Field(default=None, min_length=1, max_length=255)  # type: ignore[assignment]


# Database model, database table inferred from class name
class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    owner: User | None = Relationship(back_populates="items")


# Properties to return via API, id is always required
class ItemPublic(ItemBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime | None = None


class ItemsPublic(SQLModel):
    data: list[ItemPublic]
    count: int


# Generic message
class Message(SQLModel):
    message: str


# JSON payload containing access token
class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


# Contents of JWT token
class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


# ---- UseCase enums ----

class UseCaseStatus(str, enum.Enum):
    draft = "draft"
    submitted = "submitted"
    under_review = "under_review"
    pilot = "pilot"
    incubating = "incubating"
    deferred = "deferred"
    archived = "archived"


class Recommendation(str, enum.Enum):
    pilot = "pilot"
    incubate = "incubate"
    defer = "defer"


# ---- UseCase models ----

class UseCaseBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    business_problem: str | None = Field(default=None, max_length=2000)
    proposed_solution: str | None = Field(default=None, max_length=2000)
    business_unit: str | None = Field(default=None, max_length=255)
    domain: str | None = Field(default=None, max_length=255)
    sponsor: str | None = Field(default=None, max_length=255)
    intended_users: str | None = Field(default=None, max_length=500)
    expected_outcomes: str | None = Field(default=None, max_length=1000)
    known_dependencies: str | None = Field(default=None, max_length=1000)
    data_needed: str | None = Field(default=None, max_length=1000)
    timeline_urgency: str | None = Field(default=None, max_length=255)
    # Evaluation inputs (1-5 scores set by submitter)
    feasibility_score: int | None = Field(default=None, ge=1, le=5)
    value_score: int | None = Field(default=None, ge=1, le=5)
    data_readiness_score: int | None = Field(default=None, ge=1, le=5)
    risk_score: int | None = Field(default=None, ge=1, le=5)
    strategic_fit_score: int | None = Field(default=None, ge=1, le=5)


class UseCaseCreate(UseCaseBase):
    pass


class UseCaseUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    business_problem: str | None = Field(default=None, max_length=2000)
    proposed_solution: str | None = Field(default=None, max_length=2000)
    business_unit: str | None = Field(default=None, max_length=255)
    domain: str | None = Field(default=None, max_length=255)
    sponsor: str | None = Field(default=None, max_length=255)
    intended_users: str | None = Field(default=None, max_length=500)
    expected_outcomes: str | None = Field(default=None, max_length=1000)
    known_dependencies: str | None = Field(default=None, max_length=1000)
    data_needed: str | None = Field(default=None, max_length=1000)
    timeline_urgency: str | None = Field(default=None, max_length=255)
    feasibility_score: int | None = Field(default=None, ge=1, le=5)
    value_score: int | None = Field(default=None, ge=1, le=5)
    data_readiness_score: int | None = Field(default=None, ge=1, le=5)
    risk_score: int | None = Field(default=None, ge=1, le=5)
    strategic_fit_score: int | None = Field(default=None, ge=1, le=5)
    status: UseCaseStatus | None = None


class UseCase(UseCaseBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    owner_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, ondelete="CASCADE")
    owner: User | None = Relationship(back_populates="use_cases")
    status: UseCaseStatus = Field(default=UseCaseStatus.draft)
    recommendation: Recommendation | None = Field(default=None)
    total_score: float | None = Field(default=None)
    score_rationale: str | None = Field(default=None, max_length=2000)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )


class UseCasePublic(UseCaseBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    status: UseCaseStatus
    recommendation: Recommendation | None = None
    total_score: float | None = None
    score_rationale: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class UseCasesPublic(SQLModel):
    data: list[UseCasePublic]
    count: int


class UseCasesPortfolioSummary(SQLModel):
    total: int
    pilot: int
    incubate: int
    defer: int
    unscored: int
    average_score: float | None = None


class UseCaseScoreResult(SQLModel):
    use_case_id: uuid.UUID
    total_score: float
    recommendation: Recommendation
    rationale: str
    dimension_scores: dict[str, float]
    blockers: list[str]
    strengths: list[str]
    next_actions: list[str]
