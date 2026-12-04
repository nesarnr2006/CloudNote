
import streamlit as st
import cloudinary
import cloudinary.api
import cloudinary.uploader

from database import get_connection
from cloudinary_config import configure_cloudinary
from auth import register_user, login_user


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CloudNote",
    page_icon="☁️",
    layout="wide"
)


# ==================================================
# SESSION STATE
# ==================================================

if "user" not in st.session_state:
    st.session_state.user = None


# ==================================================
# APPLICATION HEADER
# ==================================================

st.title("☁️ CloudNote")
st.subheader("Cloud-Based Student File & Notes Manager")

st.write(
    "Upload, manage and access your academic documents from anywhere."
)

st.divider()


# ==================================================
# LOGIN AND REGISTRATION
# ==================================================

if st.session_state.user is None:

    login_tab, register_tab = st.tabs(
        ["🔐 Login", "📝 Register"]
    )

    # --------------------------------------------------
    # LOGIN
    # --------------------------------------------------

    with login_tab:

        st.header("Login to CloudNote")

        with st.form("login_form"):

            login_email = st.text_input("Email Address")

            login_password = st.text_input(
                "Password",
                type="password"
            )

            login_submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_submitted:

            if not login_email.strip() or not login_password:
                st.warning("Please enter your email and password.")

            else:

                user = login_user(
                    login_email,
                    login_password
                )

                if user:
                    st.session_state.user = user
                    st.success("Login successful!")
                    st.rerun()

                else:
                    st.error(
                        "Invalid email or password. Please try again."
                    )

    # --------------------------------------------------
    # REGISTRATION
    # --------------------------------------------------

    with register_tab:

        st.header("Create a CloudNote Account")

        with st.form("register_form"):

            register_name = st.text_input("Full Name")

            register_email = st.text_input("Email Address")

            register_password = st.text_input(
                "Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if register_submitted:

            if register_password != confirm_password:
                st.error("Passwords do not match.")

            else:

                connection = None
                cursor = None

                try:
                    # Check whether this is the first account.
                    connection = get_connection()
                    cursor = connection.cursor()

                    cursor.execute(
                        "SELECT COUNT(*) FROM users"
                    )

                    user_count = cursor.fetchone()[0]
                    is_first_user = user_count == 0

                    cursor.close()
                    cursor = None

                    connection.close()
                    connection = None

                    # Register the new user.
                    success, message = register_user(
                        register_name,
                        register_email,
                        register_password
                    )

                    if success:

                        st.success(message)

                        # Assign older unowned documents
                        # to the first registered account.
                        if is_first_user:

                            connection = get_connection()
                            cursor = connection.cursor()

                            cursor.execute(
                                """
                                SELECT id
                                FROM users
                                WHERE email = %s
                                """,
                                (register_email.strip().lower(),)
                            )

                            new_user = cursor.fetchone()

                            if new_user:

                                cursor.execute(
                                    """
                                    UPDATE documents
                                    SET user_id = %s
                                    WHERE user_id IS NULL
                                    """,
                                    (new_user[0],)
                                )

                                migrated_count = cursor.rowcount
                                connection.commit()

                                st.info(
                                    f"{migrated_count} existing document(s) "
                                    "assigned to your account."
                                )

                            cursor.close()
                            cursor = None

                            connection.close()
                            connection = None

                        st.info(
                            "Your account is ready. Please log in."
                        )

                    else:
                        st.error(message)

                except Exception as e:

                    if connection:
                        connection.rollback()

                    st.error(
                        f"Registration process failed: {e}"
                    )

                finally:

                    if cursor:
                        cursor.close()

                    if connection and connection.is_connected():
                        connection.close()

    st.stop()


# ==================================================
# LOGGED-IN USER INFORMATION
# ==================================================

user = st.session_state.user


# ==================================================
# ACCOUNT STATISTICS
# ==================================================

account_stats = {
    "total_documents": 0,
    "total_subjects": 0
}

try:

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            COUNT(*) AS total_documents,
            COUNT(DISTINCT subject) AS total_subjects
        FROM documents
        WHERE user_id = %s
        """,
        (user["id"],)
    )

    account_stats = cursor.fetchone()

    cursor.close()
    connection.close()

except Exception as e:
    st.error(f"Unable to load account statistics: {e}")


# ==================================================
# SIDEBAR ACCOUNT PROFILE
# ==================================================

st.sidebar.title("👤 My Account")

st.sidebar.write(f"Welcome, **{user['name']}**")

st.sidebar.caption(user["email"])

with st.sidebar.expander("Account Details"):

    st.write("**Name:**", user["name"])

    st.write("**Email:**", user["email"])

    st.write(
        "**Joined:**",
        user["created_at"].strftime("%d %B %Y")
    )

    st.write(
        "**Account ID:**",
        user["id"]
    )

    st.divider()

    st.write(
        "**My Documents:**",
        account_stats["total_documents"]
    )

    st.write(
        "**My Subjects:**",
        account_stats["total_subjects"]
    )


# ==================================================
# LOGOUT
# ==================================================

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    st.session_state.user = None
    st.rerun()


# ==================================================
# SERVICE CONNECTIONS
# ==================================================

st.header("☁️ Service Status")

try:
    configure_cloudinary()
    cloudinary.api.ping()

    st.success("Cloudinary Connected Successfully!")

except Exception as e:
    st.error(f"Cloudinary Connection Failed: {e}")
    st.stop()

try:
    connection = get_connection()

    if connection.is_connected():
        st.success("MySQL Database Connected Successfully!")

    connection.close()

except Exception as e:
    st.error(f"MySQL Connection Failed: {e}")
    st.stop()

st.divider()


# ==================================================
# DOCUMENT UPLOAD SECTION
# ==================================================

st.header("📤 Upload Documents")

subject = st.text_input("Enter Subject Name")

uploaded_file = st.file_uploader(
    "Choose a document (Maximum 5 MB)",
    type=["pdf", "docx", "doc", "txt", "pptx", "ppt"]
)

if st.button("Upload Document"):

    if not subject.strip():
        st.warning("Please enter a subject name.")

    elif uploaded_file is None:
        st.warning("Please select a document.")

    elif uploaded_file.size > 5 * 1024 * 1024:
        st.error(
            "File size exceeds the 5 MB limit. "
            "Please choose a smaller file."
        )

    else:

        cloudinary_public_id = None

        try:
            # Upload file to Cloudinary.
            result = cloudinary.uploader.upload(
                uploaded_file,
                resource_type="raw",
                folder="cloudnote"
            )

            cloudinary_url = result["secure_url"]
            cloudinary_public_id = result["public_id"]

            # Save document details and owner in MySQL.
            connection = get_connection()
            cursor = connection.cursor()

            query = """
                INSERT INTO documents
                (
                    file_name,
                    subject,
                    storage_path,
                    cloudinary_public_id,
                    user_id
                )
                VALUES (%s, %s, %s, %s, %s)
            """

            values = (
                uploaded_file.name,
                subject.strip(),
                cloudinary_url,
                cloudinary_public_id,
                user["id"]
            )

            cursor.execute(query, values)
            connection.commit()

            cursor.close()
            connection.close()

            st.success(
                "Document uploaded and saved successfully!"
            )

            st.rerun()

        except Exception as e:

            # Clean up uploaded cloud file if database save fails.
            if cloudinary_public_id:

                try:
                    cloudinary.uploader.destroy(
                        cloudinary_public_id,
                        resource_type="raw",
                        invalidate=True
                    )

                except Exception:
                    pass

            st.error(f"Upload Failed: {e}")

st.divider()


# ==================================================
# FETCH LOGGED-IN USER'S DOCUMENTS
# ==================================================

documents = []

try:

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            id,
            file_name,
            subject,
            storage_path,
            cloudinary_public_id,
            uploaded_at
        FROM documents
        WHERE user_id = %s
        ORDER BY uploaded_at DESC
        """,
        (user["id"],)
    )

    documents = cursor.fetchall()

    cursor.close()
    connection.close()

