
import sys
from pathlib import Path
from getpass import getpass

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import text
from apps.database import SessionLocal
from apps.services.security import hash_password, verify_password

EMAIL = "sriya@dispatchiq.com"


def reset_password():
    password = getpass("Enter your new password: ")
    confirm = getpass("Confirm your new password: ")

    if password != confirm:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Use at least 12 characters.")
        return

    if len(password.encode("utf-8")) > 72:
        print("Password must be at most 72 UTF-8 bytes.")
        return

    new_hash = hash_password(password)

    if not verify_password(password, new_hash):
        print("Password verification failed. No changes made.")
        return

    with SessionLocal() as db:
        with db.begin():
            result = db.execute(
                text("""
                    UPDATE users
                    SET password_hash = :password_hash
                    WHERE email = :email
                """),
                {
                    "password_hash": new_hash,
                    "email": EMAIL,
                }
            )

            if result.rowcount != 1:
                raise RuntimeError("Expected exactly one matching user.")

    print("Password reset successfully for the Operations Director account.")


if __name__ == "__main__":
    reset_password()
