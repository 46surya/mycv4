# Simple Todo API

A basic FastAPI application demonstrating CRUD operations.

## Features

- ✅ Create todos
- ✅ List all todos
- ✅ Get specific todo
- ✅ Update todo
- ✅ Delete todo
- ✅ Filter by completion status

## Installation

```bash
pip install fastapi uvicorn pydantic
```

## Run

```bash
uvicorn main:app --reload
```

## API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## Usage Examples

### Create Todo
```bash
curl -X POST "http://localhost:8000/todos" \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn FastAPI", "description": "Complete the tutorial"}'
```

### List Todos
```bash
curl "http://localhost:8000/todos"
```

### Get Specific Todo
```bash
curl "http://localhost:8000/todos/{todo_id}"
```

### Update Todo
```bash
curl -X PUT "http://localhost:8000/todos/{todo_id}" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

### Delete Todo
```bash
curl -X DELETE "http://localhost:8000/todos/{todo_id}"
```

## Next Steps

- Add database integration (PostgreSQL with SQLAlchemy)
- Add authentication
- Add user associations
- Add validation
- Add tests
