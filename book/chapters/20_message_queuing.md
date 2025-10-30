# Chapter 20: Message Queuing - Asynchronous Task Processing

**Chapter Goal:** Master message queues for background jobs and event-driven architecture.

**Time to Complete:** 1 week  
**Hands-On Projects:** 5  
**Exercises:** 12  

---

## Table of Contents
20.1 Message Queue Fundamentals  
20.2 Redis Queues  
20.3 Celery Task Queue  
20.4 Background Jobs  
20.5 Event-Driven Architecture  
20.6 Error Handling & Retries  
20.7 Monitoring Queues  
20.8 PHTN's Queue System  
20.9 Hands-On Projects  
20.10 Key Takeaways  

---

## 20.1 Message Queue Fundamentals

### Why Message Queues?

```python
# ❌ Problem: Slow endpoint
@app.post("/users")
async def create_user(user_data: UserCreate):
    user = create_user_in_db(user_data)
    send_welcome_email(user.email)        # 2 seconds!
    generate_pdf_report(user)             # 5 seconds!
    sync_to_external_crm(user)            # 3 seconds!
    return user  # User waits 10 seconds!

# ✅ Solution: Queue background tasks
@app.post("/users")
async def create_user(user_data: UserCreate):
    user = create_user_in_db(user_data)
    
    # Queue tasks (instant)
    queue.enqueue(send_welcome_email, user.email)
    queue.enqueue(generate_pdf_report, user.user_id)
    queue.enqueue(sync_to_external_crm, user.user_id)
    
    return user  # Returns immediately!
```

**Benefits:**
- ⚡ Fast response times
- 🔄 Retry failed tasks
- 📊 Track task status
- 🎯 Priority queues
- 🔧 Distributed processing

---

## 20.2 Redis Queues

### RQ (Redis Queue)

```python
from redis import Redis
from rq import Queue

# Connect to Redis
redis_conn = Redis(host='localhost', port=6379)

# Create queue
queue = Queue('default', connection=redis_conn)

# Define task
def send_email(email: str, subject: str, body: str):
    """Long-running task"""
    import time
    print(f"Sending email to {email}...")
    time.sleep(2)  # Simulate sending
    print(f"Email sent to {email}")
    return f"Email sent to {email}"

# Enqueue task
job = queue.enqueue(
    send_email,
    'john@example.com',
    'Welcome!',
    'Welcome to our platform'
)

print(f"Job ID: {job.id}")
print(f"Job status: {job.get_status()}")

# Check result later
result = job.result  # Blocks until complete
print(f"Result: {result}")
```

### Worker Process

```python
# worker.py
from redis import Redis
from rq import Worker, Queue

redis_conn = Redis()

# Listen to queues
queues = [Queue('default', connection=redis_conn)]

# Start worker
worker = Worker(queues, connection=redis_conn)
worker.work()
```

Run worker:
```bash
python worker.py
```

### FastAPI Integration

```python
from fastapi import FastAPI, BackgroundTasks
from redis import Redis
from rq import Queue
from rq.job import Job

app = FastAPI()
redis_conn = Redis()
queue = Queue('default', connection=redis_conn)

@app.post("/send-email")
async def send_email_endpoint(email: str):
    # Enqueue task
    job = queue.enqueue(send_email, email, "Hello", "Welcome!")
    
    return {
        "message": "Email queued",
        "job_id": job.id
    }

@app.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    # Get job
    job = Job.fetch(job_id, connection=redis_conn)
    
    return {
        "job_id": job.id,
        "status": job.get_status(),
        "result": job.result if job.is_finished else None,
        "error": str(job.exc_info) if job.is_failed else None
    }
```

---

## 20.3 Celery Task Queue

### Setup

```bash
pip install celery[redis]
```

### Configuration

```python
# celery_app.py
from celery import Celery

# Create Celery app
celery_app = Celery(
    'phtn',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/1'
)

# Configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
)
```

### Define Tasks

```python
from celery_app import celery_app

@celery_app.task(name='send_email')
def send_email_task(email: str, subject: str, body: str):
    """Celery task for sending email"""
    # Send email
    print(f"Sending email to {email}")
    time.sleep(2)
    return f"Email sent to {email}"

@celery_app.task(name='generate_report')
def generate_report_task(user_id: str):
    """Generate PDF report"""
    print(f"Generating report for user {user_id}")
    time.sleep(5)
    return f"Report generated for {user_id}"

@celery_app.task(name='process_data', bind=True, max_retries=3)
def process_data_task(self, data_id: str):
    """Task with retry logic"""
    try:
        # Process data
        result = process_data(data_id)
        return result
    except Exception as exc:
        # Retry after 60 seconds
        raise self.retry(exc=exc, countdown=60)
```

