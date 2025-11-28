# Docker Deployment Guide
## Globex Secure Application

This guide explains how to build and run the Globex Secure Application using Docker.

---

## 🐳 Prerequisites

- Docker installed (version 20.10 or higher)
- Docker Compose installed (version 2.0 or higher)

### Install Docker

**Ubuntu/Debian:**
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

**Verify Installation:**
```bash
docker --version
docker-compose --version
```

---

## 🚀 Quick Start

### Option 1: Using Docker Compose (Recommended)

1. **Generate Secure Keys**

```bash
# Generate SECRET_KEY
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))"

# Generate ENCRYPTION_KEY
python3 -c "from cryptography.fernet import Fernet; print('ENCRYPTION_KEY=' + Fernet.generate_key().decode())"
```

2. **Create .env file for Docker**

Create a file named `.env.docker` with your keys:

```env
SECRET_KEY=your-generated-secret-key-here
ENCRYPTION_KEY=your-generated-encryption-key-here
```

3. **Build and Run**

```bash
# Build and start the container
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the container
docker-compose down
```

4. **Access the Application**

Open your browser and navigate to: **http://localhost:5000**

### Option 2: Using Docker Commands

1. **Build the Image**

```bash
docker build -t globex-secure-app:latest .
```

2. **Run the Container**

```bash
docker run -d \
  --name globex-secure-app \
  -p 5000:5000 \
  -e SECRET_KEY="your-secret-key" \
  -e ENCRYPTION_KEY="your-encryption-key" \
  -v globex-data:/app/data \
  -v globex-logs:/app/logs \
  globex-secure-app:latest
```

3. **View Logs**

```bash
docker logs -f globex-secure-app
```

4. **Stop the Container**

```bash
docker stop globex-secure-app
docker rm globex-secure-app
```

---

## 📁 Docker Files Explained

### Dockerfile

The Dockerfile defines how the application image is built:

- **Base Image:** Python 3.11-slim (lightweight)
- **Security:** Runs as non-root user (`appuser`)
- **Dependencies:** Installs from requirements.txt
- **Health Check:** Monitors application health
- **Port:** Exposes port 5000

### docker-compose.yml

Docker Compose orchestrates the container:

- **Service:** Single web service
- **Volumes:** Persists database and logs
- **Environment:** Configurable via environment variables
- **Network:** Isolated network for security
- **Restart Policy:** Automatically restarts on failure

### .dockerignore

Excludes unnecessary files from the Docker image:

- Virtual environments
- Cache files
- Local databases
- Documentation
- Git files

---

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key | Auto-generated |
| `ENCRYPTION_KEY` | Fernet encryption key | Auto-generated |
| `DATABASE_URL` | Database connection string | `sqlite:////app/data/secure_app.db` |
| `SESSION_LIFETIME_MINUTES` | Session timeout | `30` |
| `MAX_LOGIN_ATTEMPTS` | Failed login threshold | `5` |
| `ACCOUNT_LOCKOUT_DURATION` | Lockout duration (seconds) | `300` |

### Volumes

**app-data:** Stores the SQLite database
```bash
# Backup database
docker cp globex-secure-app:/app/data/secure_app.db ./backup.db

# Restore database
docker cp ./backup.db globex-secure-app:/app/data/secure_app.db
```

**app-logs:** Stores security logs
```bash
# View logs
docker exec globex-secure-app cat /app/logs/security.log
```

---

## 🛠️ Common Commands

### Build and Run

```bash
# Build image
docker-compose build

# Start in background
docker-compose up -d

# Start with logs visible
docker-compose up

# Rebuild and restart
docker-compose up -d --build
```

### Container Management

```bash
# View running containers
docker-compose ps

# Stop containers
docker-compose stop

# Start stopped containers
docker-compose start

# Restart containers
docker-compose restart

# Remove containers
docker-compose down

# Remove containers and volumes
docker-compose down -v
```

### Logs and Debugging

```bash
# View logs
docker-compose logs

# Follow logs
docker-compose logs -f

# View last 100 lines
docker-compose logs --tail=100

# Access container shell
docker-compose exec web bash

# View security log
docker-compose exec web cat /app/logs/security.log
```

### Database Management

```bash
# Access Python shell in container
docker-compose exec web python

# Then in Python:
>>> from app import app, db
>>> with app.app_context():
...     db.create_all()
...     print("Database initialized")
```

---

## 🔒 Security Considerations

### Production Deployment

1. **Use Strong Keys**
   - Never use default keys in production
   - Generate unique keys for each deployment
   - Store keys securely (AWS Secrets Manager, HashiCorp Vault)

