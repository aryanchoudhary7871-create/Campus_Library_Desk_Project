from datetime import date, timedelta
import pytest
from werkzeug.security import generate_password_hash
from app import create_app
from extensions import db
from models import Book, Issue, User

@pytest.fixture()
def app():
    application = create_app({
        "TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test-secret",
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
    })
    with application.app_context():
        db.create_all()
        db.session.add_all([
            User(username="student1", full_name="Aarav Mehta", password_hash=generate_password_hash("student123"), role="student"),
            User(username="librarian", full_name="Library Librarian", password_hash=generate_password_hash("librarian123"), role="librarian"),
        ])
        db.session.add_all([
            Book(title="Python Basics", author="A. Writer", total_copies=4, available_copies=4),
            Book(title="Quiet Stories", author="B. Author", total_copies=2, available_copies=2),
            Book(title="Design Patterns", author="C. Author", total_copies=2, available_copies=2),
            Book(title="Modern Databases", author="D. Author", total_copies=1, available_copies=1),
        ])
        db.session.commit()
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()

def login(client, username="student1", password="student123"):
    return client.post("/login", data={"username": username, "password": password}, follow_redirects=True)

def test_successful_student_login(client):
    response = login(client)
    assert response.status_code == 200
    assert b"Good day, Aarav" in response.data

def test_successful_librarian_login(client):
    response = login(client, "librarian", "librarian123")
    assert response.status_code == 200
    assert b"Library overview" in response.data

def test_incorrect_password_increments_attempts(client, app):
    response = login(client, password="wrong-pass")
    assert b"incorrect" in response.data.lower()
    with app.app_context():
        assert db.session.scalar(db.select(User).where(User.username == "student1")).failed_attempts == 1

def test_account_locks_after_three_failed_attempts(client, app):
    for _ in range(3):
        response = client.post("/login", data={"username": "student1", "password": "wrong-pass"})
    assert b"account is locked" in response.data.lower()
    with app.app_context():
        user = db.session.scalar(db.select(User).where(User.username == "student1"))
        assert user.failed_attempts == 3 and user.is_locked

def test_successful_login_resets_failed_attempts(client, app):
    client.post("/login", data={"username": "student1", "password": "wrong-pass"})
    login(client)
    with app.app_context():
        assert db.session.scalar(db.select(User).where(User.username == "student1")).failed_attempts == 0

def test_unauthenticated_catalogue_redirects(client):
    response = client.get("/books")
    assert response.status_code == 302 and "/login" in response.headers["Location"]

def test_student_cannot_open_librarian_dashboard(client):
    login(client)
    assert client.get("/librarian/dashboard").status_code == 403

def test_catalogue_loads_books(client):
    login(client)
    response = client.get("/books")
    assert response.status_code == 200 and b"Python Basics" in response.data and b"Available" in response.data

def test_student_can_issue_available_book_and_copy_count_drops(client, app):
    login(client)
    response = client.post("/student/issue", data={"book_id": "1"}, follow_redirects=True)
    assert response.status_code == 200 and b"issued" in response.data.lower()
    with app.app_context():
        assert db.session.get(Book, 1).available_copies == 3
        assert db.session.scalar(db.select(Issue).where(Issue.user_id == 1, Issue.book_id == 1)) is not None

def test_due_date_is_seven_days_after_issue(client, app):
    login(client)
    client.post("/student/issue", data={"book_id": "1"})
    with app.app_context():
        issue = db.session.scalar(db.select(Issue))
        assert issue.due_date == issue.issue_date + timedelta(days=7)

def test_student_cannot_issue_same_book_twice(client, app):
    login(client)
    client.post("/student/issue", data={"book_id": "1"})
    response = client.post("/student/issue", data={"book_id": "1"}, follow_redirects=True)
    assert b"already have this book" in response.data.lower()
    with app.app_context():
        assert db.session.scalar(db.select(db.func.count()).select_from(Issue)) == 1
        assert db.session.get(Book, 1).available_copies == 3

