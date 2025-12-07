## Task Manager API
A fully functional Task Manager REST API built with:

    Flask 3.x

    Flask-RESTX (Swagger documentation)

    SQLAlchemy

    JWT Authentication

    Role-based Access (Admin / Normal User)

    Pagination + Filtering

    Unit Tests using Pytest

This project demonstrates clean architecture, authentication, authorization, and automated testing.

## Features

    Authentication

    Register

    Login

    JWT-based auth

    Admin roles (is_admin)


## Task Management

    Create tasks (authenticated)

    Update tasks (owner or admin)

    Delete tasks (owner or admin)

    Get tasks with:

    Pagination

    Filtering by completion

    User-owned tasks only (unless admin)

## Documentation

    Swagger UI automatically provided at:
    http://localhost:5000/docs


## Testing

    Pytest test suite

    Authentication tests

    Task CRUD tests

    Permission and ownership tests


## Setup Instructions

    1.Create a virtual environment
        python3 -m venv venv
        source venv/bin/activate
    2.Install dependencies
        pip install -r requirements.txt
    3.Run the application
        export FLASK_APP=run.py
        export FLASK_ENV=development
        flask run
    4.Run tests
        pytest -v