2. **Enable HTTPS**
   - Use a reverse proxy (Nginx, Traefik)
   - Obtain SSL/TLS certificate (Let's Encrypt)
   - Force HTTPS redirects

3. **Use Production Database**
   - Replace SQLite with PostgreSQL or MySQL
   - Use managed database service
   - Enable connection pooling

4. **Configure Firewall**
   - Restrict port access
   - Use Docker networks
   - Implement rate limiting

5. **Regular Updates**
   - Update base image regularly
   - Update Python dependencies
   - Monitor security advisories

### Example Production Setup with Nginx

**docker-compose.prod.yml:**

```yaml
version: '3.8'

services:
  web:
    build: .
    container_name: globex-secure-app
    expose:
      - "5000"
    environment:
      - SECRET_KEY=${SECRET_KEY}
      - ENCRYPTION_KEY=${ENCRYPTION_KEY}
    volumes:
      - app-data:/app/data
      - app-logs:/app/logs
    restart: always
    networks:
      - app-network

  nginx:
    image: nginx:alpine
    container_name: globex-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - web
    restart: always
    networks:
      - app-network

volumes:
  app-data:
  app-logs:

networks:
  app-network:
    driver: bridge
```

---

## 🧪 Testing the Docker Setup

### Health Check

```bash
# Check container health
docker-compose ps

# Manual health check
curl http://localhost:5000
```

### Functionality Test

1. **Register a User**
   - Navigate to http://localhost:5000/register
   - Create an account
   - Verify password hashing works

2. **Test Login**
   - Login with created account
   - Verify session management

3. **Test Encryption**
   - Add sensitive data
   - Verify data is encrypted in database

4. **Test Security Features**
   - Try SQL injection: `admin' OR '1'='1' --`
   - Try XSS: `<script>alert('XSS')</script>`
   - Verify both are prevented

---

## 📊 Monitoring

### View Container Stats

```bash
# Real-time stats
docker stats globex-secure-app

# Container resource usage
docker-compose top
```

### Check Application Health

```bash
# Health status
docker inspect --format='{{.State.Health.Status}}' globex-secure-app

# Health check logs
docker inspect --format='{{range .State.Health.Log}}{{.Output}}{{end}}' globex-secure-app
```

---

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs web

# Check if port is in use
sudo lsof -i :5000

# Remove and rebuild
docker-compose down
docker-compose up --build
```

### Database Issues

```bash
# Reset database
docker-compose down -v
docker-compose up -d

# Or manually delete volume
docker volume rm ca2_app-data
```

### Permission Issues

```bash
# Check file permissions
docker-compose exec web ls -la /app/data

# Fix permissions
docker-compose exec web chown -R appuser:appuser /app/data
```

### Cannot Connect to Application

```bash
# Check if container is running
docker-compose ps

# Check port mapping
docker port globex-secure-app

# Test from inside container
docker-compose exec web curl http://localhost:5000
```

---

## 🔄 Backup and Restore

### Backup

```bash
# Create backup directory
mkdir -p backups

# Backup database
docker cp globex-secure-app:/app/data/secure_app.db backups/secure_app_$(date +%Y%m%d_%H%M%S).db

# Backup logs
docker cp globex-secure-app:/app/logs/security.log backups/security_$(date +%Y%m%d_%H%M%S).log
```

### Restore

```bash
# Restore database
docker cp backups/secure_app_20251127_120000.db globex-secure-app:/app/data/secure_app.db

# Restart container
docker-compose restart
```

---

## 📝 Best Practices

1. **Always use environment variables for secrets**
2. **Never commit .env files to version control**
3. **Use named volumes for data persistence**
4. **Implement regular backups**
5. **Monitor container logs**
6. **Keep Docker images updated**
7. **Use multi-stage builds for smaller images**
8. **Run containers as non-root user**
9. **Implement health checks**
10. **Use Docker networks for isolation**

---

## 🚀 Deployment Platforms

### Deploy to Cloud

**AWS ECS:**
```bash
# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker tag globex-secure-app:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/globex-secure-app:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/globex-secure-app:latest
```

**Google Cloud Run:**
```bash
# Build and deploy
gcloud builds submit --tag gcr.io/PROJECT-ID/globex-secure-app
gcloud run deploy --image gcr.io/PROJECT-ID/globex-secure-app --platform managed
```

**Azure Container Instances:**
```bash
# Create container
az container create --resource-group myResourceGroup --name globex-secure-app --image globex-secure-app:latest --dns-name-label globex-app --ports 5000
```

---

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Docker Security Best Practices](https://docs.docker.com/engine/security/)
- [Flask Deployment Options](https://flask.palletsprojects.com/en/latest/deploying/)

---

**Last Updated:** November 2025  
**Version:** 1.0
