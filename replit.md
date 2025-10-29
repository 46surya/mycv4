# PHTN AI Platform - Replit Setup

## Overview
This is a comprehensive RBAC (Role-Based Access Control) system with an 8-level hierarchical multi-tenant architecture built with FastAPI and PostgreSQL.

## Project Information
- **Framework**: FastAPI 0.115.2
- **Python Version**: 3.11
- **Database**: PostgreSQL (Neon)
- **Port**: 5000
- **Environment**: Development

## Recent Changes
- **2025-10-29**: Initial Replit setup completed
  - Installed Python 3.11 and all dependencies
  - Configured PostgreSQL database with Neon
  - Seeded database with complete RBAC schema and 16 test users
  - Fixed database connection to use DATABASE_URL environment variable
  - Made OpenAI plugin optional (disabled by default)
  - Configured server to run on port 5000
  - Set up VM deployment configuration

## Project Architecture

### 8-Level Hierarchy
```
Platform → Tenant Group → Tenant → Domain → Team → User → Project → AI Agent
```

### Key Features
- Complete RBAC implementation with 13 roles and 61 permissions
- JWT-based authentication (currently disabled for development)
- Multi-tenant architecture with 4 domains and 9 teams
- 16 pre-populated test users with various roles
- External authentication support (Okta, Azure AD, Google)
- WebSocket support for LangFlow integration
- Comprehensive API documentation at `/api/docs`
- Health monitoring and metrics endpoints

### Database
- **Provider**: Neon (PostgreSQL 16.9)
- **Schema**: 19+ tables with complete relationships
- **Users**: 16 test users pre-populated
- **Credentials**: See documentation in `api/features/tenant_management/docs/`

### Test Users
| Email | Password | Role |
|-------|----------|------|
| superadmin@phtn.ai | SuperAdmin@2024 | Platform Admin |
| tg.admin@phtn.ai | TgAdmin@123 | Tenant Platform Admin |
| eng.admin@phtn.ai | EngAdmin@123 | Domain Admin |
| aiml.lead@phtn.ai | AimlLead@123 | Team + Architect |

Full list of 16 users available in project documentation.

## Configuration

### Environment Variables
The following environment variables are automatically available:
- `DATABASE_URL`: PostgreSQL connection string (Neon)
- `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`: Individual DB params
- `PORT`: Server port (default: 5000)
- `ENVIRONMENT`: development
- `DEBUG`: true

### Optional API Keys
For full functionality, add these secrets via Replit Secrets:
- `OPENAI_API_KEY_ADMIN`: OpenAI organization API key (for FinOps features)
- `OPENAI_API_KEY`: OpenAI API key (for AI features)
- `LANGWATCH_API_KEY`: LangWatch monitoring (optional)

## Running the Application

### Development Server
The server runs automatically via the configured workflow. It starts on port 5000 and connects to the PostgreSQL database.

### Endpoints
- **API Documentation**: http://localhost:5000/api/docs
- **Health Check**: http://localhost:5000/health
- **Metrics**: http://localhost:5000/metrics
- **Auth Login**: http://localhost:5000/api/v1/auth/user-login

### Testing Authentication
```bash
curl -X POST "http://localhost:5000/api/v1/auth/user-login" \
  -H "Content-Type: application/json" \
  -d '{"email": "superadmin@phtn.ai", "password": "SuperAdmin@2024"}'
```

## Project Structure
```
.
├── api/                    # API routes and features
│   ├── features/          # Feature modules
│   │   ├── auth/         # Authentication & RBAC
│   │   ├── tenant_management/  # Multi-tenant management
│   │   ├── dashboard/    # FinOps & TechOps dashboards
│   │   └── catalogs/     # Agent, model, tool catalogs
│   ├── ontology/         # Ontological intelligence
│   ├── websockets/       # WebSocket handlers
│   └── langflow_integration/  # LangFlow bridge
├── core/                  # Core framework
│   ├── config.py         # Configuration management
│   ├── middleware.py     # Custom middleware
│   └── auth.py           # Auth middleware
├── database/             # Database models
├── sql/                  # Database scripts
│   └── new/environments/ # Seed scripts
├── tests/                # Test suite
├── utils/                # Utilities
├── plugins/              # Plugin system
└── main.py              # Application entry point
```

## Documentation
- **Main Guide**: `api/features/tenant_management/docs/TENANT_MANAGEMENT_COMPLETE_GUIDE.md`
- **API Documentation**: `api/features/tenant_management/docs/API_DOCUMENTATION_FOR_FRONTEND.md`
- **External Auth**: `api/features/auth/docs/EXTERNAL_AUTH_COMPLETE_GUIDE.md`
- **Testing Guide**: `tests/README.md`

## Troubleshooting

### Database Connection Issues
- Database connection is configured to use `DATABASE_URL` environment variable
- Connection pool is initialized on startup
- Check `/health` endpoint to verify database connectivity

### Missing Features
Some features require optional API keys:
- **FinOps Dashboard**: Requires `OPENAI_API_KEY_ADMIN`
- **AI Features**: Requires `OPENAI_API_KEY`
- **Monitoring**: Requires `LANGWATCH_API_KEY`

### Redis Warnings
Redis is optional and only needed for rate limiting and caching. The application runs without it.

## Deployment
The application is configured for VM deployment using the built-in Replit deployment system. The deployment will:
- Use the VM target (always running)
- Execute `python main.py` to start the server
- Maintain state in server memory
- Suitable for WebSocket connections and long-running operations

## Notes
- Authentication middleware is disabled by default for easier development
- Rate limiting is disabled by default
- Debug mode is enabled in development
- Auto-reload is enabled for code changes
- OpenTelemetry instrumentation is configured but can be disabled via environment variables

## Status
✅ **Setup Complete** - The application is fully configured and running in the Replit environment.
