from fastapi import FastAPI, HTTPException, Header
import httpx
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

async def call_service(url: str, method: str = "GET", **kwargs):

    logger.info(f"Calling service: {method} {url}")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:

            response = await client.request(
                method=method,
                url=url,
                **kwargs
            )

            logger.info(
                f"Service response: {response.status_code}"
            )

            return response

    except httpx.ConnectError:
        logger.error(f"Service connection failed: {url}")

        raise HTTPException(
            status_code=503,
            detail="Microservice is unavailable"
        )

    except httpx.TimeoutException:
        logger.error(f"Service timeout: {url}")

        raise HTTPException(
            status_code=504,
            detail="Microservice request timed out"
        )
    
app = FastAPI(
    title="Task Management API Gateway",
    description="Single Entry Point for Microservices",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to API Gateway",
        "status": "running"
    }

@app.get("/users/health/")
async def user_service_health():

    async with httpx.AsyncClient() as client:

        response = await client.get(
            "http://127.0.0.1:8000/api/health/"
        )

    return response.json()

@app.get("/tasks/")
async def get_tasks():

    async with httpx.AsyncClient() as client:

        response = await client.get(
            "http://127.0.0.1:8001/tasks/all"
        )

    return response.json()


@app.get("/protected/tasks/")
async def protected_tasks(
    authorization: str | None = Header(default=None)
):

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="JWT token required"
        )

    async with httpx.AsyncClient() as client:

        # Step 1: Verify JWT through User Service
        user_response = await client.get(
            "http://127.0.0.1:8000/api/profile/",
            headers={"Authorization": authorization}
        )

        if user_response.status_code != 200:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired JWT token"
            )

        # Step 2: Fetch tasks
        task_response = await client.get(
            "http://127.0.0.1:8001/tasks/all"
        )

    return {
        "message": "Authentication successful",
        "user": user_response.json(),
        "tasks": task_response.json()
    }

@app.post("/protected/tasks/")
async def create_protected_task(
    task_data: dict,
    authorization: str | None = Header(default=None)
):

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="JWT token required"
        )

    async with httpx.AsyncClient() as client:

        # Verify JWT with Django User Service
        user_response = await client.get(
            "http://127.0.0.1:8000/api/profile/",
            headers={"Authorization": authorization}
        )

        if user_response.status_code != 200:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired JWT token"
            )

        # Create task in Task Service
        task_response = await client.post(
            "http://127.0.0.1:8001/tasks/",
            json=task_data
        )

    return {
        "message": "Task created through API Gateway",
        "user": user_response.json(),
        "task": task_response.json()
    }

@app.put("/protected/tasks/{task_id}")
async def update_protected_task(
    task_id: int,
    task_data: dict,
    authorization: str | None = Header(default=None)
):

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="JWT token required"
        )

    async with httpx.AsyncClient() as client:

        # Verify JWT
        user_response = await client.get(
            "http://127.0.0.1:8000/api/profile/",
            headers={"Authorization": authorization}
        )

        if user_response.status_code != 200:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired JWT token"
            )

        # Update task
        task_response = await client.put(
            f"http://127.0.0.1:8001/tasks/{task_id}",
            json=task_data
        )

    return {
        "message": "Task updated through API Gateway",
        "task": task_response.json()
    }

@app.delete("/protected/tasks/{task_id}")
async def delete_protected_task(
    task_id: int,
    authorization: str | None = Header(default=None)
):

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="JWT token required"
        )

    async with httpx.AsyncClient() as client:

        # Verify JWT
        user_response = await client.get(
            "http://127.0.0.1:8000/api/profile/",
            headers={"Authorization": authorization}
        )

        if user_response.status_code != 200:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired JWT token"
            )

        # Delete task
        task_response = await client.delete(
            f"http://127.0.0.1:8001/tasks/{task_id}"
        )

    return {
        "message": "Task deleted through API Gateway",
        "result": task_response.json()
    }


@app.get("/check-task-service/")
async def check_task_service():

    response = await call_service(
        "http://127.0.0.1:8001/"
    )

    return {
        "gateway_status": "running",
        "task_service_response": response.json()
    }