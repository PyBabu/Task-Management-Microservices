# Task Management Microservices

A practical Microservices Architecture project
built using Python.

## Technologies Used

- Python
- Django
- Django REST Framework
- FastAPI
- MySQL
- SQLAlchemy
- JWT Authentication
- HTTPX
- API Gateway

## Architecture

1. User Service - Django + DRF
2. Task Service - FastAPI
3. API Gateway - FastAPI

## Services and Ports

| Service | Port |
|---|---|
| User Service | 8000 |
| Task Service | 8001 |
| API Gateway | 8080 |

## Databases

- user_db
- task_db

## Features

- User Registration
- User Login
- JWT Authentication
- Protected User Profile
- Task Create
- Task Read
- Task Update
- Task Delete
- Service-to-Service Communication
- API Gateway Routing


flowchart TD
    A[Client / Postman] --> B[API Gateway :8080]

    B --> C[User Service :8000]
    B --> D[Task Service :8001]

    C --> E[(MySQL user_db)]
    D --> F[(MySQL task_db)]

    C -. JWT Verification .-> B