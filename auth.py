
import hashlib
import secrets

from database import get_connection


# ==================================================
# PASSWORD HASHING
# ==================================================

def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        310000
    )

    return salt + ":" + password_hash.hex()


# ==================================================
# PASSWORD VERIFICATION
# ==================================================

def verify_password(password, stored_hash):

    try:
        salt, original_hash = stored_hash.split(":")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            310000
        )

        return secrets.compare_digest(
            new_hash.hex(),
            original_hash
        )

    except (ValueError, TypeError):
        return False


# ==================================================
# USER REGISTRATION
# ==================================================

def register_user(name, email, password):

    if not name.strip():
        return False, "Please enter your name."

    if not email.strip():
        return False, "Please enter your email."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        password_hash = hash_password(password)

        query = """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (name.strip(), email.strip().lower(), password_hash)
        )

        connection.commit()

        return True, "Account created successfully!"

    except Exception as e:

        if connection:
            connection.rollback()

        if "1062" in str(e):
            return False, "An account with this email already exists."

        return False, f"Registration failed: {e}"

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==================================================
# USER LOGIN
# ==================================================

def login_user(email, password):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                id,
                name,
                email,
                password_hash,
                created_at
            FROM users
            WHERE email = %s
        """

        cursor.execute(
            query,
            (email.strip().lower(),)
        )

        user = cursor.fetchone()

        if user and verify_password(
            password,
            user["password_hash"]
        ):

            return {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "created_at": user["created_at"]
            }

        return None

    except Exception:
        return None

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
