from flask import Flask, redirect, url_for, session
from config import Config
from models import db, User
from seed import seed_database


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Register MVC Blueprints (Controllers)
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.meals import meals_bp
    from routes.workouts import workouts_bp
    from routes.community import community_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(meals_bp)
    app.register_blueprint(workouts_bp)
    app.register_blueprint(community_bp)
    app.register_blueprint(admin_bp)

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
    app.run(debug=True)
