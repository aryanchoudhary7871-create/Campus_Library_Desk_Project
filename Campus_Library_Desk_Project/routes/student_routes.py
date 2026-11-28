from datetime import date, datetime
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from extensions import db
from models import Book, Issue
from services.auth_service import student_required
from services.fine_service import current_fine
from services.issue_service import IssueError, displayed_fine, issue_book as issue_book_record, return_book as return_book_record

bp = Blueprint("student_routes", __name__, url_prefix="/student")

def _active_issues(user):
    return Issue.query.filter_by(user_id=user.id, status="Issued").order_by(Issue.due_date.asc()).all()

@bp.get("/dashboard")
@student_required
def dashboard():
    today = date.today()
    issues = _active_issues(g.current_user)
    overdue = [item for item in issues if item.due_date < today]
    due_soon = [item for item in issues if 0 <= (item.due_date - today).days <= 2]
    history = Issue.query.filter_by(user_id=g.current_user.id).all()
    outstanding = sum(
        item.fine if item.status == "Returned" else current_fine(item.due_date, today)
        for item in history if not item.fine_paid
    )
    return render_template("student_dashboard.html", issues=issues, overdue=overdue,
                           due_soon=due_soon, outstanding=outstanding, today=today, fine_for=displayed_fine)

@bp.get("/issue")
@student_required
def issue_page():
    books = Book.query.filter(Book.is_active.is_(True), Book.available_copies > 0).order_by(Book.title).all()
    return render_template("issue_book.html", books=books)

@bp.post("/issue")
@student_required
def issue_selected_book():
    try:
        book_id = int(request.form.get("book_id", ""))
        issue = issue_book_record(g.current_user, book_id)
        flash(f"'{issue.book.title}' issued. It is due {issue.due_date.strftime('%d %b %Y')}.", "success")
        return redirect(url_for("student_routes.my_books"))
    except (ValueError, IssueError) as error:
        flash(str(error) or "Select a valid book.", "danger")
        return redirect(url_for("student_routes.issue_page"))

@bp.get("/my-books")
@student_required
def my_books():
    issues = Issue.query.filter_by(user_id=g.current_user.id).order_by(Issue.issue_date.desc()).all()
    return render_template("my_books.html", issues=issues, today=date.today(), fine_for=displayed_fine)

@bp.post("/return/<int:issue_id>")
@student_required
def return_selected_book(issue_id):
    issue = db.session.get(Issue, issue_id)
    if issue is None:
        abort(404)
    try:
        raw_date = request.form.get("return_date", "")
        return_date = datetime.strptime(raw_date, "%Y-%m-%d").date() if raw_date else date.today()
        fine = return_book_record(issue, g.current_user, return_date)
        flash(f"Book returned. Fine: Rs. {fine}.", "success")
    except (ValueError, IssueError) as error:
        flash(str(error) or "Enter a valid return date.", "danger")
    return redirect(url_for("student_routes.my_books"))

@bp.get("/return")
@student_required
def return_page():
    return render_template("return_book.html", issues=_active_issues(g.current_user), today=date.today())
