from functools import wraps
from flask import abort, g, redirect, session, url_for
from werkzeug.security import check_password_hash
from extensions import db
from models import User
MAX_FAILED_ATTEMPTS = 3

def authenticate_user(username, password):
    """Check credentials and persist consecutive failed attempts."""
    user = User.query.filter_by(username=(username or "").strip()).first()
    if user is None:
        return None, "invalid"
    if user.is_locked:
        return user, "locked"
    if not check_password_hash(user.password_hash, password or ""):
        user.failed_attempts += 1
        if user.failed_attempts >= MAX_FAILED_ATTEMPTS:
            user.is_locked = True
        db.session.commit()
        return user, "locked" if user.is_locked else "invalid"
    user.failed_attempts = 0
    db.session.commit()
    return user, "success"

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            return redirect(url_for("auth_routes.login"))
        user = db.session.get(User, user_id)
        if user is None or user.is_locked:
            session.clear()
            return redirect(url_for("auth_routes.login"))
        g.current_user = user
        return view(*args, **kwargs)
    return wrapped

def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator

def librarian_required(view):
    return roles_required("librarian")(view)

def student_required(view):
    return roles_required("student")(view)
