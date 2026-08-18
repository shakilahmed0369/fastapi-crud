# FastAPI User CRUD API

A simple REST API built with FastAPI and SQLAlchemy for managing users.

## How It Works

### 1. App Startup — `index.py`

```python
app = FastAPI()
meta.create_all(engine)   # Creates tables in SQLite if they don't exist
app.include_router(user)  # Registers all user routes
```

When you run `uvicorn index:app --reload`, this file runs first. It creates the app, creates the database tables, and attaches the routes.

### 2. Database Connection — `config/db.py`

```python
engine = create_engine("sqlite:///test.db")  # Connects to test.db
meta = MetaData()                            # Tracks all tables
conn = engine.connect()                      # Opens the connection
```

This runs the moment any file imports from it. It sets up the database connection once and shares it across the app.

### 3. Table Definition — `models/user.py`

```python
users = Table('users', meta,
    Column('id', Integer, primary_key=True),
    Column('name', String(255)),
    Column('email', String(255)),
    Column('password', String(255)),
)
```

Defines the `users` table structure using SQLAlchemy's `Table` class. Uses `meta` from `config/db.py` so that `meta.create_all()` knows about this table.

### 4. Request Validation — `schemas/user.py`

```python
class User(BaseModel):
    name: str
    email: str
    password: str
```

A Pydantic model that defines what fields a POST/PUT request must include. FastAPI uses this to:
- Validate incoming JSON automatically
- Return a 422 error if fields are missing or wrong type
- Generate the request body schema in the `/docs` page

### 5. API Endpoints — `routes/user.py`

All CRUD operations live here. Each endpoint uses SQLAlchemy to build SQL queries:

```
GET    /        →  users.select()                    → fetch all rows
GET    /{id}    →  users.select().where(...)         → fetch one row
POST   /        →  users.insert().values(...)        → insert a row
PUT    /{id}    →  users.update().values(...).where  → update a row
DELETE /{id}    →  users.delete().where(...)         → delete a row
```

After every write (POST/PUT/DELETE), `conn.commit()` saves the changes and returns all users.

`serialize()` converts SQLAlchemy Row objects into Python dicts so FastAPI can return JSON.

### Full Request Flow (POST /)

```
Client sends JSON
       ↓
FastAPI receives the request
       ↓
Pydantic validates JSON against User schema
       ↓
write_data() runs
       ↓
users.insert().values(...) builds the SQL INSERT
       ↓
conn.execute(...) runs it against SQLite
       ↓
conn.commit() saves the changes
       ↓
conn.execute(users.select()) fetches all users
       ↓
serialize() converts rows to dicts
       ↓
FastAPI returns JSON response
```

### Import Chain

```
index.py
  ├── config/db.py          → engine, meta, conn
  ├── models/user.py        → users table (uses meta)
  └── routes/index.py
        └── routes/user.py  → endpoints (uses conn, users, User)
```

## Project Structure

```
├── config/
│   └── db.py              # Database engine, metadata, connection
├── models/
│   ├── __init__.py
│   └── user.py            # SQLAlchemy table definition
├── routes/
│   ├── __init__.py
│   ├── index.py           # Route exports
│   └── user.py            # User endpoints (CRUD)
├── schemas/
│   ├── __init__.py
│   ├── index.py           # Schema exports
│   └── user.py            # Pydantic request/response models
├── index.py               # App entry point
├── requirements.txt
└── test.db                # SQLite database (auto-created)
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
pip install sqlalchemy
```

## Run

```bash
uvicorn index:app --reload
```

API docs available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Get all users |
| GET | `/{id}` | Get user by ID |
| POST | `/` | Create a new user |
| PUT | `/{id}` | Update a user |
| DELETE | `/{id}` | Delete a user |

## Request Body (POST/PUT)

```json
{
  "name": "John",
  "email": "john@example.com",
  "password": "secret123"
}
```

## Tech Stack

- **FastAPI** — web framework
- **SQLAlchemy** — ORM / database toolkit
- **Pydantic** — data validation
- **SQLite** — database
- **Uvicorn** — ASGI server
