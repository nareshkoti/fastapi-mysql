<div align="center">

# LangChain Sample — FastAPI & MySQL Employee Service

A RESTful API built with **FastAPI**, **SQLAlchemy**, **Pydantic**, and **MySQL**, managed with **`uv`**.  
Demonstrates production-ready connection pooling, layered architecture (`Controller → Service → Database`), schema validation, and structured rotating file logging.

<p>
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy" />
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL" />
  <img src="https://img.shields.io/badge/uv-DE5FE9?style=for-the-badge&logo=astral&logoColor=white" alt="uv" />
</p>

[Features](#-architecture--key-concepts) •
[Project Structure](#-project-structure) •
[Setup](#-prerequisites--setup) •
[Running the App](#-running-the-application) •
[API Endpoints](#-api-endpoints)

</div>

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Web Framework** | [FastAPI](https://fastapi.tiangolo.com) | High-performance async REST API framework |
| **ASGI Server** | [Uvicorn](https://www.uvicorn.org) | Lightning-fast ASGI server for running FastAPI |
| **ORM & Pooling** | [SQLAlchemy](https://www.sqlalchemy.org) + [PyMySQL](https://pymysql.readthedocs.io) | Database ORM, connection pooling & MySQL driver |
| **Data Validation** | [Pydantic v2](https://docs.pydantic.dev) | Request/response schema validation & serialization |
| **Package Manager** | [uv](https://docs.astral.sh/uv/) | Fast Python package and project management |

---

## 📁 Project Structure

```text
langchain-sample/
├── .env                          # Environment variables (DATABASE_URL, etc.)
├── pyproject.toml                # Project dependencies managed by uv
├── app.log                       # Auto-generated rotating log file
├── README.md                     # Project documentation
└── src/
    └── langchain_sample/
        ├── __init__.py
        ├── database.py           # SQLAlchemy engine, connection pool, Base, and get_db()
        ├── models.py             # SQLAlchemy ORM table definitions (Employee)
        ├── schemas.py            # Pydantic request & response validation models
        ├── service.py            # Business logic and database transaction handling
        ├── logger.py             # Console and rotating file logging configuration
        └── environments.py       # FastAPI application and API route definitions
```

---

## ⚙️ Prerequisites & Setup

### 1. Database Setup (MySQL)

Create the `langchain_db` database and initialize the `employees` table:

```sql
CREATE DATABASE IF NOT EXISTS langchain_db;
USE langchain_db;

CREATE TABLE employees (
    emp_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    salary DECIMAL(10, 2) NOT NULL,
    location VARCHAR(100) NOT NULL
);
```

### 2. Install Dependencies

Ensure `uv` is installed, then install the required packages from the project root:

```bash
uv add fastapi uvicorn sqlalchemy pymysql pydantic python-dotenv
```

### 3. Environment Configuration

Create a `.env` file in the root directory (`langchain-sample/.env`) and add your MySQL connection string:

```env
DATABASE_URL=mysql+pymysql://<username>:<password>@localhost:3306/langchain_db
```

> **Note:** Replace `<username>` and `<password>` with your actual MySQL credentials.

---

## 🚀 Running the Application

Start the FastAPI server with Uvicorn using `uv` from the project root directory:

```bash
uv run uvicorn langchain_sample.environments:app --app-dir src --host 0.0.0.0 --port 1018 --reload
```

| Flag | Description |
| :--- | :--- |
| `--app-dir src` | Tells Uvicorn to look inside the `src` folder for the `langchain_sample` package. |
| `--host 0.0.0.0` | Makes the server accessible locally and across your local network. |
| `--port 1018` | Runs the API on port `1018`. |
| `--reload` | Automatically restarts the server on code changes during development. |

### Interactive API Docs

Once running, explore and test the API directly in your browser:

- **Swagger UI:** `http://127.0.0.1:1018/docs`
- **ReDoc:** `http://127.0.0.1:1018/redoc`

---

## 📡 API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/wish/{name}` | Returns a personalized welcome message using a path parameter. |
| `POST` | `/employee?empName=Alice` | Looks up a hardcoded sample employee by query parameter. |
| `POST` | `/save_employee` | Validates JSON via `EmployeeCreate`, saves to MySQL, and returns the record with `emp_id`. |

---

### 1. Greeting Endpoint

**`GET /wish/{name}`** — Returns a personalized welcome message.

```powershell
curl.exe http://127.0.0.1:1018/wish/Alice
```

---

### 2. Get Sample Employee

**`POST /employee?empName=Alice`** — Looks up a hardcoded sample employee by query parameter.

```powershell
curl.exe -X POST "http://127.0.0.1:1018/employee?empName=Alice"
```

---

### 3. Save Employee to MySQL

**`POST /save_employee`** — Validates incoming JSON data via `EmployeeCreate`, saves the record to MySQL using a pooled database session, and returns the created record with its auto-generated `emp_id`.

#### Request Body (`application/json`)

```json
{
  "name": "Alice",
  "salary": 85000.00,
  "location": "Chennai"
}
```

#### Test Command (PowerShell)

```powershell
curl.exe -X POST "http://127.0.0.1:1018/save_employee" `
  -H "Content-Type: application/json" `
  -d "{\"name\": \"Alice\", \"salary\": 85000.00, \"location\": \"Chennai\"}"
```

#### Sample Response (`200 OK`)

```json
{
  "message": "Employee saved successfully",
  "employee": {
    "emp_id": 1,
    "name": "Alice",
    "salary": 85000.0,
    "location": "Chennai"
  }
}
```

---

## 🏗️ Architecture & Key Concepts

```text
Client Request ──► environments.py (Controller) ──► service.py (Business Logic) ──► database.py (Pool/ORM) ──► MySQL
```

1. **Connection Pooling (`database.py`)**
   - `create_engine()` initializes a shared pool (`pool_size=5`, `max_overflow=10`) once at application startup.
   - `pool_pre_ping=True` and `pool_recycle=1800` prevent stale connection drops (*`MySQL server has gone away`*).
   - `get_db()` uses `yield` inside a `try...finally` block so every API request borrows a single session via `Annotated[Session, Depends(get_db)]` and safely returns it to the pool when finished.

2. **ORM vs. Pydantic Schemas (`models.py` vs. `schemas.py`)**
   - **`Employee` (`models.py`):** Inherits from SQLAlchemy's `DeclarativeBase` and maps directly to the MySQL `employees` table.
   - **`EmployeeCreate` & `EmployeeResponse` (`schemas.py`):** Validate incoming JSON payloads and serialize SQLAlchemy ORM instances back into JSON using `ConfigDict(from_attributes=True)`.

3. **Transaction Safety (`service.py`)**
   - Database writes are wrapped in `try...except SQLAlchemyError` with `db.rollback()` to keep sessions clean if an insert fails.

4. **Structured Logging (`logger.py`)**
   - Configured once at startup to write timestamped logs simultaneously to `stdout` and a rotating `app.log` file (`5 MB` max size, `3` backups).