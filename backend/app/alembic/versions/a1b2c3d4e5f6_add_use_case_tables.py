"""Add use case tables

Revision ID: a1b2c3d4e5f6
Revises: 1a31ce608336
Create Date: 2026-04-12 20:00:00.000000

"""
import sqlalchemy as sa
import sqlmodel.sql.sqltypes
from alembic import op

revision = "a1b2c3d4e5f6"
down_revision = "1a31ce608336"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "usecase",
        sa.Column("title", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=False),
        sa.Column("business_problem", sqlmodel.sql.sqltypes.AutoString(length=2000), nullable=True),
        sa.Column("proposed_solution", sqlmodel.sql.sqltypes.AutoString(length=2000), nullable=True),
        sa.Column("business_unit", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True),
        sa.Column("domain", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True),
        sa.Column("sponsor", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True),
        sa.Column("intended_users", sqlmodel.sql.sqltypes.AutoString(length=500), nullable=True),
        sa.Column("expected_outcomes", sqlmodel.sql.sqltypes.AutoString(length=1000), nullable=True),
        sa.Column("known_dependencies", sqlmodel.sql.sqltypes.AutoString(length=1000), nullable=True),
        sa.Column("data_needed", sqlmodel.sql.sqltypes.AutoString(length=1000), nullable=True),
        sa.Column("timeline_urgency", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True),
        sa.Column("feasibility_score", sa.Integer(), nullable=True),
        sa.Column("value_score", sa.Integer(), nullable=True),
        sa.Column("data_readiness_score", sa.Integer(), nullable=True),
        sa.Column("risk_score", sa.Integer(), nullable=True),
        sa.Column("strategic_fit_score", sa.Integer(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("status", sqlmodel.sql.sqltypes.AutoString(), nullable=False, server_default="draft"),
        sa.Column("recommendation", sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column("total_score", sa.Float(), nullable=True),
        sa.Column("score_rationale", sqlmodel.sql.sqltypes.AutoString(length=2000), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["owner_id"], ["user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("usecase")
