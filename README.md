# NotesApp
# 📝 Notes App

A full-stack notes application built with **FastAPI** and **Streamlit**.

I built this project to learn how to create a backend API, connect it to a database, implement authentication, and then build a frontend that communicates with the backend through HTTP requests.

The backend handles users, authentication, database operations, and notes, while Streamlit provides the user interface.

---

## Overview

The application allows users to:

* Create an account
* Log in using email and password
* Receive a JWT authentication token
* Create notes
* View their notes
* Delete notes
* Log out

The project is split into two main parts:

```text
┌──────────────────────┐
│      Streamlit       │
│      Frontend        │
└──────────┬───────────┘
           │ HTTP Requests
           ▼
┌──────────────────────┐
│       FastAPI        │
│       Backend        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   SQLAlchemy / DB    │
│       SQLite         │
└──────────────────────┘
```

---

## Tech Stack

### Backend

* Python
* FastAPI
* FastAPI Users
* SQLAlchemy
* SQLite
* Pydantic
* JWT authentication
* Uvicorn

### Frontend

* Streamlit
* Requests

---

## Features

### 🔐 User Authentication

Authentication is handled using **FastAPI Users** and JWTs.

Users can register through:

```text
POST /auth/register
```

and log in through:

```text
POST /auth/jwt/login
```

After logging in, the API returns an access token which is stored by the Streamlit frontend.

Requests to protected endpoints include the token:

```text
Authorization: Bearer <token>
```

JWTs are configured with a one-hour lifetime.

---

## 📝 Creating Notes

Authenticated users can create notes through:

```text
POST /create_note
```

A note contains:

* Caption
* Content
* Creation timestamp
* User ID

The authenticated user's ID is automatically associated with the note.

This means notes are linked directly to their owner in the database.

---

## 📖 Viewing Notes

The frontend requests notes using:

```text
GET /notes
```

The backend retrieves the authenticated user's notes and orders them by creation date.

The response includes information such as:

```json
{
    "id": "...",
    "caption": "...",
    "content": "...",
    "created_at": "...",
    "is_owner": true
}
```

The Streamlit frontend then displays the notes in the feed.

---

## 🗑️ Deleting Notes

Notes can be deleted through:

```text
DELETE /notes/{note_id}
```

The frontend provides a delete button next to notes belonging to the user.

---

## Database

The project uses **SQLAlchemy's asynchronous API** with SQLite.

The database contains two main models:

```text
User
 │
 │ 1
 │
 │
 │ *
 ▼
Note
```

A user can have multiple notes.

The relationship is represented in SQLAlchemy using:

```python
notes = relationship(
    "Note",
    back_populates="user"
)
```

Each note stores the UUID of its associated user using a foreign key.

### Note Model

The note contains:

```text
id
caption
content
created_at
user_id
```

UUIDs are used as identifiers for both users and notes.

---

## Async Backend

The backend uses asynchronous database operations through:

```text
SQLAlchemy AsyncSession
```

and:

```text
aiosqlite
```

For example, database queries use:

```python
await session.execute(...)
```

rather than synchronous database calls.

The application also creates the database tables during startup using FastAPI's lifespan functionality.

---

## Frontend

The frontend is built with **Streamlit**.

The application maintains authentication information using Streamlit's session state:

```python
st.session_state.token
st.session_state.user
```

This allows the frontend to keep track of the currently logged-in user while navigating between pages.

The sidebar provides navigation between:

```text
🏠 Feed
📝 Create note
```

There is also a logout button which clears the stored token and user information.

---

## Authentication Flow

The login process works roughly like this:

```text
User enters email + password
          ↓
Streamlit
          ↓
POST /auth/jwt/login
          ↓
FastAPI
          ↓
FastAPI Users
          ↓
JWT Access Token
          ↓
Streamlit Session State
          ↓
Authenticated API Requests
```

For protected requests, the frontend automatically creates the authorization header:

```python
def get_headers():
    if st.session_state.token:
        return {
            "Authorization": f"Bearer {st.session_state.token}"
        }

    return {}
```

---

## API Endpoints

### Authentication

| Method | Endpoint          | Purpose          |
| ------ | ----------------- | ---------------- |
| POST   | `/auth/register`  | Register a user  |
| POST   | `/auth/jwt/login` | Log in           |
| GET    | `/users/me`       | Get current user |

FastAPI Users also provides additional authentication and user-management routes.

### Notes

| Method | Endpoint           | Purpose        |
| ------ | ------------------ | -------------- |
| POST   | `/create_note`     | Create a note  |
| GET    | `/notes`           | Retrieve notes |
| DELETE | `/notes/{note_id}` | Delete a note  |

---

## Project Structure

The project is structured around a FastAPI backend and Streamlit frontend.

```text
Notes-App/
│
├── app/
│   ├── app.py
│   ├── db.py
│   ├── schemas.py
│   └── users.py
│
├── main.py
├── frontend.py
├── .test.db
└── README.md
```

The exact filenames can be adjusted depending on how the project is currently organized.

### Backend

`app.py`

Contains the FastAPI application and note endpoints.

`db.py`

Contains:

* SQLAlchemy models
* Database engine
* Async sessions
* Database initialization
* User database integration

`schemas.py`

Contains Pydantic/FastAPI Users schemas.

`users.py`

Contains:

* User manager
* JWT strategy
* Authentication backend
* FastAPI Users configuration

### Frontend

The Streamlit application handles:

* Login
* Registration
* Note creation
* Note viewing
* Note deletion
* Logout
* Navigation

---

## Running the Project

### 1. Install dependencies

```bash
pip install fastapi uvicorn streamlit sqlalchemy aiosqlite fastapi-users requests
```

### 2. Start the FastAPI backend

```bash
python main.py
```

The backend runs on:

```text
http://localhost:8000
```

Uvicorn is configured with reload enabled during development.

### 3. Start Streamlit

In another terminal:

```bash
streamlit run frontend.py
```

The Streamlit interface will then open in your browser.

---

## API Documentation

FastAPI automatically generates interactive API documentation.

Once the backend is running, the Swagger UI is available at:

```text
http://localhost:8000/docs
```

This makes it possible to inspect and test the API endpoints directly from the browser.

---

## What I Learned

This project was one of my earlier backend projects and helped me move beyond standalone Python programs into building an application with multiple components communicating with each other.

Some of the main things I learned were:

* Building REST APIs with FastAPI
* Creating API routes
* Handling HTTP requests
* Using Pydantic schemas
* Working with SQLAlchemy
* Using asynchronous database sessions
* Designing database relationships
* Working with SQLite
* Implementing JWT authentication
* Using FastAPI Users
* Connecting a frontend to an API
* Managing authentication state
* Using Streamlit to build a frontend
* Running a backend with Uvicorn

The main takeaway was understanding how the different pieces of a web application fit together:

```text
Frontend
   ↓
HTTP Request
   ↓
API Endpoint
   ↓
Authentication
   ↓
Database Query
   ↓
Database
   ↓
Response
   ↓
Frontend
```

---

## Future Improvements

If I were to continue developing the project, some improvements would include:

* Add note editing
* Improve authorization on note deletion
* Add better error handling
* Add database migrations
* Move secrets into environment variables
* Add proper production configuration
* Add tests for API endpoints
* Improve the frontend UI
* Add search and filtering
* Add pagination for large numbers of notes
* Deploy the backend and frontend

---

## Author

Built as an early full-stack Python project while learning **FastAPI, databases, authentication, APIs, and frontend/backend communication**.
