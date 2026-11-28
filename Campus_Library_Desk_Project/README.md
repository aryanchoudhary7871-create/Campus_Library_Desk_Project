# Campus Library Desk Management System

A web application for a campus library desk. Students can browse the catalogue, check out books, return books, and review due dates and fines. Librarians can maintain the book inventory, review all transactions, and manage student accounts.

## Problem statement

A paper register makes it difficult to keep availability counts accurate, track due dates, and find a student's transaction history. This application stores those records in a local SQLite database and presents separate workspaces for students and librarians.

## Objectives

- Replace paper checkout records with searchable digital transactions.
- Keep available copy counts synchronized with active loans.
- Apply the same seven-day loan period and fine rule to every return.
- Protect student and librarian pages with password-based authentication and role checks.
- Give librarians a direct way to maintain inventory and unlock student accounts.

## Technologies

Python 3, Flask, Flask-SQLAlchemy, SQLite, Werkzeug password hashing, Flask-WTF CSRF protection, Jinja2, HTML, CSS, JavaScript, and Bootstrap 5.

## Project structure

- app.py: Flask app factory, routes registration, shared error pages, and the init-db command.
- config.py and extensions.py: application settings and shared Flask extensions.
- models.py: User, Book, and Issue database tables.
- routes/: login, student, librarian, catalogue, and inventory endpoints.
- services/: authentication, issuing, return, and fine calculation rules.
- templates/: responsive Jinja2 pages.
- static/: application CSS and small confirmation script.
- scripts/seed_database.py: repeatable demo database setup.
- tests/: isolated pytest tests using an in-memory database.
- instance/library.db: local demo data created by setup.bat.
- presentation/Campus_Library_Desk_Presentation.pptx: editable project presentation.

## Setup and launch on Windows

1. Install Python 3.10 or newer and ensure the Python launcher is available.
2. Double-click setup.bat. It creates .venv, installs the packages in requirements.txt, and creates the database with demo users and books.
3. Double-click run.bat. It opens the application at http://127.0.0.1:5000.
4. To stop the server, return to its console and press Ctrl+C.

The setup script is safe to rerun. It creates missing seed records and does not replace an existing database or reset existing passwords.

## Demo logins

- Librarian: username librarian, password librarian123
- Student: username student1, password student123
- More student accounts: student2 through student5, each with password student123

These accounts are demonstration credentials. Change them before using the application with real student records.

## Database design

SQLite stores three required entities:

- users: unique username, Werkzeug password hash, full name, role, failed-attempt count, account-lock flag, and creation timestamp.
- books: title, author, total and available copies, creation timestamp, and an active flag. The active flag archives a title while preserving older transactions.
- issues: student and book foreign keys, issue date, due date, return date, fine, status, and fine-paid flag.

Relationships connect each issue to one student and one book. Database constraints limit roles and statuses and prevent negative copy counts. Archiving preserves historical issue records.

The database is initialized with the Flask command python -m flask --app app init-db. Demo users and books are added with python scripts/seed_database.py.

## Issuing and returning rules

- A student can hold up to three active loans and cannot hold the same title twice.
- The app reserves a copy with a conditional database update, then records the issue and the due date in one transaction.
- The due date is exactly seven days after the issue date.
- The Python fine rule is: late_days = max(0, return_date - due_date); fine = min(late_days × Rs. 2, Rs. 50).
- Returning a book saves its return date and fine, marks the transaction Returned, and restores one available copy.
- The return date must not precede the issue date or fall in the future.
- The student dashboard estimates a fine for a book that is still overdue. Returned fines remain in transaction history.

## Student dashboard

The student dashboard shows current loans, books due within two days, overdue loans, and outstanding fine totals. The catalogue can be searched by title or author. My books retains both active loans and completed return history.

## Librarian dashboard

The librarian dashboard summarizes titles, total copies, available copies, active loans, and overdue books. Manage books supports adding titles, editing details and copy totals, and archiving titles without active loans. Manage students supports account creation and unlocking locked accounts. Issue history shows active and returned transactions.

## Security notes

Passwords are stored as Werkzeug hashes. Login attempts lock an account after three consecutive failures. A librarian can clear the lock and reset the failed-attempt counter. All forms that change data use POST and include CSRF tokens. Protected routes check the role from the current database account. Session cookies use HttpOnly and SameSite settings.

The fallback SECRET_KEY is intended for a local classroom demonstration. Set a unique SECRET_KEY environment variable before hosting the application beyond localhost. Do not use demo credentials for real users.

## Tests

Install dependencies, then run pytest from the project folder. The test database is in memory and does not change instance/library.db. The suite covers login, lockouts, role restrictions, catalogue display, issue limits, duplicate loans, copy counts, due dates, return ownership, fine rules, and account unlocking.

## Viva notes

- Flask uses route functions to handle browser requests.
- SQLAlchemy models map Python classes to SQLite tables.
- A relationship lets a template show the book and student linked to an issue row.
- Werkzeug hashes and checks passwords rather than storing plain text.
- A Flask session remembers the authenticated user between requests.
- A conditional SQL update reserves a copy only when one remains available.
- Python datetime.date and timedelta calculate issue and due dates.
- pytest creates a separate in-memory database for each test app.
