import uuid

from app.models import Recommendation, UseCase, UseCaseStatus
from app.scoring import score_use_case


def make_use_case(**kwargs) -> UseCase:
    defaults = dict(
        id=uuid.uuid4(),
        title="Test",
        owner_id=uuid.uuid4(),
        status=UseCaseStatus.draft,
        feasibility_score=None,
        value_score=None,
        data_readiness_score=None,
        risk_score=None,
        strategic_fit_score=None,
    )
    defaults.update(kwargs)
    return UseCase(**defaults)


def test_pilot_recommendation():
    uc = make_use_case(
        feasibility_score=4,
        value_score=5,
        data_readiness_score=4,
        risk_score=2,  # low risk -> high adjusted score (6-2=4)
        strategic_fit_score=4,
    )
    result = score_use_case(uc)
    assert result.recommendation == Recommendation.pilot
    assert result.total_score >= 3.5


def test_defer_recommendation():
    uc = make_use_case(
        feasibility_score=1,
        value_score=1,
        data_readiness_score=1,
        risk_score=5,  # high risk -> low adjusted score (6-5=1)
        strategic_fit_score=1,
    )
    result = score_use_case(uc)
    assert result.recommendation == Recommendation.defer
    assert result.total_score < 2.5


def test_incubate_recommendation():
    uc = make_use_case(
        feasibility_score=3,
        value_score=3,
        data_readiness_score=2,
        risk_score=3,  # adjusted = 3
        strategic_fit_score=3,
    )
    result = score_use_case(uc)
    assert result.recommendation == Recommendation.incubate


def test_missing_dimensions():
    uc = make_use_case(
        feasibility_score=5,
        value_score=5,
        # data_readiness_score is None
        risk_score=1,
        strategic_fit_score=5,
    )
    result = score_use_case(uc)
    assert result.recommendation == Recommendation.incubate
    assert any("missing" in b.lower() for b in result.blockers)
    assert "data_readiness" not in result.dimension_scores


def test_risk_dimension_messaging_and_scores():
    uc = make_use_case(
        feasibility_score=4,
        value_score=4,
        data_readiness_score=4,
        risk_score=5,
        strategic_fit_score=4,
    )
    result = score_use_case(uc)
    assert result.dimension_scores == {
        "feasibility": 4.0,
        "value": 4.0,
        "data_readiness": 4.0,
        "risk": 1.0,
        "strategic_fit": 4.0,
    }
    assert any("High risk" in blocker for blocker in result.blockers)


def test_all_missing():
    uc = make_use_case()
    result = score_use_case(uc)
    assert result.total_score == 0.0
    assert result.recommendation == Recommendation.defer
