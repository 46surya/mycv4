# MYC-X Deployment Guide

## 🚀 Quick Start

### Option 1: MYC-X Standalone (Recommended for Getting Started)

This is the simplest deployment that runs just the MYC-X platform.

**Requirements**:
- Node.js 20+
- PostgreSQL database
- OpenAI API key

**Setup**:
```bash
# 1. Clone the repository
git clone https://github.com/your-org/mycx_v3.git
cd mycx_v3

# 2. Install dependencies
npm install

# 3. Configure environment variables
cp .env.example .env
# Edit .env and set:
#   DATABASE_URL=postgresql://...
#   OPENAI_API_KEY=sk-...

# 4. Initialize database
npm run db:push

# 5. Start the application
npm run dev  # Development
# or
npm run build && npm start  # Production
```

**Access**: Open http://localhost:5000

---

## 🏗️ Full Microservices Deployment

For enterprise features including advanced RBAC, multi-tenancy, and enhanced AI capabilities.

### Architecture Overview

```
┌─────────────────────────────────────────────┐
│  MYC-X Frontend (React) - Port 5000         │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│  MYC-X API Gateway (Express) - Port 5000   │
└─┬──────────────┬───────────────┬────────────┘
  │              │               │
  ▼              ▼               ▼
┌──────┐  ┌─────────────┐  ┌─────────────┐
│ MYC-X│  │ pmiddleware │  │   pagents   │
│ Core │  │ (Python)    │  │  (Python)   │
│      │  │ Port 8000   │  │  Port 8001  │
└──────┘  └─────────────┘  └─────────────┘
```

### Service 1: MYC-X Core Platform

**Repository**: This repository

**Setup**:
```bash
# Follow Option 1 setup above, then add:
echo "PMIDDLEWARE_ENABLED=true" >> .env
echo "PMIDDLEWARE_URL=http://localhost:8000" >> .env
echo "PAGENTS_ENABLED=true" >> .env
echo "PAGENTS_URL=http://localhost:8001" >> .env

# Restart the application
npm run dev
```

**Features**:
- React frontend
- API Gateway for service routing
- Basic RBAC (8 roles)
- Natural language agent creation
- FinOps/TechOps dashboards
- Visual workflow builder (ReactFlow)

---

### Service 2: pmiddleware (Advanced RBAC)

**Repository**: https://github.com/46surya/pmiddleware

**Setup**:
```bash
# 1. Clone in separate directory
git clone https://github.com/46surya/pmiddleware.git
cd pmiddleware

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cat > .env << EOF
DATABASE_URL=postgresql://...  # Same as MYC-X
JWT_SECRET_KEY=$(openssl rand -hex 32)
REDIS_URL=redis://localhost:6379
HOST=0.0.0.0
PORT=8000
EOF

# 5. Initialize database (creates 19+ tables)
python -c "from api.features.auth.database import init_db_tables; import asyncio; asyncio.run(init_db_tables())"

# 6. Start the service
python main.py
```

**Features**:
- 8-level RBAC hierarchy (Platform → Tenant Group → Tenant → Domain → Team → User → Project → AI Agent)
- 13 predefined roles with 61 granular permissions
- JWT authentication
- Multi-tenant management
- LangFlow integration
- Ontological intelligence engine
- OpenTelemetry/Prometheus/Jaeger observability

**API Documentation**: http://localhost:8000/api/docs

---

### Service 3: pagents (Advanced AI Agents)

**Repository**: https://github.com/46surya/pagents

**Setup**:
```bash
# 1. Clone in separate directory
git clone https://github.com/46surya/pagents.git
cd pagents

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cat > .env << EOF
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_APPLICATION_CREDENTIALS=/path/to/gcp-key.json
GOOGLE_CLOUD_PROJECT=your-project-id
HOST=0.0.0.0
PORT=8001
EOF

# 5. Start the service
python server.py
```

**Features**:
- Super Flow Agent orchestration
- Multi-model support (OpenAI, Anthropic Claude, Google Vertex AI)
- MCP (Model Context Protocol) integration
- Agent tree hierarchies
- Advanced tracing and monitoring

**API Documentation**: http://localhost:8001/docs

---

## 🐳 Docker Compose Deployment

For production deployments, use Docker Compose to orchestrate all services:

**docker-compose.yml**:
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: mycx
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: mycx
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  mycx:
    build: .
    ports:
      - "5000:5000"
    environment:
      DATABASE_URL: postgresql://mycx:${DB_PASSWORD}@postgres:5432/mycx
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      PMIDDLEWARE_ENABLED: "true"
      PMIDDLEWARE_URL: http://pmiddleware:8000
      PAGENTS_ENABLED: "true"
      PAGENTS_URL: http://pagents:8001
    depends_on:
      - postgres
      - pmiddleware
      - pagents

  pmiddleware:
    image: pmiddleware:latest
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://mycx:${DB_PASSWORD}@postgres:5432/mycx
      JWT_SECRET_KEY: ${JWT_SECRET_KEY}
      REDIS_URL: redis://redis:6379
    depends_on:
      - postgres
      - redis

  pagents:
    image: pagents:latest
    ports:
      - "8001:8001"
    environment:
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
      GOOGLE_APPLICATION_CREDENTIALS: /app/gcp-key.json
    volumes:
      - ./gcp-key.json:/app/gcp-key.json:ro

