# 🚀 Production Deployment Guide

This guide covers deploying the Scalable Orchestrator in a production environment with high availability, security, and monitoring.

## 📋 Prerequisites

### System Requirements
- **Docker**: 20.10+ with Docker Compose v2
- **Memory**: Minimum 4GB RAM (8GB+ recommended)
- **CPU**: 2+ cores (4+ cores recommended)
- **Storage**: 20GB+ available space
- **Network**: Stable internet connection

### Security Requirements
- Non-root user with Docker permissions
- Firewall configured (ports 80, 443, 6379 internal only)
- SSL certificates (for HTTPS)
- Secrets management system

## 🏗️ Production Architecture

```
Internet → Nginx (Load Balancer) → Orchestrator Instances → Redis Cluster
                ↓
        Prometheus ← Metrics ← Grafana Dashboard
```

## 🔧 Configuration

### 1. Environment Variables

Create a `.env.prod` file:

```bash
# Application
VERSION=v1.0.0
LOG_LEVEL=INFO
WORKER_COUNT=8
MAX_CONCURRENT_TASKS=500

# Database
REDIS_URL=redis://redis:6379/0

# Security
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=your-secure-password

# Docker Registry
DOCKER_REGISTRY=your-registry.com
```

### 2. Build Production Image

```bash
# Build the production image
./scripts/build-production.sh

# Or with custom settings
VERSION=v1.2.3 PUSH=true ./scripts/build-production.sh
```

### 3. SSL Certificates

Place SSL certificates in `scripts/nginx/ssl/`:
```
scripts/nginx/ssl/
├── cert.pem
└── key.pem
```

### 4. Secrets Management

Create `scripts/secrets/` directory with sensitive files:
```
scripts/secrets/
├── redis.password
├── api.key
└── jwt.secret
```

## 🚀 Deployment Steps

### 1. Production Deployment

```bash
# Navigate to scripts directory
cd scripts/

# Deploy with production compose file
docker-compose -f docker-compose.prod.yml up -d

# Check services status
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f orchestrator
```

### 2. Health Verification

```bash
# Check application health
curl http://localhost/health

# Check metrics
curl http://localhost/metrics

# Check Redis
docker exec orchestrator-redis-prod redis-cli ping
```

### 3. Load Testing

```bash
# Run performance tests
python tests/performance/load_test.py --url http://localhost --concurrent 100
```

## 📊 Monitoring & Observability

### Grafana Dashboard
- **URL**: http://localhost:3000
- **Username**: admin
- **Password**: (from GRAFANA_ADMIN_PASSWORD)

### Prometheus Metrics
- **URL**: http://localhost:9090
- **Targets**: http://localhost:9090/targets

### Key Metrics to Monitor
- Request rate and latency
- Task queue lengths
- Redis memory usage
- Worker pool utilization
- Error rates

## 🔒 Security Hardening

### 1. Network Security
```bash
# Configure firewall (Ubuntu/Debian)
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw deny 6379/tcp   # Redis (internal only)
sudo ufw enable
```

### 2. Container Security
- Images run as non-root user
- Read-only filesystems where possible
- Resource limits enforced
- Security scanning with Trivy

### 3. Application Security
- Rate limiting enabled
- Input validation
- Secure headers
- HTTPS enforcement (when SSL configured)

## 📈 Scaling

### Horizontal Scaling

1. **Multiple Orchestrator Instances**:
```yaml
# In docker-compose.prod.yml
orchestrator-1:
  # ... same config
orchestrator-2:
  # ... same config
orchestrator-3:
  # ... same config
```

2. **Update Nginx Upstream**:
```nginx
upstream orchestrator_backend {
    server orchestrator-1:8000;
    server orchestrator-2:8000;
    server orchestrator-3:8000;
}
```

### Vertical Scaling

Adjust resource limits in `docker-compose.prod.yml`:
```yaml
deploy:
  resources:
    limits:
      memory: 2G      # Increase memory
      cpus: '2.0'     # Increase CPU
```

## 🔄 Backup & Recovery

### Redis Backup
```bash
# Create backup
docker exec orchestrator-redis-prod redis-cli BGSAVE

# Copy backup file
docker cp orchestrator-redis-prod:/data/dump.rdb ./backup/
```

### Application Logs
```bash
# Archive logs
docker-compose -f docker-compose.prod.yml logs --no-color > logs/app-$(date +%Y%m%d).log
```

## 🚨 Troubleshooting

### Common Issues

1. **High Memory Usage**:
   - Check Redis memory: `docker exec orchestrator-redis-prod redis-cli info memory`
   - Adjust maxmemory in redis.conf
   - Monitor task queue sizes

2. **Slow Response Times**:
   - Check worker pool utilization
   - Increase WORKER_COUNT
   - Scale horizontally

3. **Connection Errors**:
   - Verify Redis connectivity
   - Check network configuration
   - Review firewall rules

### Debug Commands

```bash
# Check container resources
docker stats

# View detailed logs
docker-compose -f docker-compose.prod.yml logs --tail=100 orchestrator

# Execute commands in container
docker exec -it orchestrator-app-prod /bin/bash

# Check Redis status
docker exec orchestrator-redis-prod redis-cli info
```

## 📋 Maintenance

### Regular Tasks

1. **Update Images**:
```bash
# Pull latest images
docker-compose -f docker-compose.prod.yml pull

# Restart services
docker-compose -f docker-compose.prod.yml up -d
```

2. **Clean Up**:
```bash
# Remove unused images
docker image prune -f

# Remove unused volumes
docker volume prune -f
```

3. **Monitor Logs**:
```bash
# Rotate logs
logrotate /etc/logrotate.d/docker-containers
```

### Performance Tuning

1. **Redis Optimization**:
   - Adjust memory policies
   - Enable persistence settings
   - Monitor slow queries

2. **Application Tuning**:
   - Optimize worker count
   - Adjust concurrency limits
   - Profile memory usage

## 🆘 Emergency Procedures

### Service Recovery
```bash
# Quick restart
docker-compose -f docker-compose.prod.yml restart orchestrator

# Full rebuild
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml up -d --build
```

### Data Recovery
```bash
# Restore Redis from backup
docker cp ./backup/dump.rdb orchestrator-redis-prod:/data/
docker-compose -f docker-compose.prod.yml restart redis
```

## 📞 Support

For production support:
1. Check logs first: `docker-compose logs`
2. Review metrics in Grafana
3. Consult troubleshooting section
4. Contact development team with logs and metrics

---

**🎯 Production Checklist**
- [ ] SSL certificates configured
- [ ] Secrets properly managed
- [ ] Monitoring dashboards setup
- [ ] Backup procedures tested
- [ ] Load testing completed
- [ ] Security hardening applied
- [ ] Documentation updated
- [ ] Team trained on operations
