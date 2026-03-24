import json

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import EvaluationRun, PhishingScenario, QuizAttempt, SimulationAction, User
from ..seed import run_evaluation_mode
from ..utils import calculate_click_rate, calculate_risk_score

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _admin_only():
    if current_user.role != "admin":
        flash("Admin access required.", "danger")
        return False
    return True


@admin_bp.route("/dashboard")
@login_required
def dashboard():
    if not _admin_only():
        return redirect(url_for("main.index"))

    employees = User.query.filter_by(role="employee").all()
    pre_scores = []
    post_scores = []
    users_stats = []
    for user in employees:
        pre = QuizAttempt.query.filter_by(user_id=user.id, phase="pre").order_by(QuizAttempt.id.desc()).first()
        post = QuizAttempt.query.filter_by(user_id=user.id, phase="post").order_by(QuizAttempt.id.desc()).first()
        pre_scores.append(pre.score if pre else 0)
        post_scores.append(post.score if post else 0)
        users_stats.append(
            {
                "user": user,
                "pre": pre.score if pre else None,
                "post": post.score if post else None,
                "click_pre": calculate_click_rate(user.id, "pre"),
                "click_post": calculate_click_rate(user.id, "post"),
                "risk": calculate_risk_score(user.id),
            }
        )

    avg_pre = round(sum(pre_scores) / len(pre_scores), 2) if pre_scores else 0
    avg_post = round(sum(post_scores) / len(post_scores), 2) if post_scores else 0
    improvement = round(((avg_post - avg_pre) / 10) * 100, 2) if avg_pre else 0

    pre_actions = SimulationAction.query.filter_by(phase="pre").all()
    post_actions = SimulationAction.query.filter_by(phase="post").all()
    pre_click_rate = round((sum(1 for a in pre_actions if a.was_risky) / len(pre_actions)) * 100, 2) if pre_actions else 0
    post_click_rate = round((sum(1 for a in post_actions if a.was_risky) / len(post_actions)) * 100, 2) if post_actions else 0

    chart_payload = {
        "labels": [u["user"].username for u in users_stats],
        "preScores": pre_scores,
        "postScores": post_scores,
        "clickRates": [u["click_post"] for u in users_stats],
    }

    # Per-scenario analytics are useful in Chapter 5 to identify which phishing
    # pattern remains risky after training.
    scenario_rows = []
    for scenario in PhishingScenario.query.order_by(PhishingScenario.id.asc()).all():
        pre_total = SimulationAction.query.filter_by(scenario_id=scenario.id, phase="pre").count()
        pre_risky = (
            SimulationAction.query.filter_by(scenario_id=scenario.id, phase="pre", was_risky=True).count()
        )
        post_total = SimulationAction.query.filter_by(scenario_id=scenario.id, phase="post").count()
        post_risky = (
            SimulationAction.query.filter_by(scenario_id=scenario.id, phase="post", was_risky=True).count()
        )
        pre_rate = round((pre_risky / pre_total) * 100, 2) if pre_total else 0
        post_rate = round((post_risky / post_total) * 100, 2) if post_total else 0
        scenario_rows.append(
            {
                "title": scenario.title,
                "category": scenario.category,
                "pre_rate": pre_rate,
                "post_rate": post_rate,
                "reduction": round(pre_rate - post_rate, 2),
            }
        )

    scenario_chart_payload = {
        "labels": [row["title"] for row in scenario_rows],
        "preRates": [row["pre_rate"] for row in scenario_rows],
        "postRates": [row["post_rate"] for row in scenario_rows],
    }

    return render_template(
        "admin/dashboard.html",
        users_stats=users_stats,
        avg_pre=avg_pre,
        avg_post=avg_post,
        improvement=improvement,
        pre_click_rate=pre_click_rate,
        post_click_rate=post_click_rate,
        chart_payload=json.dumps(chart_payload),
        scenario_rows=scenario_rows,
        scenario_chart_payload=json.dumps(scenario_chart_payload),
    )


@admin_bp.route("/user/<int:user_id>")
@login_required
def user_detail(user_id):
    if not _admin_only():
        return redirect(url_for("main.index"))
    user = User.query.get_or_404(user_id)
    attempts = QuizAttempt.query.filter_by(user_id=user.id).order_by(QuizAttempt.completed_at.desc()).all()
    actions = SimulationAction.query.filter_by(user_id=user.id).order_by(SimulationAction.created_at.desc()).all()
    return render_template("admin/user_detail.html", user=user, attempts=attempts, actions=actions)


@admin_bp.route("/run-evaluation")
@login_required
def run_evaluation():
    if not _admin_only():
        return redirect(url_for("main.index"))
    summary = run_evaluation_mode()
    db.session.add(EvaluationRun(summary_json=json.dumps(summary)))
    db.session.commit()
    flash("Evaluation mode executed for all fictional employees.", "success")
    return redirect(url_for("admin.evaluation_results"))


@admin_bp.route("/evaluation-results")
@login_required
def evaluation_results():
    if not _admin_only():
        return redirect(url_for("main.index"))
    latest = EvaluationRun.query.order_by(EvaluationRun.id.desc()).first()
    summary = json.loads(latest.summary_json) if latest else {}
    return render_template("admin/evaluation_results.html", summary=summary, latest=latest)


@admin_bp.route("/printable-report")
@login_required
def printable_report():
    if not _admin_only():
        return redirect(url_for("main.index"))
    employees = User.query.filter_by(role="employee").all()
    rows = []
    for user in employees:
        pre = QuizAttempt.query.filter_by(user_id=user.id, phase="pre").order_by(QuizAttempt.id.desc()).first()
        post = QuizAttempt.query.filter_by(user_id=user.id, phase="post").order_by(QuizAttempt.id.desc()).first()
        rows.append(
            {
                "name": user.full_name,
                "title": user.job_title,
                "pre": pre.score if pre else 0,
                "post": post.score if post else 0,
                "click_pre": calculate_click_rate(user.id, "pre"),
                "click_post": calculate_click_rate(user.id, "post"),
            }
        )
    return render_template("admin/printable_report.html", rows=rows)