### FastAPI Integration

```python
from fastapi import FastAPI
from celery.result import AsyncResult

app = FastAPI()

@app.post("/send-email")
async def send_email_endpoint(email: str, subject: str, body: str):
    # Queue task
    task = send_email_task.delay(email, subject, body)
    
    return {
        "message": "Email queued",
        "task_id": task.id
    }

@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str):
    # Get task result
    task = AsyncResult(task_id, app=celery_app)
    
    return {
        "task_id": task.id,
        "status": task.state,
        "result": task.result if task.successful() else None,
        "error": str(task.info) if task.failed() else None
    }
```

### Run Worker

```bash
celery -A celery_app worker --loglevel=info
```

---

## 20.4 Background Jobs

### Scheduled Tasks

```python
from celery.schedules import crontab

# Celery beat schedule
celery_app.conf.beat_schedule = {
    'cleanup-old-sessions': {
        'task': 'cleanup_sessions',
        'schedule': crontab(hour=2, minute=0),  # 2 AM daily
    },
    'send-daily-report': {
        'task': 'send_daily_report',
        'schedule': crontab(hour=9, minute=0),  # 9 AM daily
    },
    'check-health': {
        'task': 'health_check',
        'schedule': 300.0,  # Every 5 minutes
    },
}

@celery_app.task(name='cleanup_sessions')
def cleanup_sessions_task():
    """Clean up expired sessions"""
    # Delete old sessions
    pass

@celery_app.task(name='send_daily_report')
def send_daily_report_task():
    """Send daily report"""
    # Generate and send report
    pass
```

Run beat scheduler:
```bash
celery -A celery_app beat --loglevel=info
```

### Periodic Task Example

```python
@celery_app.task(name='update_metrics')
def update_metrics_task():
    """Update application metrics"""
    # Get metrics
    metrics = {
        "active_users": get_active_user_count(),
        "total_requests": get_request_count(),
        "avg_response_time": get_avg_response_time()
    }
    
    # Store in time-series database
    store_metrics(metrics)
    
    return metrics
```

---

## 20.5 Event-Driven Architecture

### Event Publishing

```python
class EventBus:
    """Simple event bus with Celery"""
    
    @staticmethod
    def publish(event_type: str, data: dict):
        """Publish event"""
        # Send to Celery task
        handle_event_task.delay(event_type, data)

@celery_app.task(name='handle_event')
def handle_event_task(event_type: str, data: dict):
    """Handle event"""
    handlers = {
        'user.created': [
            send_welcome_email_handler,
            create_user_profile_handler,
            notify_admin_handler
        ],
        'order.placed': [
            process_payment_handler,
            send_confirmation_handler,
            update_inventory_handler
        ]
    }
    
    # Execute all handlers
    for handler in handlers.get(event_type, []):
        handler.delay(data)

# Event handlers
@celery_app.task
def send_welcome_email_handler(data: dict):
    send_email(data['email'], "Welcome!", "...")

@celery_app.task
def create_user_profile_handler(data: dict):
    create_profile(data['user_id'])

# Publish events
@app.post("/users")
async def create_user(user_data: UserCreate):
    user = create_user_in_db(user_data)
    
    # Publish event
    EventBus.publish('user.created', {
        'user_id': user.user_id,
        'email': user.email
    })
    
    return user
```

---

## 20.6 Error Handling & Retries

### Retry Logic

```python
@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={'max_retries': 5},
    retry_backoff=True,  # Exponential backoff
    retry_backoff_max=600,  # Max 10 minutes
    retry_jitter=True  # Add randomness
)
def unreliable_task(self, data):
    """Task that might fail"""
    # Attempt operation
    result = call_external_api(data)
    return result
```

### Custom Retry

```python
@celery_app.task(bind=True, max_retries=3)
def custom_retry_task(self, user_id: str):
    try:
        # Attempt operation
        result = risky_operation(user_id)
        return result
    
    except NetworkError as exc:
        # Retry after 60 seconds
        raise self.retry(exc=exc, countdown=60)
    
    except ValidationError:
        # Don't retry validation errors
        raise
    
    except Exception as exc:
        # Retry with exponential backoff
        countdown = 2 ** self.request.retries  # 2, 4, 8 seconds
        raise self.retry(exc=exc, countdown=countdown)
```

