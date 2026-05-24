import os
from flask import Flask
from .models import db


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    db_url = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(app.instance_path, 'summer.db')}",
    )
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)

    app.config.update(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me"),
        SQLALCHEMY_DATABASE_URI=db_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        FAMILY_PIN=os.environ.get("FAMILY_PIN", "webb2026"),
    )

    db.init_app(app)

    @app.context_processor
    def inject_static_version():
        """Cache-bust /static/style.css with its mtime so browser always pulls fresh."""
        css_path = os.path.join(app.static_folder, "style.css")
        try:
            return {"static_v": str(int(os.path.getmtime(css_path)))}
        except OSError:
            return {"static_v": "1"}

    from .blueprints.auth import bp as auth_bp
    from .blueprints.calendar import bp as calendar_bp
    from .blueprints.events import bp as events_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(calendar_bp)
    app.register_blueprint(events_bp, url_prefix="/events")

    with app.app_context():
        db.create_all()
        from .seed_data import seed_suggestions
        seed_suggestions()

    return app
