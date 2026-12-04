
# ☁️ CloudNote
### Cloud-Based Student File & Notes Manager

CloudNote is a Python-based cloud computing application that allows students to upload, store, organize, search, and manage academic documents through a web interface.

It uses Cloudinary for cloud file storage and MySQL for storing document metadata and user information.

## 🚀 Features

- User registration and login
- Secure password hashing using PBKDF2
- Individual user accounts
- Cloud-based document uploads
- Document storage using Cloudinary
- MySQL database integration
- Subject-based document filtering
- Search by filename or subject
- Dashboard with document statistics
- Account profile and statistics
- Document deletion from cloud storage
- Maximum upload size of 5 MB

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Web application interface |
| MySQL | Database management |
| Cloudinary | Cloud file storage |
| mysql-connector-python | Python-MySQL connection |
| cloudinary Python SDK | Cloudinary integration |
| Git & GitHub | Version control |

## 🏗️ System Architecture

CloudNote uses three main components:

1. **Frontend:** Streamlit provides the user interface for registration, login, uploading, searching, and managing documents.
2. **Backend:** Python handles authentication, file uploads, database operations, and application logic.
3. **Cloud Storage and Database:** Cloudinary stores uploaded files, while MySQL stores user details and document metadata.

### Application Flow

```text
          Student
             |
             v
      Streamlit Interface
             |
             v
       Python Backend
          /       \
         v         v
     MySQL       Cloudinary
    Database    Cloud Storage
         |          |
         v          v
    User and     Uploaded
    File Data    Documents
```

## 📂 Project Structure

```text
CloudNote/
│
├── .streamlit/
│   └── secrets.toml
│
├── app.py
├── auth.py
├── database.py
├── cloudinary_config.py
├── requirements.txt
├── README.md
├── .gitignore
└── venv/
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CloudNote
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE cloudnote;
USE cloudnote;
```

Create the users table:

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Create the documents table:

```sql
CREATE TABLE documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    subject VARCHAR(100) NOT NULL,
    storage_path VARCHAR(500) NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    cloudinary_public_id VARCHAR(255),
    user_id INT NULL,
    CONSTRAINT fk_documents_users
        FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE
);
```

### 5. Configure Application Secrets

Create `.streamlit/secrets.toml`:

```toml
MYSQL_HOST = "localhost"
MYSQL_USER = "root"
MYSQL_PASSWORD = "YOUR_MYSQL_PASSWORD"
MYSQL_DATABASE = "cloudnote"

CLOUDINARY_CLOUD_NAME = "YOUR_CLOUD_NAME"
CLOUDINARY_API_KEY = "YOUR_API_KEY"
CLOUDINARY_API_SECRET = "YOUR_API_SECRET"
```

Replace the placeholder values with your own credentials.

**Never upload `secrets.toml` to GitHub.**

### 6. Run the Application

```bash
streamlit run app.py
```

Open the local URL provided by Streamlit in your browser.

## 🔐 Security and Data Management

- Passwords are stored as salted PBKDF2 hashes rather than plaintext.
- Each user's document queries are filtered by their account ID.
- Database operations use parameterized SQL queries.
- Application credentials are stored separately in Streamlit secrets.
- Deleting a document removes its cloud file and corresponding database record.

## 📋 File Upload Restrictions

Supported formats:

- PDF
- DOC
- DOCX
- PPT
- PPTX
- TXT

Maximum upload size: **5 MB per file**.

## ☁️ Cloud Computing Concepts Demonstrated

- Cloud-based object storage
- Remote file access
- Cloud service integration through APIs
- Database-backed application architecture
- User authentication and access separation
- Web application deployment concepts

## 🔮 Future Enhancements

- File sharing between students
- Document preview inside the application
- Download history
- File categorization and tagging
- Cloud-hosted database integration
- Deployment on a public cloud application platform

## 👥 Project Information

**Project Name:** CloudNote

**Project Type:** Cloud Computing Technology

**Programming Language:** Python

**Database:** MySQL

**Cloud Storage:** Cloudinary

---

*Developed as an academic Cloud Computing Technology project.*
