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

@app.put("/employees/{employee_id}")
async def update_employee(employee_id: str, employee: Employee):
    result = await collection.update_one(
        {"_id": ObjectId(employee_id)},
        {"$set": employee.dict()}
    )
    if result.modified_count:
        return {"status": "success"}
    return {"error": "Employee not found"}

@app.delete("/employees/{employee_id}")
async def delete_employee(employee_id: str):
    result = await collection.delete_one({"_id": ObjectId(employee_id)})
    if result.deleted_count:
        return {"status": "success"}
    return {"error": "Employee not found"}

# partial update
@app.patch("/employees/{employee_id}")
async def partial_update_employee(employee_id: str, employee: Employee):
    result = await collection.update_one(
        {"_id": ObjectId(employee_id)},
        {"$set": {k: v for k, v in employee.dict().items() if v is not None}}
    )
    if result.modified_count:
        return {"status": "success"}
    return {"error": "Employee not found"}

@app.get("/employees/{employee_id}")
async def get_employee(employee_id: str):
    employee = await collection.find_one({"_id": ObjectId(employee_id)})
    if employee:
        employee["id"] = str(employee["_id"])
        del employee["_id"]
        return employee
    return {"error": "Employee not found"}