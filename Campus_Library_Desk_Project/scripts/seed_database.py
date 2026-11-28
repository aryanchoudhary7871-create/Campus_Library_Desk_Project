"""Create missing tables and insert repeatable demonstration records."""
from pathlib import Path
import sys

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from werkzeug.security import generate_password_hash
from app import create_app
from extensions import db
from models import Book, User

LIBRARIAN = ("librarian", "Library Desk Librarian", "librarian123")
STUDENTS = [
    ("student1", "Aarav Mehta"), ("student2", "Diya Sharma"),
    ("student3", "Kabir Patel"), ("student4", "Anaya Iyer"),
    ("student5", "Ishaan Rao"),
]
BOOKS = [
    ("The Alchemist", "Paulo Coelho", 4),
    ("To Kill a Mockingbird", "Harper Lee", 3),
    ("Pride and Prejudice", "Jane Austen", 3),
    ("The Great Gatsby", "F. Scott Fitzgerald", 2),
    ("1984", "George Orwell", 4),
    ("The Hobbit", "J. R. R. Tolkien", 3),
    ("Wings of Fire", "A. P. J. Abdul Kalam", 4),
    ("The Discovery of India", "Jawaharlal Nehru", 2),
    ("The White Tiger", "Aravind Adiga", 2),
    ("Malgudi Days", "R. K. Narayan", 3),
    ("A Brief History of Time", "Stephen Hawking", 2),
    ("Clean Code", "Robert C. Martin", 2),
    ("Python Crash Course", "Eric Matthes", 3),
    ("The Namesake", "Jhumpa Lahiri", 2),
    ("The Blue Umbrella", "Ruskin Bond", 3),
]

def seed():
    app = create_app()
    with app.app_context():
        db.create_all()
        username, full_name, password = LIBRARIAN
        if not User.query.filter_by(username=username).first():
            db.session.add(User(username=username, full_name=full_name,
                                password_hash=generate_password_hash(password), role="librarian"))
        for username, full_name in STUDENTS:
            if not User.query.filter_by(username=username).first():
                db.session.add(User(username=username, full_name=full_name,
                                    password_hash=generate_password_hash("student123"), role="student"))
        for title, author, count in BOOKS:
            if not Book.query.filter_by(title=title, author=author).first():
                db.session.add(Book(title=title, author=author,
                                    total_copies=count, available_copies=count))
        db.session.commit()
        print(f"Database ready: {User.query.count()} accounts, {Book.query.count()} books.")

if __name__ == "__main__":
    seed()
