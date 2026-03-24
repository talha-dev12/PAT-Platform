from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="employee")
    full_name = db.Column(db.String(120), nullable=False)
    job_title = db.Column(db.String(120), nullable=False)
    department = db.Column(db.String(120), nullable=False, default="Operations")

    quiz_attempts = db.relationship("QuizAttempt", backref="user", lazy=True)
    learning_progress = db.relationship("LearningProgress", backref="user", uselist=False)
    simulation_actions = db.relationship("SimulationAction", backref="user", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id: str):
    return User.query.get(int(user_id))


class QuizQuestion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_option = db.Column(db.String(1), nullable=False)
    explanation = db.Column(db.Text, nullable=False)


class QuizAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    phase = db.Column(db.String(10), nullable=False)  # pre or post
    score = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False, default=10)
    completed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    responses = db.relationship("QuizResponse", backref="attempt", lazy=True, cascade="all, delete-orphan")


class QuizResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("quiz_attempt.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("quiz_question.id"), nullable=False)
    selected_option = db.Column(db.String(1), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False)

    question = db.relationship("QuizQuestion")


class LearningProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    completed = db.Column(db.Boolean, default=False, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)


class PhishingScenario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    sender = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    body_html = db.Column(db.Text, nullable=False)
    is_phishing = db.Column(db.Boolean, nullable=False, default=True)
    indicator_1 = db.Column(db.String(255), nullable=False)
    indicator_2 = db.Column(db.String(255), nullable=False)
    indicator_3 = db.Column(db.String(255), nullable=False)
    explanation = db.Column(db.Text, nullable=False)

    actions = db.relationship("SimulationAction", backref="scenario", lazy=True)


class SimulationAction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    scenario_id = db.Column(db.Integer, db.ForeignKey("phishing_scenario.id"), nullable=False)
    phase = db.Column(db.String(10), nullable=False, default="pre")  # pre or post
    action = db.Column(db.String(30), nullable=False)
    was_risky = db.Column(db.Boolean, nullable=False)
    feedback = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class EvaluationRun(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ran_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    summary_json = db.Column(db.Text, nullable=False)
