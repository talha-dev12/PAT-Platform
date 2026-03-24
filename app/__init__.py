from flask import Flask, render_template

from .extensions import db, login_manager
from .seed import seed_initial_data


def create_app() -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config["SECRET_KEY"] = "pats-demo-secret-key"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pats.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from .models import User  # noqa: F401
    from .auth.routes import auth_bp
    from .main.routes import main_bp
    from .employee.routes import employee_bp
    from .admin.routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(admin_bp)

    @app.cli.command("init-db")
    def init_db_command() -> None:
        """Create database tables and seed all demo data."""
        db.drop_all()
        db.create_all()
        seed_initial_data()
        print("Database initialized and seeded.")

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return render_template("errors/500.html"), 500

    return app
