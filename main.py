import uuid
import socket
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DB_ERROR = None
try:
    import database as database
except Exception as e:
    database = None
    DB_ERROR = str(e)
    print(f"!!! DB IMPORT ERROR: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if database:
        try:
            print(">>> Checking/Creating tables in YDB...")
            database.create_tables()
            print(">>> Tables ready.")
        except Exception as e:
            print(f">>> WARNING: Failed to create tables: {e}")
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BACKEND_VERSION = "v1.0.0 (Final)"
REPLICA_ID = socket.gethostname()


class CarMessage(BaseModel):
    title: str
    price: str


@app.get("/")
def read_root():
    return {"status": "running", "db_error": DB_ERROR}


@app.get("/api/info")
def get_info():
    return {
        "backend_version": BACKEND_VERSION,
        "replica_id": REPLICA_ID,
        "db_status": "Error: " + DB_ERROR if DB_ERROR else "OK"
    }


@app.get("/api/posts")
def read_posts():
    if database is None:
        raise HTTPException(status_code=500, detail=f"DB Error: {DB_ERROR}")
    try:
        return database.get_posts()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"YDB Query Error: {str(e)}")


@app.post("/api/posts")
def create_post(msg: CarMessage):
    if database is None:
        raise HTTPException(status_code=500, detail=f"DB Error: {DB_ERROR}")

    data = {
        "id": str(uuid.uuid4()),
        "title": msg.title,
        "price": msg.price,
        "app_version": BACKEND_VERSION,
        "backend_id": REPLICA_ID,
    }
    database.add_post(data)
    return {"status": "success", "data": data}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)