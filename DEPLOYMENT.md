# Deployment Guide

Production deployment guide for CDR Processing System.

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum
- 20GB disk space
- Domain name (optional)
- SSL certificate (recommended)

## Quick Deploy

### 1. Clone Repository

```bash
git clone https://github.com/vadirajh/cdr-processor.git
cd cdr-processor
```

### 2. Configure Environment

```bash
cat > .env.production << 'EOF'
# Database
DATABASE_URL=postgresql://prod_user:CHANGE_PASSWORD@db:5432/cdr_db
POSTGRES_USER=prod_user
POSTGRES_PASSWORD=CHANGE_PASSWORD
POSTGRES_DB=cdr_db

# API
API_URL=https://api.yourdomain.com
WS_URL=wss://api.yourdomain.com

# Security
SECRET_KEY=GENERATE_RANDOM_KEY
ALLOWED_ORIGINS=https://yourdomain.com
EOF
```

### 3. Start Services

```bash
docker-compose up -d
```

### 4. Verify

```bash
docker-compose ps
docker-compose logs -f
curl http://localhost:8000/
```

## Production Configuration

### Generate Secrets

```bash
# Random secret key
openssl rand -hex 32

# Database password
openssl rand -base64 32
```

### SSL Certificate

Using Let's Encrypt:

```bash
# Install certbot
sudo apt-get install certbot

# Get certificate
sudo certbot certonly --standalone -d yourdomain.com

# Copy to project
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/
```

### Firewall

```bash
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable
```

## Monitoring

### Health Checks

```bash
# API health
curl http://localhost:8000/

# Service status
docker-compose ps

# Resource usage
docker stats
```

### Logs

```bash
# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Export logs
docker-compose logs > app.log
```

## Backup Strategy

### Database Backup

Create backup script:

```bash
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"
FILE="$BACKUP_DIR/backup_$DATE.sql"

docker-compose exec -T db pg_dump -U prod_user cdr_db > $FILE
gzip $FILE

# Keep last 7 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +7 -delete

echo "Backup complete: $FILE.gz"
EOF

chmod +x backup.sh
```

Add to crontab (daily 2 AM):

```bash
crontab -e
# Add: 0 2 * * * /path/to/backup.sh
```

### Restore Backup

```bash
gunzip backup_20250106_020000.sql.gz
docker-compose exec -T db psql -U prod_user cdr_db < backup_20250106_020000.sql
```

## Scaling

### Horizontal Scaling

```bash
# Scale backend to 3 instances
docker-compose up -d --scale backend=3
```

### Vertical Scaling

Resource requirements:

**Minimum**:
- 2 CPU cores
- 4GB RAM
- 20GB disk

**Recommended**:
- 4 CPU cores
- 8GB RAM
- 50GB disk

**At Scale** (1M+ records):
- 8 CPU cores
- 16GB RAM
- 100GB disk

## Updates

### Update Application

```bash
# Pull latest
git pull origin main

# Rebuild and restart
docker-compose up -d --build

# Verify
curl http://localhost:8000/
```

### Database Migration

```bash
# Backup first!
./backup.sh

# Run migrations
docker-compose exec backend alembic upgrade head
```

## Troubleshooting

### Service Won't Start

```bash
# Check logs
docker-compose logs <service>

# Restart
docker-compose restart <service>

# Rebuild
docker-compose up --build -d
```

### Database Issues

```bash
# Check database
docker-compose logs db

# Restart with fresh DB
docker-compose down -v
docker-compose up --build
```

### High Resource Usage

```bash
# Check usage
docker stats

# Limit in docker-compose.yml:
deploy:
  resources:
    limits:
      cpus: '2.0'
      memory: 2G
```

### Port Conflicts

Edit `docker-compose.yml`:

```yaml
ports:
  - "3001:80"   # Frontend
  - "8001:8000" # Backend
```

## Rollback

```bash
# Stop current
docker-compose down

# Restore database
gunzip backup_LAST_GOOD.sql.gz
docker-compose exec -T db psql -U prod_user cdr_db < backup_LAST_GOOD.sql

# Checkout previous version
git checkout PREVIOUS_TAG

# Rebuild
docker-compose up -d --build
```

## Security Checklist

- [ ] Change all default passwords
- [ ] Use strong passwords (20+ chars)
- [ ] Enable SSL/HTTPS
- [ ] Configure firewall
- [ ] Set ALLOWED_ORIGINS correctly
- [ ] Keep secrets in .env files
- [ ] Never commit .env files
- [ ] Regular security updates
- [ ] Enable database SSL
- [ ] Add rate limiting

## Cost Optimization

### Cloud Providers

**AWS**:
- EC2 t3.medium: ~$30/month
- RDS PostgreSQL: ~$50/month
- Total: ~$80/month

**DigitalOcean**:
- Droplet 4GB: ~$24/month
- Managed DB: ~$15/month
- Total: ~$40/month

**Self-hosted VPS**:
- 4GB VPS: $10-20/month

## Performance Tuning

### Database

```sql
-- Add indexes
CREATE INDEX CONCURRENTLY idx_created_at 
  ON usage_records(created_at);

-- Analyze tables
ANALYZE usage_records;

-- Vacuum
VACUUM ANALYZE usage_records;
```

### Application

```python
# Increase workers
uvicorn app.main:app --workers 4
```

## Maintenance

### Regular Tasks

**Daily**:
- Check logs for errors
- Verify backups completed
- Monitor disk space

**Weekly**:
- Review resource usage
- Check for updates
- Test restores

**Monthly**:
- Security updates
- Database optimization
- Log rotation

### Cleanup

```bash
# Remove unused images
docker image prune -a

# Remove old logs
find logs/ -mtime +30 -delete

# Remove old backups
find backups/ -mtime +30 -delete
```

## Compliance

### Data Retention

```sql
-- Delete records older than 90 days
DELETE FROM usage_records 
WHERE created_at < NOW() - INTERVAL '90 days';
```

Add to cron:

```bash
# Weekly cleanup
0 3 * * 0 docker-compose exec -T db psql -U prod_user \
  -c "DELETE FROM usage_records WHERE created_at < NOW() - INTERVAL '90 days';"
```

## Support

For deployment issues:

1. Check logs: `docker-compose logs`
2. Review docs: README.md
3. Check GitHub issues
4. Contact support

## Production Checklist

- [ ] Environment configured
- [ ] Secrets generated
- [ ] SSL certificate installed
- [ ] Firewall configured
- [ ] Backups automated
- [ ] Monitoring setup
- [ ] Health checks working
- [ ] Logs rotating
- [ ] Database optimized
- [ ] Documentation updated

---

Last Updated: 2025-10-06
