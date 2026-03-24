from flask import Blueprint, redirect, url_for
from flask_login import current_user, login_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
@login_required
def index():
    if current_user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("employee.dashboard"))
