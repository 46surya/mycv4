"""
Simple FastAPI Application
From Chapter 8: FastAPI Framework

A basic REST API with CRUD operations for a todo list.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI(
    title="Simple Todo API",
    description="A simple todo list API demonstrating FastAPI basics",
    version="1.0.0"
)

# In-memory storage (replace with database in production)
todos = {}


# Pydantic Models
class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class Todo(BaseModel):
    id: str
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime


# Routes
@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Todo API is running", "version": "1.0.0"}


@app.post("/todos", response_model=Todo, status_code=201)
async def create_todo(todo: TodoCreate):
    """Create a new todo"""
    todo_id = str(uuid.uuid4())
    new_todo = Todo(
        id=todo_id,
        title=todo.title,
        description=todo.description,
        completed=False,
        created_at=datetime.utcnow()
    )
    todos[todo_id] = new_todo
    return new_todo


@app.get("/todos", response_model=List[Todo])
async def list_todos(completed: Optional[bool] = None):
    """List all todos, optionally filter by completed status"""
    result = list(todos.values())
    
    if completed is not None:
        result = [t for t in result if t.completed == completed]
    
    return result


@app.get("/todos/{todo_id}", response_model=Todo)
async def get_todo(todo_id: str):
    """Get a specific todo by ID"""
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    return todos[todo_id]


@app.put("/todos/{todo_id}", response_model=Todo)
async def update_todo(todo_id: str, todo_update: TodoUpdate):
    """Update a todo"""
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    todo = todos[todo_id]
    
    if todo_update.title is not None:
        todo.title = todo_update.title
    if todo_update.description is not None:
        todo.description = todo_update.description
    if todo_update.completed is not None:
        todo.completed = todo_update.completed
    
    todos[todo_id] = todo
    return todo


@app.delete("/todos/{todo_id}", status_code=204)
async def delete_todo(todo_id: str):
    """Delete a todo"""
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    del todos[todo_id]


# Run with: uvicorn main:app --reload
