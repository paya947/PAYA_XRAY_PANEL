#!/usr/bin/env python3
"""
PAYA XRAY PANEL - Offline admin password reset

Place this file in the project root, beside app.py.
Run:
    Linux:   ./venv/bin/python reset_admin.py
    Windows: venv\\Scripts\\python.exe reset_admin.py

The script updates only the password hash for the existing "admin" account.
It does not delete or recreate the database.
"""

from getpass import getpass
from pathlib import Path
import sys

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR))

try:
    from werkzeug.security import generate_password_hash
    from app import app, db, Admin
except Exception as exc:
    print("Could not load PAYA XRAY PANEL.")
    print("Make sure this file is beside app.py and run it with the panel virtual environment.")
    print(f"Details: {exc}")
    raise SystemExit(1)


def main():
    with app.app_context():
        admin = Admin.query.filter_by(username="admin").first()

        if admin is None:
            print('The "admin" account was not found. No changes were made.')
            raise SystemExit(1)

        password = getpass("New admin password (minimum 12 characters): ")
        confirmation = getpass("Confirm new admin password: ")

        if len(password) < 12:
            print("Password is too short. Use at least 12 characters.")
            raise SystemExit(1)

        if password != confirmation:
            print("Passwords do not match. No changes were made.")
            raise SystemExit(1)

        try:
            admin.password_hash = generate_password_hash(password)
            db.session.commit()
        except Exception:
            db.session.rollback()
            print("Password reset failed. No database changes were committed.")
            raise

        print('Success: the "admin" password has been reset.')


if __name__ == "__main__":
    main()
