from datetime import date, timedelta
from extensions import db
from models import Book, Issue
from services.fine_service import calculate_fine, current_fine
MAX_ACTIVE_BOOKS = 3
LOAN_DAYS = 7

class IssueError(ValueError):
    pass

def issue_book(user, book_id, issue_date=None):
    """Create an issue and reserve a copy in one database transaction."""
    if user.role != "student":
        raise IssueError("Only students can issue books.")
    issue_day = issue_date or date.today()
    try:
        active_count = Issue.query.filter_by(user_id=user.id, status="Issued").count()
        if active_count >= MAX_ACTIVE_BOOKS:
            raise IssueError("You already hold the maximum of 3 books.")
        duplicate = Issue.query.filter_by(user_id=user.id, book_id=book_id, status="Issued").first()
        if duplicate:
            raise IssueError("You already have this book checked out.")
        book = db.session.get(Book, book_id)
        if book is None or not book.is_active:
            raise IssueError("That book is not available in the catalogue.")
        # The conditional SQL update protects the last copy from overlapping requests.
        changed = Book.query.filter(Book.id == book_id, Book.is_active.is_(True),
                                    Book.available_copies > 0).update(
            {Book.available_copies: Book.available_copies - 1}, synchronize_session=False)
        if changed != 1:
            raise IssueError("No copies are currently available.")
        issue = Issue(user_id=user.id, book_id=book_id, issue_date=issue_day,
                      due_date=issue_day + timedelta(days=LOAN_DAYS), status="Issued")
        db.session.add(issue)
        db.session.commit()
        return issue
    except Exception:
        db.session.rollback()
        raise

def return_book(issue, user, return_date=None):
    """Return a student's issue, save its fine and restore one available copy."""
    if issue.user_id != user.id:
        raise IssueError("You can only return books issued to your account.")
    if issue.status != "Issued" or issue.return_date is not None:
        raise IssueError("This book has already been returned.")
    returned_on = return_date or date.today()
    if returned_on < issue.issue_date:
        raise IssueError("Return date cannot be before the issue date.")
    if returned_on > date.today():
        raise IssueError("Return date cannot be in the future.")
    try:
        changed = Book.query.filter(Book.id == issue.book_id,
                                    Book.available_copies < Book.total_copies).update(
            {Book.available_copies: Book.available_copies + 1}, synchronize_session=False)
        if changed != 1:
            raise IssueError("The inventory count could not be restored.")
        _, fine = calculate_fine(issue.due_date, returned_on)
        issue.return_date = returned_on
        issue.fine = fine
        issue.status = "Returned"
        db.session.commit()
        return fine
    except Exception:
        db.session.rollback()
        raise

def displayed_fine(issue, as_of=None):
    """Show saved fines for returned books and today's estimate for open loans."""
    if issue.status == "Returned":
        return issue.fine
    return current_fine(issue.due_date, as_of)
