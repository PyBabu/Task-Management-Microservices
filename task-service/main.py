from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, Base, SessionLocal
import models
import httpx
from rabbitmq_connection import channel

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Task Management Service",
    description="Task Management Microservice",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Task Management Service"
    }

@app.get("/tasks/")
def get_tasks():

    tasks = [
        {
            "id": 1,
            "title": "Learn Python",
            "status": "completed"
        },
        {
            "id": 2,
            "title": "Learn Microservices",
            "status": "pending"
        }
    ]

    return {
        "total_tasks": len(tasks),
        "tasks": tasks
    }

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/tasks/")
def create_task(task: dict, db: Session = Depends(get_db)):

    new_task = models.Task(
        title=task["title"],
        description=task.get("description"),
        status="pending"
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {
        "message": "Task created successfully",
        "task_id": new_task.id,
        "title": new_task.title,
        "status": new_task.status
    }

# all task api

@app.get("/tasks/all")
def get_all_tasks(db: Session = Depends(get_db)):

    tasks = db.query(models.Task).all()

    return tasks

# single task get

@app.get("/tasks/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(models.Task).filter(
        models.Task.id == task_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task

# update

@app.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    task_data: dict,
    db: Session = Depends(get_db)
):

    task = db.query(models.Task).filter(
        models.Task.id == task_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    task.title = task_data.get("title", task.title)
    task.description = task_data.get(
        "description", task.description
    )
    task.status = task_data.get("status", task.status)

    db.commit()
    db.refresh(task)

    return {
        "message": "Task updated successfully",
        "task_id": task.id,
        "title": task.title,
        "status": task.status
    }

# Delete

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(models.Task).filter(
        models.Task.id == task_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    return {
        "message": "Task deleted successfully",
        "task_id": task_id
    }

# add user-service 

@app.get("/check-user-service/")
async def check_user_service():

    async with httpx.AsyncClient() as client:

        response = await client.get(
            "http://127.0.0.1:8000/api/health/"
        )

    return {
        "message": "Communication successful",
        "user_service_response": response.json()
    }