from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import or_
from extensions import db
from models import Book, Issue
from services.auth_service import login_required, librarian_required

bp = Blueprint("book_routes", __name__)

@bp.get("/books")
@login_required
def catalogue():
    query = request.args.get("q", "").strip()
    books_query = Book.query.filter_by(is_active=True)
    if query:
        term = f"%{query}%"
        books_query = books_query.filter(or_(Book.title.ilike(term), Book.author.ilike(term)))
    books = books_query.order_by(Book.title.asc()).all()
    return render_template("catalogue.html", books=books, query=query)

@bp.post("/librarian/books")
@librarian_required
def add_book():
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    copies_text = request.form.get("total_copies", "")
    try:
        copies = int(copies_text)
    except (TypeError, ValueError):
        copies = 0
    if not title or not author or len(title) > 160 or len(author) > 120 or copies < 1:
        flash("Enter a valid title, author, and copy count of at least 1.", "danger")
        return redirect(url_for("librarian_routes.manage_books"))
    db.session.add(Book(title=title, author=author, total_copies=copies, available_copies=copies))
    db.session.commit()
    flash("Book added to the catalogue.", "success")
    return redirect(url_for("librarian_routes.manage_books"))

@bp.post("/librarian/books/<int:book_id>/edit")
@librarian_required
def edit_book(book_id):
    book = db.session.get(Book, book_id)
    if book is None:
        abort(404)
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    try:
        total = int(request.form.get("total_copies", ""))
    except (TypeError, ValueError):
        total = -1
    active_issues = Issue.query.filter_by(book_id=book.id, status="Issued").count()
    borrowed = book.total_copies - book.available_copies
    if not title or not author or len(title) > 160 or len(author) > 120 or total < max(1, borrowed):
        flash(f"Use valid details and set copies to at least the {borrowed} currently issued.", "danger")
        return redirect(url_for("librarian_routes.manage_books"))
    book.title, book.author = title, author
    book.total_copies = total
    book.available_copies = total - borrowed
    db.session.commit()
    flash("Book details updated.", "success")
    return redirect(url_for("librarian_routes.manage_books"))

@bp.post("/librarian/books/<int:book_id>/archive")
@librarian_required
def archive_book(book_id):
    book = db.session.get(Book, book_id)
    if book is None:
        abort(404)
    active = Issue.query.filter_by(book_id=book.id, status="Issued").count()
    if active:
        flash("Return all active copies before archiving this title.", "danger")
    else:
        book.is_active = False
        db.session.commit()
        flash("Book archived. Its transaction history remains in the database.", "success")
    return redirect(url_for("librarian_routes.manage_books"))

@bp.post("/librarian/books/<int:book_id>/restore")
@librarian_required
def restore_book(book_id):
    book = db.session.get(Book, book_id)
    if book is None:
        abort(404)
    book.is_active = True
    db.session.commit()
    flash("Book restored to the catalogue.", "success")
    return redirect(url_for("librarian_routes.manage_books"))
