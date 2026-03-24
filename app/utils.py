from __future__ import annotations

from typing import Dict

from .models import QuizAttempt, SimulationAction


RISKY_ACTIONS = {"click_link", "download_attachment", "reply"}


def calculate_click_rate(user_id: int, phase: str | None = None) -> float:
    query = SimulationAction.query.filter_by(user_id=user_id)
    if phase:
        query = query.filter_by(phase=phase)
    total = query.count()
    if total == 0:
        return 0.0
    risky = query.filter_by(was_risky=True).count()
    return round((risky / total) * 100, 2)


def calculate_risk_score(user_id: int) -> int:
    pre = QuizAttempt.query.filter_by(user_id=user_id, phase="pre").order_by(QuizAttempt.id.desc()).first()
    post = QuizAttempt.query.filter_by(user_id=user_id, phase="post").order_by(QuizAttempt.id.desc()).first()
    click_rate = calculate_click_rate(user_id)

    quiz_component = 50
    if post:
        quiz_component = max(0, 100 - int((post.score / post.total) * 100))
    elif pre:
        quiz_component = max(0, 100 - int((pre.score / pre.total) * 100))

    score = int((quiz_component * 0.6) + (click_rate * 0.4))
    return min(100, max(0, score))


def average_improvement() -> float:
    pre_attempts = QuizAttempt.query.filter_by(phase="pre").all()
    if not pre_attempts:
        return 0.0
    improvements = []
    for pre in pre_attempts:
        post = (
            QuizAttempt.query.filter_by(user_id=pre.user_id, phase="post")
            .order_by(QuizAttempt.id.desc())
            .first()
        )
        if post:
            improvements.append(((post.score - pre.score) / pre.total) * 100)
    if not improvements:
        return 0.0
    return round(sum(improvements) / len(improvements), 2)


def click_reduction_summary(user_id: int) -> Dict[str, float]:
    pre_rate = calculate_click_rate(user_id, "pre")
    post_rate = calculate_click_rate(user_id, "post")
    reduction = pre_rate - post_rate
    return {"pre_rate": pre_rate, "post_rate": post_rate, "reduction": round(reduction, 2)}