volumes:
  postgres_data:
```

**Deploy**:
```bash
# Create .env file with secrets
cat > .env << EOF
DB_PASSWORD=$(openssl rand -hex 16)
JWT_SECRET_KEY=$(openssl rand -hex 32)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
EOF

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

---

## ☸️ Kubernetes Deployment

For cloud-native deployments at scale:

```yaml
# mycx-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mycx
spec:
  replicas: 3
  selector:
    matchLabels:
      app: mycx
  template:
    metadata:
      labels:
        app: mycx
    spec:
      containers:
      - name: mycx
        image: mycx:latest
        ports:
        - containerPort: 5000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: mycx-secrets
              key: database-url
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: mycx-secrets
              key: openai-api-key
---
apiVersion: v1
kind: Service
metadata:
  name: mycx
spec:
  selector:
    app: mycx
  ports:
  - port: 80
    targetPort: 5000
  type: LoadBalancer
```

Apply:
```bash
kubectl apply -f mycx-deployment.yaml
kubectl apply -f pmiddleware-deployment.yaml
kubectl apply -f pagents-deployment.yaml
```

---

## 🔐 Security Best Practices

### Environment Variables
- Never commit `.env` files to version control
- Use secret management services (AWS Secrets Manager, Azure Key Vault, etc.)
- Rotate API keys regularly
- Use different keys for development/staging/production

### Database
- Use strong passwords
- Enable SSL/TLS connections
- Regular backups
- Restrict network access

### API Gateway
- Enable CORS only for trusted domains
- Implement rate limiting
- Use HTTPS in production
- Monitor for suspicious activity

---

## 📊 Monitoring

### Health Checks

**MYC-X**:
- http://localhost:5000/api/services/status

**pmiddleware**:
- http://localhost:8000/health
- http://localhost:8000/health/ready
- http://localhost:8000/health/live
- http://localhost:8000/metrics (Prometheus)

**pagents**:
- http://localhost:8001/health

### Observability Stack (pmiddleware)

When pmiddleware is enabled, you get full observability:

**Prometheus** (metrics):
```bash
# Add to prometheus.yml
scrape_configs:
  - job_name: 'pmiddleware'
    static_configs:
      - targets: ['localhost:8000']
```

**Jaeger** (distributed tracing):
```bash
# pmiddleware automatically exports traces
# View at http://localhost:16686
```

**Grafana** (dashboards):
- Import pmiddleware dashboards from repository

---

## 🔄 Database Migrations

### MYC-X (Drizzle ORM)
```bash
# Apply schema changes
npm run db:push

# Force push (if conflicts)
npm run db:push --force

# Generate migration files (optional)
npm run db:generate
```

### pmiddleware (SQLAlchemy)
```bash
cd pmiddleware
alembic revision --autogenerate -m "description"
alembic upgrade head
```

---

## 🧪 Testing

### End-to-End Testing
```bash
# Test MYC-X standalone
curl http://localhost:5000/api/services/status

# Test with pmiddleware
curl http://localhost:8000/health

# Test with pagents
curl http://localhost:8001/health

# Test proxied endpoint
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/middleware/v1/tenants?limit=10
```

### Load Testing
```bash
# Use Apache Bench
ab -n 1000 -c 10 http://localhost:5000/api/agents

# Use k6
k6 run load-test.js
```

---

## 🚨 Troubleshooting

### MYC-X won't start
- Check `DATABASE_URL` is correct
- Verify `OPENAI_API_KEY` is valid
- Ensure port 5000 is available
- Check logs: `npm run dev`

### pmiddleware connection failed
- Verify service is running: `curl http://localhost:8000/health`
- Check `PMIDDLEWARE_ENABLED=true` in MYC-X .env
- Ensure firewall allows port 8000
- Check pmiddleware logs

### pagents not responding
- Verify Google Cloud credentials
- Check `GOOGLE_APPLICATION_CREDENTIALS` path
- Ensure port 8001 is available
- Review pagents logs

### Database connection errors
- Verify PostgreSQL is running
- Check `DATABASE_URL` format
- Ensure database exists
- Check network connectivity

### Query parameters not working
- ✅ Fixed in v3.0.0
- API gateway now preserves query strings
- Test: `/api/middleware/v1/tenants?limit=10`

---

## 📚 Additional Resources

- [MYC-X Documentation](./replit.md)
- [pmiddleware Repository](https://github.com/46surya/pmiddleware)
- [pagents Repository](https://github.com/46surya/pagents)
- [pui UI Components](https://github.com/46surya/pui)

---

## 📞 Support

For issues or questions:
1. Check this deployment guide
2. Review `replit.md` for architecture details
3. Check service logs for error messages
4. Refer to individual service documentation

---

**Version**: 3.0.0-microservices  
**Last Updated**: October 30, 2025
