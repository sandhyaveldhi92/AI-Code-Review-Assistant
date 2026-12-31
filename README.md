# AI Code Review Assistant

An intelligent Python code review platform built with Flask that helps developers analyze Python source code, identify quality and security issues, measure code complexity, and generate detailed review reports.

## Overview

The **AI Code Review Assistant** is a web-based application designed to simplify Python code analysis. It combines static analysis tools with an optional AI-powered review service to help developers identify potential problems and improve code quality.

Users can register, log in, upload Python files, analyze their code, view quality scores, and access previously generated review reports.

## Features

- **User Authentication:** Secure registration and login using password hashing and JWT authentication.
- **Python File Upload:** Upload Python source files for analysis.
- **Code Quality Analysis:** Analyze Python code using Pylint.
- **Security Analysis:** Identify potential security vulnerabilities using Bandit.
- **Code Complexity Analysis:** Measure code complexity using Radon.
- **Quality Score:** Generate an overall code quality score.
- **AI-Powered Review:** Optional AI-assisted code review through the OpenAI API.
- **Detailed Reports:** Generate and view code review reports.
- **Review History:** Access previously completed code reviews.
- **Report Download:** Download generated reports.
- **Print Reports:** Print review results directly from the browser.

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | PostgreSQL |
| ORM | Flask-SQLAlchemy, SQLAlchemy |
| Authentication | Flask-JWT-Extended, JWT |
| Code Quality | Pylint |
| Security Analysis | Bandit |
| Complexity Analysis | Radon |
| AI Integration | OpenAI API (optional) |
| Database Migrations | Flask-Migrate, Alembic |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
AI-Code-Review-Assistant/
│
├── app/
│   ├── models/
│   │   ├── user.py
│   │   └── review.py
│   │
│   ├── routes/
│   │   ├── auth.py
│   │   ├── dashboard.py
│   │   ├── upload.py
│   │   ├── review.py
│   │   └── history.py
│   │
│   ├── services/
│   │   ├── ai_review_service.py
│   │   ├── pylint_service.py
│   │   ├── bandit_service.py
│   │   ├── radon_service.py
│   │   ├── quality_score_service.py
│   │   └── report_service.py
│   │
│   ├── utils/
│   │   ├── file_handler.py
│   │   ├── jwt_handler.py
│   │   └── validators.py
│   │
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   │
│   ├── templates/
│   ├── config.py
│   └── __init__.py
│
├── migrations/
├── reports/
├── tests/
├── uploads/
│
├── .env.example
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sandhyaveldhi92/AI-Code-Review-Assistant.git
```

### 2. Navigate to the project directory

```bash
cd AI-Code-Review-Assistant
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the following variables:

```env
FLASK_APP=run.py
FLASK_DEBUG=False

SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret-key

DATABASE_URL=postgresql+psycopg://postgres:your-password@localhost:5432/ai_code_review_db

OPENAI_API_KEY=
```

Replace the example credentials with your own values.

**Important:** Never commit your `.env` file or expose your database password, secret keys, or API keys.

### 7. Configure PostgreSQL

Install PostgreSQL and create a database named:

```sql
CREATE DATABASE ai_code_review_db;
```

Make sure the database connection details in `.env` match your PostgreSQL configuration.

### 8. Initialize database migrations

If migrations have not already been applied to your database, run:

```bash
flask db upgrade
```

### 9. Run the application

```bash
python run.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Running Tests

The project includes automated tests for authentication, API functionality, code review, and file uploads.

Run the test suite using:

```bash
python -m pytest tests -v
```

The current automated test suite has **23 passing tests**.

## Code Analysis Tools

| Tool | Purpose |
|---|---|
| Pylint | Detect coding errors and improve Python code quality |
| Bandit | Identify common security issues |
| Radon | Measure code complexity and maintainability |
| OpenAI API | Provide optional AI-assisted code review |

## Security

- Passwords are stored using password hashing.
- JWT authentication protects secured API endpoints.
- Uploaded Python files are validated.
- Secure filenames are used for uploaded files.
- Sensitive configuration is stored in environment variables.
- Generated reports are checked for user ownership before access.

## Future Enhancements

- Support for additional programming languages.
- More advanced AI-powered code suggestions.
- Code review comparison and trend analysis.
- Team collaboration and shared reviews.
- Enhanced dashboards and analytics.
- Continuous integration with GitHub.

## Author

**Sandhya Veldhi**

GitHub: [@sandhyaveldhi92](https://github.com/sandhyaveldhi92)

## Project Repository

[AI Code Review Assistant – GitHub](https://github.com/sandhyaveldhi92/AI-Code-Review-Assistant)

---

*Developed as a Python-based software project to improve code quality, security, and maintainability through automated code analysis.*
