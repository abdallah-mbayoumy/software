import os
from flask import Flask, redirect, url_for, session
from config import CONFIG_MAP, DevelopmentConfig
from models import db, User
from seed import seed_database


def create_app(config_name=None, test_config=None):
    """Application Factory (Bonus 1B) supporting development, testing, and production configs."""
    app = Flask(__name__)

    env_name = (config_name or os.environ.get("FLASK_CONFIG", "development")).lower()
    config_cls = CONFIG_MAP.get(env_name, DevelopmentConfig)
    app.config.from_object(config_cls)
    app.config["ENV_NAME"] = env_name

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    # Register MVC Blueprints (Bonus 1A)
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.meals import meals_bp
    from routes.workouts import workouts_bp
    from routes.routines import routines_bp
    from routes.community import community_bp
    from routes.admin import admin_bp
    from routes.tools import tools_bp
    from routes.wellness import wellness_bp
    from routes.achievements import achievements_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(meals_bp)
    app.register_blueprint(workouts_bp)
    app.register_blueprint(routines_bp)
    app.register_blueprint(community_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(tools_bp)
    app.register_blueprint(wellness_bp)
    app.register_blueprint(achievements_bp)

    @app.context_processor
    def inject_current_user():
        user_id = session.get("user_id")
        current_user = db.session.get(User, user_id) if user_id else None
        return {"current_user": current_user}

    @app.route("/")
    def index():
        if "user_id" in session:
            return redirect(url_for("dashboard.home"))
        return redirect(url_for("auth.login"))

    with app.app_context():
        db.create_all()
        seed_database()

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
