from datetime import datetime, timezone

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import (
    LearningProgress,
    PhishingScenario,
    QuizAttempt,
    QuizQuestion,
    QuizResponse,
    SimulationAction,
)
from ..utils import calculate_click_rate, calculate_risk_score, click_reduction_summary

employee_bp = Blueprint("employee", __name__, url_prefix="/employee")


def _employee_only():
    if current_user.role != "employee":
        flash("Access denied.", "danger")
        return False
    return True


@employee_bp.route("/dashboard")
@login_required
def dashboard():
    if not _employee_only():
        return redirect(url_for("main.index"))
    pre = QuizAttempt.query.filter_by(user_id=current_user.id, phase="pre").order_by(QuizAttempt.id.desc()).first()
    post = QuizAttempt.query.filter_by(user_id=current_user.id, phase="post").order_by(QuizAttempt.id.desc()).first()
    learning = LearningProgress.query.filter_by(user_id=current_user.id).first()
    actions = SimulationAction.query.filter_by(user_id=current_user.id).order_by(SimulationAction.id.desc()).limit(8).all()
    risk_score = calculate_risk_score(current_user.id)
    click_summary = click_reduction_summary(current_user.id)
    return render_template(
        "employee/dashboard.html",
        pre=pre,
        post=post,
        learning=learning,
        actions=actions,
        risk_score=risk_score,
        click_summary=click_summary,
    )


@employee_bp.route("/start-training")
@login_required
def start_training():
    if not _employee_only():
        return redirect(url_for("main.index"))
    return render_template("employee/start_training.html")


@employee_bp.route("/quiz/<phase>", methods=["GET", "POST"])
@login_required
def quiz(phase):
    if not _employee_only():
        return redirect(url_for("main.index"))
    if phase not in {"pre", "post"}:
        flash("Invalid quiz phase.", "danger")
        return redirect(url_for("employee.dashboard"))

    questions = QuizQuestion.query.order_by(QuizQuestion.id.asc()).all()
    if request.method == "POST":
        score = 0
        attempt = QuizAttempt(user_id=current_user.id, phase=phase, score=0, total=len(questions))
        db.session.add(attempt)
        db.session.flush()

        feedback_rows = []
        for q in questions:
            selected = request.form.get(f"q_{q.id}", "")
            is_correct = selected == q.correct_option
            if is_correct:
                score += 1
            feedback_rows.append({"q": q, "selected": selected, "is_correct": is_correct})
            db.session.add(
                QuizResponse(
                    attempt_id=attempt.id,
                    question_id=q.id,
                    selected_option=selected or "N",
                    is_correct=is_correct,
                )
            )
        attempt.score = score
        db.session.commit()
        flash(f"{phase.title()}-training quiz submitted. Score: {score}/{len(questions)}", "success")
        return render_template("employee/quiz_feedback.html", phase=phase, score=score, total=len(questions), feedback_rows=feedback_rows)

    return render_template("employee/quiz.html", phase=phase, questions=questions)


@employee_bp.route("/learning", methods=["GET", "POST"])
@login_required
def learning():
    if not _employee_only():
        return redirect(url_for("main.index"))
    progress = LearningProgress.query.filter_by(user_id=current_user.id).first()
    if request.method == "POST":
        progress.completed = True
        progress.completed_at = datetime.now(timezone.utc)
        db.session.commit()
        flash("Learning module marked as completed.", "success")
        return redirect(url_for("employee.simulations"))
    return render_template("employee/learning.html", progress=progress)


@employee_bp.route("/simulations")
@login_required
def simulations():
    if not _employee_only():
        return redirect(url_for("main.index"))
    scenarios = PhishingScenario.query.order_by(PhishingScenario.id.asc()).all()
    phase = request.args.get("phase", "pre")
    return render_template("employee/simulations.html", scenarios=scenarios, phase=phase)


@employee_bp.route("/scenario/<int:scenario_id>", methods=["GET", "POST"])
@login_required
def scenario_detail(scenario_id):
    if not _employee_only():
        return redirect(url_for("main.index"))
    scenario = PhishingScenario.query.get_or_404(scenario_id)
    phase = request.args.get("phase", "pre")
    if request.method == "POST":
        action = request.form.get("action")
        risky = action in {"click_link", "download_attachment", "reply"} and scenario.is_phishing
        feedback = _build_feedback(action, scenario, risky)
        db.session.add(
            SimulationAction(
                user_id=current_user.id,
                scenario_id=scenario.id,
                action=action,
                phase=phase,
                was_risky=risky,
                feedback=feedback,
            )
        )
        db.session.commit()
        flash("Simulation action recorded.", "success")
        return render_template("employee/scenario_result.html", scenario=scenario, feedback=feedback, action=action, risky=risky, phase=phase)
    return render_template("employee/scenario_detail.html", scenario=scenario, phase=phase)


@employee_bp.route("/results")
@login_required
def results():
    if not _employee_only():
        return redirect(url_for("main.index"))
    pre = QuizAttempt.query.filter_by(user_id=current_user.id, phase="pre").order_by(QuizAttempt.id.desc()).first()
    post = QuizAttempt.query.filter_by(user_id=current_user.id, phase="post").order_by(QuizAttempt.id.desc()).first()
    actions = SimulationAction.query.filter_by(user_id=current_user.id).order_by(SimulationAction.id.desc()).all()
    click_summary = click_reduction_summary(current_user.id)
    risk_score = calculate_risk_score(current_user.id)
    return render_template("employee/results.html", pre=pre, post=post, actions=actions, click_summary=click_summary, risk_score=risk_score)


def _build_feedback(action: str, scenario: PhishingScenario, risky: bool) -> str:
    if action == "open_email":
        return "Opening an email is neutral, but always review sender, tone, and links carefully."
    if risky:
        return f"Risky action detected. {scenario.explanation}"
    if action == "mark_safe" and not scenario.is_phishing:
        return "Correct. This appears to be a legitimate informational email."
    return f"Good caution. {scenario.explanation}"
