# Blog API

Simple blog REST API built with FastAPI and SQLAlchemy, following a layered architecture (routes, services, models, schemas).

## Tech Stack
- Python 3.12, FastAPI, SQLAlchemy, Pydantic, SQLite

## Setup
py -3.12 -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn sqlalchemy pydantic
## run
cd src
uvicorn app.main:app --reload --port 3000
UI: http://localhost:3000/ | Docs: http://localhost:3000/docs

## Endpoints
| Method | URL | Description |
|---|---|---|
| GET | /blogs | Get all blogs |
| GET | /blogs/{id} | Get a blog by id |
| POST | /blogs | Create a blog |
| PUT | /blogs/{id} | Update a blog |
| DELETE | /blogs/{id} | Delete a blog |