### Dead Letter Queue

```python
@celery_app.task(bind=True)
def process_task(self, data):
    try:
        # Process
        return process(data)
    except Exception as exc:
        # Max retries exhausted
        if self.request.retries >= self.max_retries:
            # Send to dead letter queue
            dead_letter_queue.enqueue(
                'failed_task',
                task_name=self.name,
                data=data,
                error=str(exc)
            )
        raise self.retry(exc=exc)
```

---

## 20.7 Monitoring Queues

### Celery Flower

```bash
pip install flower
celery -A celery_app flower
```

Visit http://localhost:5555

### Custom Monitoring

```python
from celery import Celery
from celery.events import EventReceiver

def monitor_celery():
    """Monitor Celery events"""
    app = Celery()
    
    def on_task_sent(event):
        print(f"Task sent: {event['uuid']}")
    
    def on_task_succeeded(event):
        print(f"Task succeeded: {event['uuid']}")
    
    def on_task_failed(event):
        print(f"Task failed: {event['uuid']}")
    
    with app.connection() as connection:
        recv = EventReceiver(
            connection,
            handlers={
                'task-sent': on_task_sent,
                'task-succeeded': on_task_succeeded,
                'task-failed': on_task_failed,
            }
        )
        recv.capture(limit=None, timeout=None)
```

### Health Check

```python
@app.get("/health/celery")
async def celery_health():
    """Check Celery health"""
    try:
        # Inspect Celery
        inspect = celery_app.control.inspect()
        
        # Get stats
        stats = inspect.stats()
        active = inspect.active()
        
        if not stats:
            return {"status": "unhealthy", "error": "No workers"}
        
        return {
            "status": "healthy",
            "workers": len(stats),
            "active_tasks": sum(len(tasks) for tasks in active.values())
        }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
```

---

## 20.8 PHTN's Queue System

### Complete Implementation

```python
# phtn_celery.py
from celery import Celery

celery_app = Celery(
    'phtn',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/1'
)

celery_app.conf.update(
    task_serializer='json',
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_routes={
        'phtn.ai.*': {'queue': 'ai'},
        'phtn.email.*': {'queue': 'email'},
        'phtn.reports.*': {'queue': 'reports'},
    },
    task_annotations={
        'phtn.ai.execute_agent': {'rate_limit': '10/m'},
        'phtn.email.send': {'rate_limit': '100/m'},
    }
)

# AI agent execution
@celery_app.task(name='phtn.ai.execute_agent')
def execute_agent_task(agent_id: str, input_data: dict):
    """Execute AI agent"""
    from phtn.services import AgentService
    
    service = AgentService()
    result = service.execute_agent(agent_id, input_data)
    return result

# Email tasks
@celery_app.task(name='phtn.email.send')
def send_email_task(to: str, subject: str, body: str):
    """Send email"""
    from phtn.services import EmailService
    
    service = EmailService()
    service.send(to, subject, body)

# Report generation
@celery_app.task(name='phtn.reports.generate')
def generate_report_task(report_type: str, params: dict):
    """Generate report"""
    from phtn.services import ReportService
    
    service = ReportService()
    report = service.generate(report_type, params)
    return report
```

---

## 20.9 Hands-On Projects

### Project 20.1: Task Queue System
Build complete task queue with workers.

### Project 20.2: Email Queue
Queue and process email sending.

### Project 20.3: Scheduled Jobs
Implement cron-like scheduled tasks.

### Project 20.4: Event System
Build event-driven architecture.

### Project 20.5: Background Processing
Process large data sets in background.

---

## 20.10 Key Takeaways

✅ **Message queues enable async processing**  
✅ **Celery is production-ready task queue**  
✅ **Use separate queues for different task types**  
✅ **Implement retry logic for failures**  
✅ **Monitor queue health and metrics**  
✅ **Beat scheduler for periodic tasks**  
✅ **Event-driven architecture with queues**  
✅ **PHTN uses queues for AI agent execution**  

---

## What's Next?

In **Chapter 21: Observability**, you'll learn:
- Logging best practices
- Metrics and monitoring
- Distributed tracing
- APM tools
- Production debugging

**Continue to:** `book/chapters/21_observability.md`

---

**End of Chapter 20**

Total Pages: ~40
