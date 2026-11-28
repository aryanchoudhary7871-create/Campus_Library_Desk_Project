from datetime import datetime, timezone
from extensions import db

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    failed_attempts = db.Column(db.Integer, nullable=False, default=0)
    is_locked = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    issues = db.relationship("Issue", back_populates="user", lazy="select")
    __table_args__ = (
        db.CheckConstraint("role IN ('student', 'librarian')", name="ck_user_role"),
        db.CheckConstraint("failed_attempts >= 0", name="ck_user_failed_attempts"),
    )

class Book(db.Model):
    __tablename__ = "books"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False, index=True)
    author = db.Column(db.String(120), nullable=False, index=True)
    total_copies = db.Column(db.Integer, nullable=False)
    available_copies = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    issues = db.relationship("Issue", back_populates="book", lazy="select")
    __table_args__ = (
        db.CheckConstraint("total_copies >= 0", name="ck_book_total_nonnegative"),
        db.CheckConstraint("available_copies >= 0", name="ck_book_available_nonnegative"),
        db.CheckConstraint("available_copies <= total_copies", name="ck_book_available_lte_total"),
    )

class Issue(db.Model):
    __tablename__ = "issues"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False, index=True)
    issue_date = db.Column(db.Date, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date, nullable=True)
    fine = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.String(20), nullable=False, default="Issued")
    fine_paid = db.Column(db.Boolean, nullable=False, default=False)
    user = db.relationship("User", back_populates="issues")
    book = db.relationship("Book", back_populates="issues")
    __table_args__ = (
        db.CheckConstraint("fine >= 0", name="ck_issue_fine_nonnegative"),
        db.CheckConstraint("status IN ('Issued', 'Returned')", name="ck_issue_status"),
    )
