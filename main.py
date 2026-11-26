import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from typing import Optional, List, Any

load_dotenv()

app = FastAPI()

client = AsyncIOMotorClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("MONGODB_DB")]
collection = db[os.getenv("MONGODB_COLLECTION")]

class Employee(BaseModel):
    name: str
    age: int
    position: str
    salary: float
    department: Optional[List[Any]] = None


@app.post("/employees")
async def create_employee(employee: Employee):
    result = await collection.insert_one(employee.dict())
    return {"id": str(result.inserted_id)}

@app.get("/employees")
async def list_employees():
    employees = []
    async for employee in collection.find():
        employee["id"] = str(employee["_id"])
        del employee["_id"]
        employees.append(employee)
    return employees
