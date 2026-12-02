
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection


def hash_password(password):
    return generate_password_hash(password)


def verify_password(stored_hash, password):
    return check_password_hash(stored_hash, password)


def register_user(username, password):
    connection = get_db_connection()

    try:
        password_hash = hash_password(password)

        connection.execute(
            """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, 'user')
            """,
            (username, password_hash)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        return False

    finally:
        connection.close()


def get_user_by_username(username):
    connection = get_db_connection()

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        return user

    finally:
        connection.close()
