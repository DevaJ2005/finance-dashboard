# Finance Data Processing and Access Control Backend

A logically structured, high-performance REST API built for a finance dashboard system. It handles user role management, financial record processing, and aggregated data analytics.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Framework | FastAPI |
| ORM / Database | SQLModel (SQLAlchemy + Pydantic) / SQLite |
| Package Manager | `uv` |

---

## Architecture & Design

The application follows a strictly separated controller-based architecture to ensure maintainability and a clear separation of concerns.

```
app/
├── main.py             # Application entry point & router aggregation
├── database.py         # SQLite engine and session management
├── security.py         # Mock authentication and RBAC dependency injection
├── models/             # Database schemas and data validation
│   ├── user.py
│   └── record.py
└── routers/            # API Controllers
    ├── users.py
    ├── records.py
    └── dashboard.py
```

---

## Local Setup & Execution

### 1. Clone the repository

```bash
git clone <your-github-repo-url>
cd finance-dashboard-api
```

### 2. Initialize the environment and install dependencies

```bash
uv venv

# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate

uv pip install "fastapi[standard]" sqlmodel
```

### 3. Run the development server

```bash
fastapi dev app/main.py
```

The SQLite database (`finance_records.db`) will be created automatically on startup.

### 4. View API Documentation

Navigate to `http://127.0.0.1:8000/docs` for the interactive Swagger UI.

---

## Access Control (Mock Authentication)

Authentication is mocked via request headers to focus strictly on Role-Based Access Control (RBAC) logic.

**Header required:** `user-id: <integer>`

| Role | Permissions |
|---|---|
| `Admin` | Create/manage users; create, update, and delete records; view dashboards |
| `Analyst` | View records and access dashboard summaries |
| `Viewer` | Exists in the system only — restricted from records and dashboard |

---

## Technical Decisions & Trade-offs

**1. SQLite over PostgreSQL**
Given the assessment scope, SQLite was chosen to eliminate external daemon dependencies and streamline the evaluation setup process. It fulfils the persistence requirement with zero configuration overhead while still allowing full relational data modelling.

**2. Data Authorship vs. Ownership**
Initially, records were strictly bound to the ID of the Admin executing the `POST` request. The logic was adjusted to allow Admins to assign a specific `uid` in the payload, creating a necessary distinction between the *creator* of a record and the *owner* of a record.

**3. Dashboard Scope**
The aggregation APIs (`/dashboard/summary`) currently compute system-wide totals, acting as a global company dashboard for Analysts and Admins. If personal user dashboards were required, a `.where(Record.uid == current_user.id)` filter could be applied to the aggregation queries.

**4. SQLModel for Unified Schemas**
SQLModel was used to bridge SQLAlchemy and Pydantic. This eliminated the need to write separate Data Transfer Objects (DTOs) and database models, reducing boilerplate and ensuring strict type safety from the API route down to the database row.