def test_student_cannot_hold_more_than_three_books(client, app):
    login(client)
    for book_id in ("1", "2", "3"):
        client.post("/student/issue", data={"book_id": book_id})
    response = client.post("/student/issue", data={"book_id": "4"}, follow_redirects=True)
    assert b"maximum of 3 books" in response.data.lower()
    with app.app_context():
        assert db.session.scalar(db.select(db.func.count()).select_from(Issue).where(Issue.status == "Issued")) == 3

def test_book_with_zero_available_copies_cannot_be_issued(client, app):
    with app.app_context():
        db.session.get(Book, 1).available_copies = 0
        db.session.commit()
    login(client)
    response = client.post("/student/issue", data={"book_id": "1"}, follow_redirects=True)
    assert b"no copies" in response.data.lower()

def test_return_calculates_fine_and_restores_copy(client, app):
    login(client)
    client.post("/student/issue", data={"book_id": "1"})
    with app.app_context():
        issue = db.session.scalar(db.select(Issue))
        issue.due_date = date.today() - timedelta(days=3)
        db.session.commit()
        issue_id = issue.id
    response = client.post(f"/student/return/{issue_id}", data={"return_date": date.today().isoformat()}, follow_redirects=True)
    assert b"fine: rs. 6" in response.data.lower()
    with app.app_context():
        issue = db.session.get(Issue, issue_id)
        assert issue.status == "Returned" and issue.fine == 6 and issue.return_date == date.today()
        assert db.session.get(Book, 1).available_copies == 4

def test_return_on_due_date_has_no_fine(client, app):
    login(client)
    client.post("/student/issue", data={"book_id": "1"})
    with app.app_context():
        issue = db.session.scalar(db.select(Issue))
        issue.due_date = date.today()
        db.session.commit()
        issue_id = issue.id
    client.post(f"/student/return/{issue_id}", data={"return_date": date.today().isoformat()})
    with app.app_context():
        assert db.session.get(Issue, issue_id).fine == 0

def test_fine_is_capped_at_fifty(client, app):
    login(client)
    client.post("/student/issue", data={"book_id": "1"})
    with app.app_context():
        issue = db.session.scalar(db.select(Issue))
        issue.due_date = date.today() - timedelta(days=36)
        db.session.commit()
        issue_id = issue.id
    client.post(f"/student/return/{issue_id}", data={"return_date": date.today().isoformat()})
    with app.app_context():
        assert db.session.get(Issue, issue_id).fine == 50

def test_returned_book_cannot_be_returned_twice(client, app):
    login(client)
    client.post("/student/issue", data={"book_id": "1"})
    with app.app_context():
        issue = db.session.scalar(db.select(Issue))
        issue.due_date = date.today()
        db.session.commit()
        issue_id = issue.id
    data = {"return_date": date.today().isoformat()}
    client.post(f"/student/return/{issue_id}", data=data)
    response = client.post(f"/student/return/{issue_id}", data=data, follow_redirects=True)
    assert b"already been returned" in response.data.lower()
    with app.app_context():
        assert db.session.get(Book, 1).available_copies == 4

def test_student_cannot_return_another_users_issue(client, app):
    login(client)
    with app.app_context():
        second = User(username="student2", full_name="Second Student",
                      password_hash=generate_password_hash("student123"), role="student")
        db.session.add(second)
        db.session.flush()
        issue = Issue(user_id=second.id, book_id=2, issue_date=date.today(),
                      due_date=date.today() + timedelta(days=7))
        db.session.add(issue)
        db.session.commit()
        issue_id = issue.id
    response = client.post(f"/student/return/{issue_id}", data={"return_date": date.today().isoformat()}, follow_redirects=True)
    assert b"only return books issued to your account" in response.data.lower()

def test_librarian_can_unlock_student(client, app):
    with app.app_context():
        student = db.session.scalar(db.select(User).where(User.username == "student1"))
        student.is_locked = True
        student.failed_attempts = 3
        db.session.commit()
        student_id = student.id
    login(client, "librarian", "librarian123")
    client.post(f"/librarian/students/{student_id}/unlock")
    with app.app_context():
        student = db.session.get(User, student_id)
        assert not student.is_locked and student.failed_attempts == 0

