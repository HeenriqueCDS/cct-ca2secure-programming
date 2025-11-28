# Security Automation and Scripting Documentation
## CCT College Dublin - Secure Programming CA2 - Task 2

This document provides comprehensive documentation for the security automation scripts developed for the Globex secure web application.

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Python Vulnerability Scanner](#python-vulnerability-scanner)
3. [Bash Log Analyzer](#bash-log-analyzer)
4. [Deployment Automation](#deployment-automation)
5. [Usage Examples](#usage-examples)
6. [Output Examples](#output-examples)
7. [Integration Guide](#integration-guide)

---

## Overview

This project includes three automated security scripts:

1. **`vulnerability_scanner.py`** - Python script for automated vulnerability scanning
2. **`log_analyzer.sh`** - Bash script for log analysis and anomaly detection
3. **`start-docker.sh`** - Bash script for automated deployment in Docker

These scripts automate critical security tasks and provide comprehensive security monitoring for the web application.

---

## Python Vulnerability Scanner

### Purpose

The vulnerability scanner performs automated passive security checks on the web application without exploiting vulnerabilities. It identifies common security misconfigurations and weaknesses.

### Features

- ✅ **Security Headers Analysis** - Checks for missing or misconfigured security headers
- ✅ **SSL/TLS Configuration** - Validates HTTPS implementation and certificate details
- ✅ **Cookie Security** - Verifies secure cookie attributes (Secure, HttpOnly, SameSite)
- ✅ **Sensitive File Detection** - Scans for exposed sensitive files and directories
- ✅ **HTTP Methods Check** - Identifies dangerous HTTP methods
- ✅ **Endpoint Security** - Tests application endpoints for access control issues
- ✅ **JSON Report Generation** - Creates detailed JSON reports for further analysis

### Security Checks Performed

#### 1. Security Headers
Checks for the following headers:
- `Strict-Transport-Security` (HSTS) - HIGH severity
- `Content-Security-Policy` (CSP) - HIGH severity
- `X-Content-Type-Options` - MEDIUM severity
- `X-Frame-Options` - MEDIUM severity
- `X-XSS-Protection` - LOW severity
- `Referrer-Policy` - LOW severity
- `Permissions-Policy` - LOW severity

#### 2. Information Disclosure
Detects headers that expose server information:
- `Server`
- `X-Powered-By`
- `X-AspNet-Version`

#### 3. SSL/TLS Security
- Validates HTTPS usage
- Checks TLS protocol version
- Identifies weak TLS versions (TLS 1.0, 1.1)
- Verifies certificate validity

#### 4. Cookie Security
- Validates `Secure` flag on HTTPS sites
- Checks for `HttpOnly` flag
- Verifies `SameSite` attribute

#### 5. Sensitive Files
Scans for commonly exposed files:
- `/.git/HEAD` - HIGH severity
- `/.env` - HIGH severity
- `/config.php` - HIGH severity
- `/admin` - MEDIUM severity
- `/backup` - MEDIUM severity
- And more...

### Installation

```bash
# No additional dependencies required beyond requests library
pip install requests
```

### Usage

#### Basic Usage

```bash
# Scan a local application
./vulnerability_scanner.py http://localhost:5000

# Scan with verbose output
./vulnerability_scanner.py http://localhost:5000 --verbose

# Save report to specific file
./vulnerability_scanner.py http://localhost:5000 --output my_report.json
```

#### Command-Line Options

```
usage: vulnerability_scanner.py [-h] [-v] [-o OUTPUT] url

positional arguments:
  url                   Target URL to scan (e.g., http://localhost:5000)

optional arguments:
  -h, --help            show this help message and exit
  -v, --verbose         Enable verbose output
  -o OUTPUT, --output OUTPUT
                        Output file for JSON report
```

### Code Structure

```python
class VulnerabilityScanner:
    """Main scanner class"""
    
    def __init__(self, target_url, verbose=False)
        # Initialize scanner with target URL
    
    def check_security_headers(self) -> Dict
        # Check for missing security headers
    
    def check_ssl_tls(self) -> Dict
        # Validate SSL/TLS configuration
    
    def check_cookies(self) -> Dict
        # Verify cookie security attributes
    
    def check_common_files(self) -> Dict
        # Scan for sensitive files
    
    def check_http_methods(self) -> Dict
        # Check for dangerous HTTP methods
    
    def check_application_endpoints(self) -> Dict
        # Test application endpoints
    
    def run_full_scan(self) -> Dict
        # Execute all security checks
    
    def get_json_report(self) -> str
        # Generate JSON report
    
    def save_report(self, filename=None)
        # Save report to file
```

### Output Format

The scanner generates a JSON report with the following structure:

```json
{
  "target": "http://localhost:5000",
  "scan_time": "2025-11-27T12:00:00",
  "findings": [
    {
      "category": "Security Headers",
      "title": "Missing Strict-Transport-Security Header",
      "severity": "HIGH",
      "description": "HSTS - Forces HTTPS connections. This header is not present.",
      "recommendation": "Add the Strict-Transport-Security header to all HTTP responses."
    }
  ],
  "summary": {
    "HIGH": 2,
    "MEDIUM": 3,
    "LOW": 1,
    "INFO": 0
  }
}
```

### Security Considerations

⚠️ **IMPORTANT**: Only use this scanner on applications you have permission to test!

- The scanner performs passive checks only
- No exploitation attempts are made
- All requests are logged by the target application
- Use responsibly and ethically

---

## Bash Log Analyzer

### Purpose

The log analyzer script analyzes web server access logs to detect security anomalies, suspicious patterns, and potential attacks.

### Features

- ✅ **Failed Login Detection** - Identifies brute force attacks
- ✅ **Attack Pattern Recognition** - Detects SQL injection, XSS, path traversal, command injection
- ✅ **HTTP Status Analysis** - Analyzes response codes
- ✅ **IP Analysis** - Identifies high-volume and suspicious IPs
- ✅ **Sensitive Path Access** - Detects attempts to access restricted areas
- ✅ **Time-based Analysis** - Identifies unusual activity patterns
- ✅ **User Agent Analysis** - Detects bots and scanners
- ✅ **Risk Scoring** - Calculates overall risk level
- ✅ **Automated Reporting** - Generates detailed text reports

### Detection Capabilities

#### 1. Failed Login Attempts
- Counts failed login attempts per IP
- Identifies brute force attacks (configurable threshold)
- Default threshold: 3 failed attempts

#### 2. Attack Patterns

**Path Traversal:**
- `../` sequences
- URL-encoded variants (`%2e%2e`)
- Backslash variants

**SQL Injection:**
- `UNION SELECT` statements
- `OR` conditions
- `DROP TABLE` commands
- Comment sequences (`--`, `#`)
- `1=1` patterns

**Cross-Site Scripting (XSS):**
- `<script>` tags
- `javascript:` protocol
- Event handlers (`onerror=`, `onload=`)
- `<iframe>` tags
- `eval()` and `alert()` functions

**Command Injection:**
- Shell operators (`|`, `;`, `&`)
- Command execution (`$()`, backticks)
- Common commands (`wget`, `curl`, `bash`)

#### 3. HTTP Status Code Analysis
Tracks and reports:
- 200 (Success)
- 401 (Unauthorized)
- 403 (Forbidden)
- 404 (Not Found)
- 500 (Server Error)

#### 4. IP Analysis
- Top 10 most active IPs
- High-volume detection (>100 requests)
- Geographic patterns (if available)

#### 5. Sensitive Path Detection
Monitors access to:
- `/admin`
- `/config`
- `/backup`
- `/.env`
- `/passwd`
- `/phpmyadmin`
- And more...

#### 6. Time-based Analysis
- Requests by hour
- After-hours activity detection (00:00-06:00)
- Peak traffic identification

#### 7. User Agent Analysis
- Top user agents
- Bot/scanner detection
- Suspicious tool identification (Nikto, SQLMap, etc.)

#### 8. HTTP Method Analysis
- Method distribution
- Dangerous method detection (PUT, DELETE, TRACE, CONNECT)

#### 9. Response Size Analysis
- Largest responses
- Potential data exfiltration detection (>1MB responses)

### Installation

```bash
# No additional dependencies required (uses standard Unix tools)
# Make executable
chmod +x log_analyzer.sh
```

### Usage

#### Basic Usage

```bash
# Analyze log file with default threshold (3 failed attempts)
./log_analyzer.sh access.log

# Analyze with custom threshold (5 failed attempts)
./log_analyzer.sh access.log 5

# Analyze application logs
./log_analyzer.sh logs/app.log 3
```

#### Command-Line Options

```
Usage: ./log_analyzer.sh <logfile> [threshold]

Arguments:
  logfile    - Path to the log file to analyze
  threshold  - Failed login threshold (default: 3)
```

### Log Format

The script expects Apache/Nginx combined log format:

```
IP - - [timestamp] "METHOD /path HTTP/1.1" STATUS SIZE "REFERER" "USER-AGENT"
```

Example:
```
192.168.1.100 - - [01/Dec/2025:10:15:32 +0000] "POST /login HTTP/1.1" 401 567 "-" "Mozilla/5.0"
```

### Output Format

The script generates:

1. **Console Output** - Color-coded real-time analysis
2. **Text Report** - Detailed findings saved to `security_report_YYYYMMDD_HHMMSS.txt`

#### Console Output Colors

- 🔴 **Red** - Alerts (critical issues)
- 🟡 **Yellow** - Warnings (potential issues)
- 🟢 **Green** - Safe/No issues
- 🔵 **Blue** - Section headers
- 🔷 **Cyan** - Informational

### Risk Scoring

The script calculates a risk score based on findings:

```
Risk Score = (Alerts × 10) + (Warnings × 5)
```

**Risk Levels:**
- **HIGH** (>50): Immediate action required
- **MEDIUM** (21-50): Investigation recommended
- **LOW** (1-20): Monitor situation
- **MINIMAL** (0): No significant issues

### Report Structure

Generated reports include:

1. **Header** - Log file, timestamp, configuration
2. **Failed Login Analysis** - Brute force detection
3. **Suspicious Patterns** - Attack attempts
4. **Status Code Distribution** - Response analysis
5. **Top IPs** - Traffic sources
6. **Sensitive Path Access** - Unauthorized access attempts
7. **Time-based Analysis** - Activity patterns
8. **User Agent Analysis** - Bot detection
9. **Request Method Analysis** - HTTP methods
10. **Large Response Analysis** - Data exfiltration
11. **Summary** - Statistics and risk assessment
12. **Recommendations** - Action items

### Example Output

```
============================================================
SECURITY LOG ANALYSIS REPORT
============================================================
Log File: access.log
Analysis Time: Wed Nov 27 12:00:00 UTC 2025
Failed Login Threshold: 3
============================================================

[1. Failed Login Attempts Analysis]
------------------------------------------------------------
Failed login attempts by IP:
      5 192.168.1.100
      3 10.0.0.50

Potential Brute Force Attacks (>3 attempts):
  [ALERT] IP: 192.168.1.100 - 5 failed attempts

[2. Suspicious Request Patterns]
------------------------------------------------------------
Path Traversal Attempts:
None detected

SQL Injection Attempts:
10.0.0.75 - - [01/Dec/2025:10:18:01 +0000] "GET /search?q='; DROP TABLE users;-- HTTP/1.1" 400 234

...

============================================================
ANALYSIS COMPLETE
============================================================
Report saved to: security_report_20251127_120000.txt

Statistics:
  Total Requests:     18
  Alerts:             3
  Warnings:           2
  Risk Score:         40

⚠️  RISK LEVEL: MEDIUM - Investigation recommended
```

---

## Deployment Automation

### Purpose

The `start-docker.sh` script automates the deployment of the Globex secure web application in a Docker containerized environment.

### Features

- ✅ **Automated Docker Setup** - Checks and installs Docker if needed
- ✅ **Environment Configuration** - Generates secure keys automatically
- ✅ **Container Management** - Builds and starts containers
- ✅ **Health Checks** - Verifies application is running
- ✅ **Security Hardening** - Implements Docker security best practices
- ✅ **Logging** - Comprehensive deployment logging

### Usage

```bash
# Make executable
chmod +x start-docker.sh

# Run deployment
./start-docker.sh
```

### What It Does

1. **Pre-deployment Checks**
   - Verifies Docker installation
   - Checks Docker daemon status
   - Validates required files

2. **Environment Setup**
   - Generates `SECRET_KEY` if not set
   - Generates `ENCRYPTION_KEY` if not set
   - Creates `.env.docker` file

3. **Container Deployment**
   - Builds Docker image
   - Stops existing containers
   - Starts new container
   - Runs health checks

4. **Post-deployment**
   - Displays access URL
   - Shows container status
   - Provides troubleshooting info

For detailed deployment documentation, see [DOCKER_GUIDE.md](DOCKER_GUIDE.md).

---

## Usage Examples

### Complete Security Workflow

#### 1. Deploy Application

```bash
# Deploy the application
./start-docker.sh
```

#### 2. Run Vulnerability Scan

```bash
# Wait for application to start, then scan
./vulnerability_scanner.py http://localhost:5000 --verbose --output scan_results.json

# Review findings
cat scan_results.json | jq '.findings[] | select(.severity=="HIGH")'
```

#### 3. Generate Test Traffic

```bash
# Access the application to generate logs
curl http://localhost:5000
curl http://localhost:5000/login
curl http://localhost:5000/register
```

#### 4. Analyze Logs

```bash
# Copy logs from container
docker cp globex-secure-app:/app/logs/app.log ./logs/

# Analyze logs
./log_analyzer.sh logs/app.log 3

# Review report
cat security_report_*.txt
```

### Automated Security Testing

Create a script to run all security checks:

```bash
#!/bin/bash
# security_check.sh

echo "Starting security assessment..."

# 1. Run vulnerability scan
echo "[1/2] Running vulnerability scan..."
./vulnerability_scanner.py http://localhost:5000 -o vuln_scan.json

# 2. Analyze logs
echo "[2/2] Analyzing logs..."
docker cp globex-secure-app:/app/logs/app.log ./
./log_analyzer.sh app.log 3

echo "Security assessment complete!"
echo "Review: vuln_scan.json and security_report_*.txt"
```

### Continuous Monitoring

Set up cron jobs for automated monitoring:

```bash
# Edit crontab
crontab -e

# Add daily vulnerability scan at 2 AM
0 2 * * * /path/to/vulnerability_scanner.py http://localhost:5000 -o /var/log/vuln_scan_$(date +\%Y\%m\%d).json

# Add hourly log analysis
0 * * * * docker cp globex-secure-app:/app/logs/app.log /tmp/ && /path/to/log_analyzer.sh /tmp/app.log 5
```

---

## Output Examples

### Vulnerability Scanner Output

```
======================================================================
VULNERABILITY SCAN REPORT
======================================================================
Target: http://localhost:5000
Time: 2025-11-27 12:00:00
======================================================================

[*] Checking security headers...
    [+] X-Frame-Options: DENY
    [+] X-Content-Type-Options: nosniff
    [+] X-XSS-Protection: 1; mode=block
    [+] Content-Security-Policy: default-src 'self'; script-src 'self'...
  [HIGH] Missing Strict-Transport-Security Header

[*] Checking SSL/TLS configuration...
  [HIGH] Site Not Using HTTPS

[*] Checking cookie security...
    Cookie: session
        [+] Secure: True
        [+] HttpOnly: True

======================================================================
SCAN SUMMARY
======================================================================
Total Findings: 2
  - HIGH:   2
  - MEDIUM: 0
  - LOW:    0
  - INFO:   0

⚠️  RISK LEVEL: HIGH - Immediate action required!
======================================================================

Report saved to: vulnerability_scan_20251127_120000.json
```

### Log Analyzer Output

```
============================================================
SECURITY LOG ANALYSIS REPORT
============================================================
Log File: access.log
Analysis Time: Wed Nov 27 12:00:00 UTC 2025
Failed Login Threshold: 3
============================================================

[1. Failed Login Attempts Analysis]
------------------------------------------------------------
Failed login attempts by IP:
      5 192.168.1.100

Potential Brute Force Attacks (>3 attempts):
  [ALERT] IP: 192.168.1.100 - 5 failed attempts

[2. Suspicious Request Patterns]
------------------------------------------------------------
SQL Injection Attempts:
10.0.0.75 - - [01/Dec/2025:10:18:01 +0000] "GET /search?q='; DROP TABLE users;-- HTTP/1.1" 400 234

============================================================
ANALYSIS COMPLETE
============================================================

Statistics:
  Total Requests:     18
  Alerts:             2
  Warnings:           1
  Risk Score:         25

⚠️  RISK LEVEL: MEDIUM - Investigation recommended
============================================================
```

---

## Integration Guide

### CI/CD Integration

#### GitHub Actions Example

```yaml
name: Security Scan

on:
  push:
    branches: [ main ]
  schedule:
    - cron: '0 2 * * *'  # Daily at 2 AM

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Start Application
        run: ./start-docker.sh
      
      - name: Run Vulnerability Scan
        run: |
          ./vulnerability_scanner.py http://localhost:5000 -o scan.json
          
      - name: Check Results
        run: |
          HIGH=$(cat scan.json | jq '.summary.HIGH')
          if [ "$HIGH" -gt 0 ]; then
            echo "High severity issues found!"
            exit 1
          fi
      
      - name: Upload Results
        uses: actions/upload-artifact@v2
        with:
          name: security-scan
          path: scan.json
```

### Monitoring Integration

#### Prometheus Metrics

Export metrics from scan results:

```python
# metrics_exporter.py
import json
from prometheus_client import Gauge, CollectorRegistry, write_to_textfile

registry = CollectorRegistry()
vuln_gauge = Gauge('vulnerabilities_by_severity', 'Vulnerabilities by severity',
                   ['severity'], registry=registry)

with open('scan.json') as f:
    results = json.load(f)
    for severity, count in results['summary'].items():
        vuln_gauge.labels(severity=severity).set(count)

write_to_textfile('metrics.prom', registry)
```

### Alerting Integration

#### Slack Notifications

```bash
#!/bin/bash
# Send alerts to Slack

WEBHOOK_URL="your-slack-webhook-url"

./vulnerability_scanner.py http://localhost:5000 -o scan.json

HIGH=$(cat scan.json | jq '.summary.HIGH')

if [ "$HIGH" -gt 0 ]; then
    curl -X POST -H 'Content-type: application/json' \
        --data "{\"text\":\"⚠️ Security Alert: $HIGH high severity vulnerabilities found!\"}" \
        $WEBHOOK_URL
fi
```

---

## Best Practices

### Vulnerability Scanning

1. **Regular Scans** - Run daily or after each deployment
2. **Baseline Comparison** - Track changes over time
3. **Prioritize Fixes** - Address HIGH severity issues first
4. **Document Exceptions** - Record accepted risks
5. **Verify Fixes** - Re-scan after remediation

### Log Analysis

1. **Real-time Monitoring** - Analyze logs frequently
2. **Retention Policy** - Keep logs for compliance requirements
3. **Correlation** - Cross-reference with other security tools
4. **Incident Response** - Act on alerts promptly
5. **Trend Analysis** - Identify patterns over time

### Deployment Automation

1. **Version Control** - Track deployment scripts in Git
2. **Environment Separation** - Use different configs for dev/prod
3. **Rollback Plan** - Have a recovery strategy
4. **Health Checks** - Always verify deployment success
5. **Security Hardening** - Follow Docker security best practices

---

## Troubleshooting

### Vulnerability Scanner Issues

**Issue:** `Connection refused`
```bash
# Solution: Ensure application is running
docker ps
curl http://localhost:5000
```

**Issue:** `SSL certificate verify failed`
```bash
# Solution: For self-signed certs, modify scanner to disable verification (dev only)
# Or install proper SSL certificate
```

### Log Analyzer Issues

**Issue:** `Log file not found`
```bash
# Solution: Check log file path
ls -la logs/
docker logs globex-secure-app
```

**Issue:** `Permission denied`
```bash
# Solution: Make script executable
chmod +x log_analyzer.sh
```

### Deployment Issues

**Issue:** `Docker not found`
```bash
# Solution: Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

**Issue:** `Port already in use`
```bash
# Solution: Stop conflicting service or change port
docker ps
docker stop <container-id>
```

---

## Security Considerations

### Scanner Security

- ⚠️ Only scan applications you own or have permission to test
- 🔒 Protect scan results (may contain sensitive information)
- 📝 Log all scanning activities
- 🚫 Never use in production without approval

### Log Security

- 🔒 Protect log files (contain sensitive data)
- 🗑️ Implement log rotation and retention
- 🔐 Encrypt logs at rest
- 📊 Sanitize logs before sharing

### Deployment Security

- 🔑 Never commit secrets to version control
- 🔒 Use environment variables for sensitive data
- 🛡️ Run containers as non-root user
- 📦 Keep base images updated

---

## Conclusion

These automation scripts provide comprehensive security monitoring and deployment capabilities for the Globex secure web application. Regular use of these tools helps maintain a strong security posture and quickly identify potential issues.

For questions or issues, refer to the main [README.md](README.md) or [SECURITY_DOCUMENTATION.md](SECURITY_DOCUMENTATION.md).

---

**Author:** CCT College Dublin - Secure Programming CA2  
**Date:** November 2025  
**Version:** 1.0.0