except Exception as e:
    st.error(f"Unable to retrieve documents: {e}")


# ==================================================
# DASHBOARD OVERVIEW
# ==================================================

st.header("📊 Dashboard Overview")

total_documents = len(documents)

total_subjects = len(
    set(document["subject"] for document in documents)
)

latest_document = (
    documents[0]["file_name"]
    if documents else "No uploads yet"
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Documents", total_documents)

with col2:
    st.metric("Total Subjects", total_subjects)

with col3:
    st.metric("Latest Upload", latest_document)

st.divider()


# ==================================================
# MY DOCUMENTS SECTION
# ==================================================

st.header("📚 My Documents")

if documents:

    st.write(f"Total Documents: {total_documents}")

    search_query = st.text_input(
        "🔍 Search by filename or subject"
    )

    subjects = sorted(
        set(document["subject"] for document in documents)
    )

    selected_subject = st.selectbox(
        "Filter by Subject",
        ["All Subjects"] + subjects
    )

    # Subject filtering.
    if selected_subject != "All Subjects":

        filtered_documents = [
            document for document in documents
            if document["subject"] == selected_subject
        ]

    else:
        filtered_documents = documents

    # Search filtering.
    if search_query.strip():

        filtered_documents = [
            document for document in filtered_documents
            if search_query.lower() in document["file_name"].lower()
            or search_query.lower() in document["subject"].lower()
        ]

    st.write(
        f"Showing {len(filtered_documents)} documents"
    )

    # Display documents.
    for document in filtered_documents:

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.subheader(document["file_name"])

                st.write("Subject:", document["subject"])
                st.write("Uploaded:", document["uploaded_at"])

                st.link_button(
                    "Open / Download Document",
                    document["storage_path"]
                )

            with col2:

                st.write("")

                if document["cloudinary_public_id"]:

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{document['id']}"
                    ):

                        try:

                            result = cloudinary.uploader.destroy(
                                document["cloudinary_public_id"],
                                resource_type="raw",
                                invalidate=True
                            )

                            if result.get("result") == "ok":

                                connection = get_connection()
                                cursor = connection.cursor()

                                cursor.execute(
                                    """
                                    DELETE FROM documents
                                    WHERE id = %s AND user_id = %s
                                    """,
                                    (document["id"], user["id"])
                                )

                                connection.commit()

                                deleted_count = cursor.rowcount

                                cursor.close()
                                connection.close()

                                if deleted_count == 1:

                                    st.success(
                                        "Document deleted successfully!"
                                    )

                                    st.rerun()

                                else:
                                    st.error(
                                        "Document record was not found "
                                        "under your account."
                                    )

                            else:
                                st.error(
                                    "Cloudinary could not confirm deletion. "
                                    "The database record was retained."
                                )

                        except Exception as e:
                            st.error(f"Deletion Failed: {e}")

                else:

                    st.button(
                        "Delete unavailable",
                        key=f"disabled_{document['id']}",
                        disabled=True
                    )

                    st.caption(
                        "This older upload has no stored Cloudinary ID."
                    )

else:
    st.info("No documents uploaded yet.")
