"""
Scoring engine for AI Use Case Prioritization.

Dimensions and weights:
- feasibility:    0.20
- value:          0.25
- data_readiness: 0.20
- risk:           0.20  (inverted: high risk = low score)
- strategic_fit:  0.15

Score ranges:
- Pilot:     >= 3.5
- Incubate:  >= 2.5
- Defer:     < 2.5
"""

from app.models import Recommendation, UseCase, UseCaseScoreResult

WEIGHTS = {
    "feasibility": 0.20,
    "value": 0.25,
    "data_readiness": 0.20,
    "risk": 0.20,
    "strategic_fit": 0.15,
}

PILOT_THRESHOLD = 3.5
INCUBATE_THRESHOLD = 2.5


def score_use_case(use_case: UseCase) -> UseCaseScoreResult:
    """Calculate weighted score and recommendation for a use case."""
    scores = {
        "feasibility": use_case.feasibility_score,
        "value": use_case.value_score,
        "data_readiness": use_case.data_readiness_score,
        "risk": use_case.risk_score,
        "strategic_fit": use_case.strategic_fit_score,
    }

    # Collect missing dimensions
    missing = [k for k, v in scores.items() if v is None]
    provided = {k: v for k, v in scores.items() if v is not None}

    # For risk: invert the score (high risk = low contribution)
    adjusted: dict[str, float] = {}
    for dim, val in provided.items():
        if val is not None:
            adjusted[dim] = (6.0 - val) if dim == "risk" else float(val)

    # Normalise weights to only provided dimensions
    provided_weights = {k: WEIGHTS[k] for k in adjusted}
    weight_sum = sum(provided_weights.values())

    if weight_sum == 0:
        total = 0.0
    else:
        total = sum(adjusted[k] * provided_weights[k] for k in adjusted) / weight_sum

    # Determine recommendation
    if total >= PILOT_THRESHOLD and not missing:
        recommendation = Recommendation.pilot
    elif total >= INCUBATE_THRESHOLD:
        recommendation = Recommendation.incubate
    else:
        recommendation = Recommendation.defer

    # Build rationale
    rationale_parts = []
    strengths = []
    blockers = []
    next_actions = []

    for dim, val in provided.items():
        label = dim.replace("_", " ")
        effective = adjusted[dim]
        if dim == "risk":
            if effective >= 4.0:
                strengths.append(
                    f"Low risk (raw score: {val}/5, adjusted: {effective:.1f}/5)"
                )
            elif effective <= 2.0:
                blockers.append(
                    f"High risk (raw score: {val}/5, adjusted: {effective:.1f}/5)"
                )
                next_actions.append("Mitigate key risks before re-scoring")
            continue
        if effective >= 4.0:
            strengths.append(f"Strong {label} (score: {val}/5)")
        elif effective <= 2.0:
            blockers.append(f"Weak {label} (score: {val}/5)")
            next_actions.append(f"Improve {label} before re-scoring")

    if missing:
        missing_labels = ", ".join(m.replace("_", " ") for m in missing)
        blockers.append(f"Missing evaluation data: {missing_labels}")
        next_actions.append("Complete all evaluation dimensions for a full score")

    if recommendation == Recommendation.pilot:
        rationale_parts.append(
            f"This use case scores {total:.2f}/5.0 and meets the threshold for piloting. "
            "It demonstrates sufficient readiness across all evaluated dimensions."
        )
    elif recommendation == Recommendation.incubate:
        rationale_parts.append(
            f"This use case scores {total:.2f}/5.0. It shows promise but has gaps that need "
            "to be resolved before committing to a pilot. Address the blockers and re-score."
        )
    else:
        rationale_parts.append(
            f"This use case scores {total:.2f}/5.0 and does not currently meet the minimum threshold. "
            "Significant improvements are needed before it can be recommended for piloting or incubation."
        )

    rationale = " ".join(rationale_parts)

    return UseCaseScoreResult(
        use_case_id=use_case.id,
        total_score=round(total, 2),
        recommendation=recommendation,
        rationale=rationale,
        dimension_scores=adjusted,
        blockers=blockers,
        strengths=strengths,
        next_actions=next_actions,
    )
