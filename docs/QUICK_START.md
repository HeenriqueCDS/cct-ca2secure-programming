# Quick Start Guide
## Globex Secure Application

---

## 🚀 Fastest Way to Run (Docker)

```bash
# One command to rule them all
./start-docker.sh
```

Then open: **http://localhost:5000**

---

## 📝 What You Get

✅ Secure web application with authentication  
✅ Password hashing (PBKDF2-SHA256)  
✅ SQL injection prevention  
✅ XSS protection  
✅ CSRF protection  
✅ Data encryption at rest  
✅ Security headers  
✅ Account lockout  

---

## 🎯 Quick Test

### 1. Register an Account
- Go to http://localhost:5000/register
- Username: `testuser` (3-20 chars, start with letter)
- Email: `test@example.com`
- Password: `SecureP@ssw0rd123` (12+ chars, mixed case, numbers, special chars)

### 2. Login
- Go to http://localhost:5000/login
- Use your credentials

### 3. Add Encrypted Data
- Click "Add Data"
- Data Type: `Credit Card`
- Data Value: `4111-1111-1111-1111`
- Click "Store Securely"

### 4. View Dashboard
- See your encrypted data
- Check account info
- View security status

---

## 🧪 Security Tests

### Test SQL Injection Prevention
```
Username: admin' OR '1'='1' --
Password: anything
Result: ✅ Login fails (input treated as literal string)
```

### Test XSS Prevention
```
Username: <script>alert('XSS')</script>
Result: ✅ Rendered as escaped HTML
```

### Test Account Lockout
```
Try 5 failed login attempts
Result: ✅ Account locked for 5 minutes
```

---

## 🐳 Docker Commands

```bash
# View logs
docker-compose logs -f

# Stop application
docker-compose down

# Restart application
docker-compose restart

# View running containers
docker-compose ps

# Access container shell
docker-compose exec web bash

# View security log
docker-compose exec web cat /app/logs/security.log
```

---

## 🔧 Manual Run (Without Docker)

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate keys and create .env
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" > .env
python3 -c "from cryptography.fernet import Fernet; print('ENCRYPTION_KEY=' + Fernet.generate_key().decode())" >> .env

# 4. Run application
python3 app.py
```

---

## 📚 Documentation

- **README.md** - Full documentation
- **SECURITY_DOCUMENTATION.md** - Security details
- **DOCKER_GUIDE.md** - Docker deployment
- **PROJECT_SUMMARY.md** - Project overview

---

## 🆘 Troubleshooting

### Port 5000 already in use?
```bash
# Find process using port 5000
sudo lsof -i :5000

# Kill the process
kill -9 <PID>
```

### Docker build fails?
```bash
# Clean up and rebuild
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

### Can't access application?
```bash
# Check if container is running
docker-compose ps

# Check logs for errors
docker-compose logs
```

---

## ✅ Verification Checklist

- [ ] Application accessible at http://localhost:5000
- [ ] Can register new user
- [ ] Can login with credentials
- [ ] Can add encrypted data
- [ ] Dashboard displays correctly
- [ ] Logout works
- [ ] SQL injection blocked
- [ ] XSS attacks prevented
- [ ] Account lockout works after 5 failed attempts

---

## 🎓 For Assessment

**Key Files to Review:**
1. `app.py` - Main application with security features
2. `SECURITY_DOCUMENTATION.md` - Comprehensive security guide
3. `templates/` - HTML templates with XSS protection
4. `Dockerfile` & `docker-compose.yml` - Containerization

**Security Features Demonstrated:**
- ✅ Secure authentication (PBKDF2-SHA256)
- ✅ Session management (secure cookies)
- ✅ SQL injection prevention (ORM)
- ✅ XSS prevention (auto-escaping)
- ✅ CSRF protection (tokens)
- ✅ Input validation (server-side)
- ✅ Data encryption (Fernet)
- ✅ Security headers (comprehensive)
- ✅ Account lockout (brute force protection)
- ✅ Security logging (monitoring)

---

**Need Help?** Check the full documentation in README.md or DOCKER_GUIDE.md
