from flask import Flask, abort, g, redirect, render_template, session, url_for
from config import Config, INSTANCE_DIR
from extensions import csrf, db
from models import User
from routes.auth_routes import bp as auth_bp
from routes.book_routes import bp as book_bp
from routes.student_routes import bp as student_bp
from routes.librarian_routes import bp as librarian_bp

def create_app(test_config=None):
    app = Flask(__name__, instance_path=str(INSTANCE_DIR), instance_relative_config=False)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(librarian_bp)

    @app.before_request
    def load_current_user():
        user_id = session.get("user_id")
        g.current_user = db.session.get(User, user_id) if user_id else None
        if g.current_user is not None and g.current_user.is_locked:
            session.clear()
            g.current_user = None

    @app.context_processor
    def inject_current_user():
        return {"current_user": g.get("current_user")}

    @app.get("/")
    def index():
        if not g.current_user:
            return redirect(url_for("auth_routes.login"))
        endpoint = "librarian_routes.dashboard" if g.current_user.role == "librarian" else "student_routes.dashboard"
        return redirect(url_for(endpoint))

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.cli.command("init-db")
    def init_db_command():
        """Create tables without replacing existing records."""
        with app.app_context():
            db.create_all()
        print("Database tables are ready.")

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("error.html", code=403, message="You do not have permission to view this page."), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="The page or record could not be found."), 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return render_template("error.html", code=500, message="Something went wrong. Please try again."), 500

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=app.config.get("DEBUG", False))
