
import sys
from pathlib import Path

from sqlalchemy import text

# Add backend to Python import path
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from apps.database import SessionLocal
from apps.services.security import hash_password, verify_password


EXPECTED_USERS = 5


def migrate_passwords():
    migrated = 0
    already_hashed = 0

    try:
        with SessionLocal() as db:
            with db.begin():
                users = db.execute(
                    text("""
                        SELECT user_id, password_hash
                        FROM users
                        ORDER BY user_id
                        FOR UPDATE
                    """)
                ).fetchall()

                if len(users) != EXPECTED_USERS:
                    raise RuntimeError(
                        f"Expected {EXPECTED_USERS} users, "
                        f"but found {len(users)}. Migration stopped."
                    )

                for user in users:
                    user_id = user.user_id
                    current_password = user.password_hash

                    if current_password.startswith(
                        ("$2a$", "$2b$", "$2y$")
                    ):
                        already_hashed += 1
                        continue

                    new_hash = hash_password(current_password)

                    if not verify_password(current_password, new_hash):
                        raise RuntimeError(
                            f"Password verification failed for user ID {user_id}."
                        )

                    db.execute(
                        text("""
                            UPDATE users
                            SET password_hash = :password_hash
                            WHERE user_id = :user_id
                        """),
                        {
                            "password_hash": new_hash,
                            "user_id": user_id,
                        }
                    )

                    migrated += 1

        print("Password migration completed successfully.")
        print(f"Accounts migrated: {migrated}")
        print(f"Already secured: {already_hashed}")
        print(f"Total accounts checked: {migrated + already_hashed}")

    except Exception as error:
        print("Password migration failed.")
        print(f"Reason: {error}")
        print("Database changes have been rolled back.")
        raise SystemExit(1)


if __name__ == "__main__":
    migrate_passwords()
