# Campus Library Desk Management System

A Flask web application for a campus library. Students can search the catalogue, borrow and return books, and track due dates and fines. Librarians can manage books, student accounts, and issue history.

## Features

- Separate student and librarian dashboards with role-based access.
- Catalogue search by title or author, with book availability and loan history.
- Loan limits, seven-day due dates, overdue fines, and stock updates when a book is returned.
- SQLite storage, password hashing, account lockout after repeated failed logins, and CSRF-protected forms.
- Pytest suite covering login, permissions, loan rules, copy counts, due dates, returns, fines, and account unlocking.

## Run locally on Windows

Requires Python 3.10 or newer. From the project directory:

1. Open `Campus_Library_Desk_Project/`.
2. Run `setup.bat` to install dependencies and create the demo database.
3. Run `run.bat` and open <http://127.0.0.1:5000>.

Run the tests from that directory with `python -m pytest`.

## Project files

- [Application source and full setup guide](Campus_Library_Desk_Project/README.md)
- [Project presentation](Campus_Library_Desk_Presentation.pptx)

This is a classroom demonstration. Change the demo credentials and set a unique `SECRET_KEY` before hosting it beyond localhost.
