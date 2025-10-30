# Appendix B: Glossary of Terms

Comprehensive definitions of key terms used throughout the book.

---

## A

**Access Token**  
Short-lived JWT token used to authenticate API requests. Typically expires in 15 minutes.

**Agent**  
In PHTN context, an AI workflow/application that executes tasks using LangFlow.

**Alembic**  
Database migration tool for SQLAlchemy, used to manage schema changes.

**API (Application Programming Interface)**  
Interface that allows different software systems to communicate.

**APM (Application Performance Monitoring)**  
Tools and practices for monitoring application performance (e.g., Datadog, New Relic).

**Async/Await**  
Python syntax for asynchronous programming, enabling concurrent execution.

**Authentication**  
Process of verifying user identity (who you are).

**Authorization**  
Process of verifying user permissions (what you can do).

---

## B

**bcrypt**  
Password hashing algorithm designed to be slow and resistant to brute force attacks.

**Background Task**  
Task that runs asynchronously without blocking the main request/response cycle.

**Blacklist**  
List of revoked tokens that should no longer be accepted.

---

## C

**Celery**  
Distributed task queue for Python, used for background jobs and scheduled tasks.

**CORS (Cross-Origin Resource Sharing)**  
HTTP mechanism allowing servers to indicate which origins can access resources.

**Connection Pool**  
Cache of database connections that can be reused, improving performance.

**Context Manager**  
Python construct (with statement) that handles resource setup and cleanup.

---

## D

**DAO (Data Access Object)**  
See Repository Pattern.

**Dependency Injection**  
Design pattern where dependencies are provided to a component rather than created internally.

**Domain**  
In PHTN, a functional area within a tenant (e.g., Engineering, Sales).

**DTO (Data Transfer Object)**  
Object used to transfer data between layers (often Pydantic models in FastAPI).

---

## E

**Eager Loading**  
Loading related data in a single query to avoid N+1 problem.

**Event Loop**  
Core of async programming; schedules and executes async tasks.

---

## F

**FastAPI**  
Modern, fast Python web framework for building APIs.

**Flow**  
In LangFlow, a visual workflow connecting AI components.

---

## G

**Grafana**  
Visualization and analytics platform, often used with Prometheus.

---

## H

**Hash**  
One-way cryptographic function that converts data into fixed-size string.

**Hierarchy**  
In PHTN, the 8-level organizational structure (Platform → Agent).

**HTTPS**  
Secure version of HTTP using TLS/SSL encryption.

---

## I

**Idempotent**  
Operation that produces same result regardless of how many times it's executed.

**Intent**  
In ontology, the user's goal or purpose extracted from a query.

---

## J

**Jinja2**  
Template engine for Python (not heavily used in this book).

**JWT (JSON Web Token)**  
Compact token format for securely transmitting information between parties.

---

## K

**Knowledge Graph**  
Network of entities and their relationships, used in ontological intelligence.

---

## L

**LangFlow**  
Visual AI workflow builder for creating and executing AI agents.

**Lazy Loading**  
Loading data only when accessed (opposite of eager loading).

---

## M

**Middleware**  
Software layer that processes requests/responses between client and application.

**Migration**  
Process of updating database schema (tables, columns, etc.).

**Multi-Tenant**  
Architecture where single application instance serves multiple customers (tenants).

---

## N

**N+1 Problem**  
Performance issue where querying N items requires N+1 database queries.

**Neon**  
Serverless PostgreSQL platform (what PHTN uses).

---

## O

**Ontology**  
Formal representation of knowledge and relationships in a domain.

**ORM (Object-Relational Mapping)**  
Technique for converting between database tables and programming objects (SQLAlchemy).

---

## P

**Payload**  
Data contained in JWT token or HTTP request body.

**Pepper**  
Secret value added to passwords before hashing (in addition to salt).

**Platform**  
In PHTN, the top level of the hierarchy (the entire system).

**Prometheus**  
Open-source monitoring and alerting toolkit.

**Pub/Sub (Publish-Subscribe)**  
Messaging pattern where publishers send messages to subscribers via channels.

**Pydantic**  
Data validation library using Python type hints.

---

## Q

**Query Parameter**  
Parameter passed in URL query string (?key=value).

---

## R

**RBAC (Role-Based Access Control)**  
Access control method based on user roles and permissions.

**Redis**  
In-memory data store used for caching, sessions, and queues.

**Refresh Token**  
Long-lived token used to obtain new access tokens without re-authentication.

**Repository Pattern**  
Design pattern that abstracts data access logic into repository classes.

**REST (Representational State Transfer)**  
Architectural style for designing networked applications using HTTP.

---

## S

**Salt**  
Random data added to passwords before hashing to prevent rainbow table attacks.

**Schema**  
Structure/definition of data (database tables, API models).

**Sentry**  
Error tracking and monitoring platform.

**Service Layer**  
Layer containing business logic, sits between controllers and repositories.

**Session**  
Database connection or user authentication session.

**SQLAlchemy**  
Python SQL toolkit and ORM.

---

## T

**Tenant**  
In multi-tenant architecture, an isolated customer/organization.

**Tenant Group**  
In PHTN, a collection of related tenants.

**Token**  
Authentication credential (often JWT).

**Tracing**  
Following a request's journey through distributed system.

---

## U

**Unit of Work**  
Pattern that maintains list of objects affected by transaction.

**Uvicorn**  
ASGI server for running FastAPI applications.

---

## V

**Validation**  
Process of verifying data meets requirements (Pydantic).

---

## W

**WebSocket**  
Protocol for bidirectional, real-time communication over TCP.

**Workflow**  
Sequence of operations; in PHTN context, a configured background process.

---

## X

**X-Headers**  
Custom HTTP headers (e.g., X-Request-ID).

---

## Additional Terms

**200 OK**  
HTTP status code indicating successful request.

**401 Unauthorized**  
HTTP status code indicating missing or invalid authentication.

**403 Forbidden**  
HTTP status code indicating authenticated but not authorized.

**404 Not Found**  
HTTP status code indicating resource doesn't exist.

**500 Internal Server Error**  
HTTP status code indicating server error.

---

**End of Glossary**
