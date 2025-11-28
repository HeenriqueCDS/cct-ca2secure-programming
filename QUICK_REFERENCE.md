# Quick Reference Guide - Security Automation Scripts
## CCT College Dublin - Secure Programming CA2

---

## 🚀 Quick Start Commands

### Deploy Application
```bash
./start-docker.sh
```

### Run Vulnerability Scan
```bash
./vulnerability_scanner.py http://localhost:5000 --verbose --output scan.json
```

### Analyze Logs
```bash
./log_analyzer.sh sample_access.log 3
```

---

## 📁 File Structure

```
CA2/
├── vulnerability_scanner.py      # Python vulnerability scanner
├── log_analyzer.sh              # Bash log analyzer
├── start-docker.sh              # Docker deployment script
├── sample_access.log            # Sample log file for testing
├── AUTOMATION_DOCUMENTATION.md  # Comprehensive documentation
├── TASK2_SUMMARY.md            # Task completion summary
└── QUICK_REFERENCE.md          # This file
```

---

## 🔧 Script Usage

### Vulnerability Scanner

**Basic:**
```bash
./vulnerability_scanner.py http://localhost:5000
```

**Verbose with output:**
```bash
./vulnerability_scanner.py http://localhost:5000 -v -o report.json
```

**Help:**
```bash
./vulnerability_scanner.py --help
```

### Log Analyzer

**Basic (threshold=3):**
```bash
./log_analyzer.sh access.log
```

**Custom threshold:**
```bash
./log_analyzer.sh access.log 5
```

**Analyze Docker logs:**
```bash
docker cp globex-secure-app:/app/logs/app.log ./
./log_analyzer.sh app.log 3
```

### Deployment Script

**Deploy:**
```bash
./start-docker.sh
```

**Check status:**
```bash
docker ps
docker logs globex-secure-app
```

**Stop:**
```bash
docker-compose down
```

---

## 📊 Output Files

| Script | Output File | Format |
|--------|-------------|--------|
| Vulnerability Scanner | `vulnerability_scan_YYYYMMDD_HHMMSS.json` | JSON |
| Log Analyzer | `security_report_YYYYMMDD_HHMMSS.txt` | Text |
| Deployment | Console output + Docker logs | Text |

---

## 🎯 Common Tasks

### Complete Security Assessment
```bash
# 1. Deploy
./start-docker.sh

# 2. Scan
./vulnerability_scanner.py http://localhost:5000 -v -o scan.json

# 3. Generate traffic (optional)
curl http://localhost:5000
curl http://localhost:5000/login
curl http://localhost:5000/register

# 4. Analyze logs
docker cp globex-secure-app:/app/logs/app.log ./
./log_analyzer.sh app.log 3
```

### Test with Sample Data
```bash
# Test log analyzer with sample data
./log_analyzer.sh sample_access.log 3

# View report
cat security_report_*.txt
```

### View Scan Results
```bash
# Pretty print JSON
cat vulnerability_scan_*.json | python3 -m json.tool

# Filter high severity
cat vulnerability_scan_*.json | jq '.findings[] | select(.severity=="HIGH")'
```

---

## 🔍 What Each Script Checks

### Vulnerability Scanner
- ✅ Security headers (7 headers)
- ✅ SSL/TLS configuration
- ✅ Cookie security
- ✅ Sensitive files (13 paths)
- ✅ HTTP methods
- ✅ Endpoint security

### Log Analyzer
- ✅ Failed login attempts
- ✅ Brute force attacks
- ✅ SQL injection
- ✅ XSS attacks
- ✅ Path traversal
- ✅ Command injection
- ✅ Sensitive path access
- ✅ Suspicious user agents
- ✅ Dangerous HTTP methods
- ✅ Large responses

---

## 📈 Risk Levels

### Vulnerability Scanner
- **HIGH** (>0): Immediate action required
- **MEDIUM** (>0): Action recommended
- **LOW** (>0): Minor improvements
- **MINIMAL** (0): No issues

### Log Analyzer
- **HIGH** (>50): Immediate action required
- **MEDIUM** (21-50): Investigation recommended
- **LOW** (1-20): Monitor situation
- **MINIMAL** (0): No issues

---

## 🐛 Troubleshooting

### Script not executable
```bash
chmod +x vulnerability_scanner.py log_analyzer.sh start-docker.sh
```

### Python dependencies missing
```bash
pip install requests
```

### Docker not running
```bash
sudo systemctl start docker
```

### Port 5000 in use
```bash
# Find process
lsof -i :5000

# Or change port in docker-compose.yml
```

---

## 📚 Documentation

- **Comprehensive Guide:** `AUTOMATION_DOCUMENTATION.md`
- **Task Summary:** `TASK2_SUMMARY.md`
- **Main README:** `README.md`
- **Docker Guide:** `DOCKER_GUIDE.md`
- **Security Docs:** `SECURITY_DOCUMENTATION.md`

---

## 💡 Tips

1. **Always test with sample data first**
   ```bash
   ./log_analyzer.sh sample_access.log 3
   ```

2. **Use verbose mode for debugging**
   ```bash
   ./vulnerability_scanner.py http://localhost:5000 -v
   ```

3. **Save reports with meaningful names**
   ```bash
   ./vulnerability_scanner.py http://localhost:5000 -o prod_scan_$(date +%Y%m%d).json
   ```

4. **Check Docker logs for issues**
   ```bash
   docker logs globex-secure-app --tail 50
   ```

5. **Regular scans recommended**
   - Daily: Log analysis
   - Weekly: Vulnerability scans
   - After changes: Full security assessment

---

**Quick Help:**
- Vulnerability Scanner: `./vulnerability_scanner.py --help`
- Log Analyzer: `./log_analyzer.sh` (shows usage)
- Deployment: See `DOCKER_GUIDE.md`
