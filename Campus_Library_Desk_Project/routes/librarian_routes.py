from datetime import date
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy import func
from werkzeug.security import generate_password_hash
from extensions import db
from models import Book, Issue, User
from services.auth_service import librarian_required
from services.fine_service import current_fine
from services.issue_service import displayed_fine

bp = Blueprint("librarian_routes", __name__, url_prefix="/librarian")

@bp.get("/dashboard")
@librarian_required
def dashboard():
    active_books = Book.query.filter_by(is_active=True)
    total_books = active_books.count()
    total_copies = db.session.query(func.coalesce(func.sum(Book.total_copies), 0)).filter_by(is_active=True).scalar()
    available = db.session.query(func.coalesce(func.sum(Book.available_copies), 0)).filter_by(is_active=True).scalar()
    students = User.query.filter_by(role="student").count()
    active_issues = Issue.query.filter_by(status="Issued").all()
    overdue = sum(1 for issue in active_issues if issue.due_date < date.today())
    return render_template("librarian_dashboard.html", total_books=total_books, total_copies=total_copies,
                           available=available, issued=len(active_issues), students=students, overdue=overdue)

@bp.get("/issues")
@librarian_required
def all_issues():
    issues = Issue.query.order_by(Issue.issue_date.desc(), Issue.id.desc()).all()
    return render_template("all_issued_books.html", issues=issues, today=date.today(), fine_for=displayed_fine)

@bp.route("/books", methods=["GET"])
@librarian_required
def manage_books():
    books = Book.query.order_by(Book.is_active.desc(), Book.title.asc()).all()
    active_by_book = {book.id: Issue.query.filter_by(book_id=book.id, status="Issued").count() for book in books}
    return render_template("manage_books.html", books=books, active_by_book=active_by_book)

@bp.get("/students")
@librarian_required
def manage_students():
    students = User.query.filter_by(role="student").order_by(User.full_name.asc()).all()
    return render_template("manage_students.html", students=students)

@bp.post("/students")
@librarian_required
def add_student():
    username = request.form.get("username", "").strip()
    full_name = request.form.get("full_name", "").strip()
    password = request.form.get("password", "")
    if not username or len(username) > 40 or not full_name or len(full_name) > 100 or len(password) < 8:
        flash("Enter a username and full name, with a password of at least 8 characters.", "danger")
        return redirect(url_for("librarian_routes.manage_students"))
    if User.query.filter_by(username=username).first():
        flash("That username is already in use.", "danger")
        return redirect(url_for("librarian_routes.manage_students"))
    db.session.add(User(username=username, full_name=full_name, password_hash=generate_password_hash(password),
                        role="student"))
    db.session.commit()
    flash("Student account created.", "success")
    return redirect(url_for("librarian_routes.manage_students"))

@bp.post("/students/<int:user_id>/unlock")
@librarian_required
def unlock_student(user_id):
    student = db.session.get(User, user_id)
    if student is None or student.role != "student":
        abort(404)
    student.is_locked = False
    student.failed_attempts = 0
    db.session.commit()
    flash(f"{student.full_name}'s account is unlocked.", "success")
    return redirect(url_for("librarian_routes.manage_students"))
