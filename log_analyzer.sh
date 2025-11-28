#!/bin/bash
################################################################################
# Globex Security Log Analyzer
# Analyzes web server logs for security anomalies and suspicious patterns
#
# Author: CCT College Dublin - Secure Programming CA2
# Date: November 2025
#
# Usage: ./log_analyzer.sh <logfile> [threshold]
################################################################################

# Colors for output
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
LOG_FILE="${1:-access.log}"
FAILED_LOGIN_THRESHOLD="${2:-3}"
REPORT_FILE="security_report_$(date +%Y%m%d_%H%M%S).txt"
TEMP_DIR="/tmp/log_analyzer_$$"

# Create temporary directory
mkdir -p "$TEMP_DIR"

# Cleanup function
cleanup() {
    rm -rf "$TEMP_DIR"
}

# Set trap to cleanup on exit
trap cleanup EXIT

# Function to print banner
print_banner() {
    echo "============================================================"
    echo "$1"
    echo "============================================================"
}

# Function to print section header
print_section() {
    echo ""
    echo -e "${BLUE}[$1]${NC}"
    echo "------------------------------------------------------------"
}

# Check if log file exists
if [ ! -f "$LOG_FILE" ]; then
    echo -e "${RED}Error: Log file '$LOG_FILE' not found!${NC}"
    echo "Usage: $0 <logfile> [threshold]"
    exit 1
fi

# Check if log file is readable
if [ ! -r "$LOG_FILE" ]; then
    echo -e "${RED}Error: Cannot read log file '$LOG_FILE'${NC}"
    exit 1
fi

# Start analysis
print_banner "SECURITY LOG ANALYSIS REPORT"
echo "Log File: $LOG_FILE"
echo "Analysis Time: $(date)"
echo "Failed Login Threshold: $FAILED_LOGIN_THRESHOLD"
echo "============================================================"

# Start report file
{
    echo "SECURITY LOG ANALYSIS REPORT"
    echo "Log File: $LOG_FILE"
    echo "Analysis Time: $(date)"
    echo "Failed Login Threshold: $FAILED_LOGIN_THRESHOLD"
    echo "============================================================"
    echo ""
} > "$REPORT_FILE"

# -----------------------------------------------------------------------------
# 1. Failed Login Attempts Analysis
# -----------------------------------------------------------------------------
print_section "1. Failed Login Attempts Analysis"

# Extract failed login attempts (401 responses to /login)
failed_logins=$(grep "POST /login" "$LOG_FILE" 2>/dev/null | grep " 401 " | awk '{print $1}' | sort | uniq -c | sort -rn)

if [ -n "$failed_logins" ]; then
    echo "Failed login attempts by IP:"
    echo "$failed_logins"
    echo ""
    
    # Check for brute force attempts (exceeding threshold)
    echo -e "${RED}Potential Brute Force Attacks (>${FAILED_LOGIN_THRESHOLD} attempts):${NC}"
    brute_force_found=0
    
    echo "$failed_logins" | while read count ip; do
        if [ "$count" -gt "$FAILED_LOGIN_THRESHOLD" ]; then
            echo -e "  ${RED}[ALERT]${NC} IP: $ip - $count failed attempts"
            echo "[ALERT] Brute Force Attack - IP: $ip - $count failed attempts" >> "$REPORT_FILE"
            brute_force_found=1
        fi
    done
    
    if [ $brute_force_found -eq 0 ]; then
        echo -e "  ${GREEN}None detected${NC}"
    fi
else
    echo -e "${GREEN}No failed login attempts found${NC}"
fi

echo ""
{
    echo "=== Failed Login Attempts ==="
    echo "$failed_logins"
    echo ""
} >> "$REPORT_FILE"

# -----------------------------------------------------------------------------
# 2. Suspicious Request Patterns
# -----------------------------------------------------------------------------
print_section "2. Suspicious Request Patterns"

# Path traversal attempts
echo -e "${YELLOW}Path Traversal Attempts:${NC}"
path_traversal=$(grep -E "\.\.[\/]|%2e%2e|%252e|\.\.\\|%5c" "$LOG_FILE" 2>/dev/null)
if [ -n "$path_traversal" ]; then
    echo -e "${RED}$path_traversal${NC}"
    echo ""
    echo "=== [ALERT] Path Traversal Detected ===" >> "$REPORT_FILE"
    echo "$path_traversal" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# SQL Injection attempts
echo -e "${YELLOW}SQL Injection Attempts:${NC}"
sql_injection=$(grep -iE "union.*select|'.*or.*'|drop.*table|insert.*into|;.*--|\bor\b.*=|1=1|admin'--" "$LOG_FILE" 2>/dev/null)
if [ -n "$sql_injection" ]; then
    echo -e "${RED}$sql_injection${NC}"
    echo ""
    echo "=== [ALERT] SQL Injection Detected ===" >> "$REPORT_FILE"
    echo "$sql_injection" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# XSS attempts
echo -e "${YELLOW}XSS Attempts:${NC}"
xss_attempts=$(grep -iE "<script|javascript:|onerror=|onload=|<iframe|eval\(|alert\(" "$LOG_FILE" 2>/dev/null)
if [ -n "$xss_attempts" ]; then
    echo -e "${RED}$xss_attempts${NC}"
    echo ""
    echo "=== [ALERT] XSS Detected ===" >> "$REPORT_FILE"
    echo "$xss_attempts" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# Command Injection attempts
echo -e "${YELLOW}Command Injection Attempts:${NC}"
cmd_injection=$(grep -iE "\||;|&|\`|\$\(|%0a|%0d|wget|curl|bash|sh|cmd|powershell" "$LOG_FILE" 2>/dev/null | grep -v "curl" | head -20)
if [ -n "$cmd_injection" ]; then
    echo -e "${RED}$cmd_injection${NC}"
    echo ""
    echo "=== [ALERT] Command Injection Detected ===" >> "$REPORT_FILE"
    echo "$cmd_injection" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# -----------------------------------------------------------------------------
# 3. HTTP Status Code Analysis
# -----------------------------------------------------------------------------
print_section "3. HTTP Status Code Distribution"

echo "Status code distribution:"
status_codes=$(awk '{print $9}' "$LOG_FILE" 2>/dev/null | sort | uniq -c | sort -rn)
echo "$status_codes"
echo ""

# Count specific error codes
count_401=$(grep -c " 401 " "$LOG_FILE" 2>/dev/null || echo 0)
count_403=$(grep -c " 403 " "$LOG_FILE" 2>/dev/null || echo 0)
count_404=$(grep -c " 404 " "$LOG_FILE" 2>/dev/null || echo 0)
count_500=$(grep -c " 500 " "$LOG_FILE" 2>/dev/null || echo 0)
count_200=$(grep -c " 200 " "$LOG_FILE" 2>/dev/null || echo 0)

echo "Error Summary:"
echo "  200 Success:        $count_200"
echo "  401 Unauthorized:   $count_401"
echo "  403 Forbidden:      $count_403"
echo "  404 Not Found:      $count_404"
echo "  500 Server Error:   $count_500"
echo ""

{
    echo "=== HTTP Status Codes ==="
    echo "$status_codes"
    echo ""
    echo "Error Summary:"
    echo "  200 Success:        $count_200"
    echo "  401 Unauthorized:   $count_401"
    echo "  403 Forbidden:      $count_403"
    echo "  404 Not Found:      $count_404"
    echo "  500 Server Error:   $count_500"
    echo ""
} >> "$REPORT_FILE"

# -----------------------------------------------------------------------------
# 4. Top IP Addresses
# -----------------------------------------------------------------------------
print_section "4. Top 10 IP Addresses by Request Count"

top_ips=$(awk '{print $1}' "$LOG_FILE" 2>/dev/null | sort | uniq -c | sort -rn | head -10)
echo "$top_ips"
echo ""

# Check for suspicious high-volume IPs
echo -e "${YELLOW}High-Volume IPs (>100 requests):${NC}"
high_volume_found=0
echo "$top_ips" | while read count ip; do
    if [ "$count" -gt 100 ]; then
        echo -e "  ${YELLOW}[WARNING]${NC} IP: $ip - $count requests"
        echo "[WARNING] High Volume - IP: $ip - $count requests" >> "$REPORT_FILE"
        high_volume_found=1
    fi
done

if [ $high_volume_found -eq 0 ]; then
    echo -e "  ${GREEN}None detected${NC}"
fi
echo ""

{
    echo "=== Top 10 IP Addresses ==="
    echo "$top_ips"
    echo ""
} >> "$REPORT_FILE"

# -----------------------------------------------------------------------------
# 5. Attempted Access to Sensitive Paths
# -----------------------------------------------------------------------------
print_section "5. Attempted Access to Sensitive Paths"

sensitive_access=$(grep -E "/admin|/config|/backup|/wp-admin|\.env|passwd|shadow|/api/admin|/phpmyadmin|/database" "$LOG_FILE" 2>/dev/null)
if [ -n "$sensitive_access" ]; then
    echo -e "${RED}Sensitive path access attempts:${NC}"
    echo "$sensitive_access"
    echo ""
    echo "=== [ALERT] Sensitive Path Access ===" >> "$REPORT_FILE"
    echo "$sensitive_access" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# -----------------------------------------------------------------------------
# 6. Time-based Analysis
# -----------------------------------------------------------------------------
print_section "6. Time-based Analysis"

echo "Requests by hour:"
awk '{print $4}' "$LOG_FILE" 2>/dev/null | cut -d: -f2 | sort | uniq -c | sort -rn | head -10
echo ""

# Detect unusual activity patterns (requests outside business hours)
echo -e "${YELLOW}Activity outside business hours (00:00-06:00):${NC}"
after_hours=$(awk '{print $4}' "$LOG_FILE" 2>/dev/null | grep -E ":0[0-5]:" | wc -l)
if [ "$after_hours" -gt 0 ]; then
    echo -e "  ${YELLOW}[INFO]${NC} $after_hours requests detected outside business hours"
else
    echo -e "  ${GREEN}None detected${NC}"
fi
echo ""

# -----------------------------------------------------------------------------
# 7. User Agent Analysis
# -----------------------------------------------------------------------------
print_section "7. User Agent Analysis"

echo "Top 5 User Agents:"
awk -F'"' '{print $6}' "$LOG_FILE" 2>/dev/null | sort | uniq -c | sort -rn | head -5
echo ""

# Check for suspicious/bot user agents
echo -e "${YELLOW}Suspicious User Agents:${NC}"
suspicious_ua=$(grep -iE "bot|crawler|scanner|nikto|nmap|sqlmap|havij|acunetix" "$LOG_FILE" 2>/dev/null)
if [ -n "$suspicious_ua" ]; then
    echo -e "${RED}Potential scanning/bot activity detected:${NC}"
    echo "$suspicious_ua" | head -10
    echo ""
    echo "=== [ALERT] Suspicious User Agents ===" >> "$REPORT_FILE"
    echo "$suspicious_ua" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# -----------------------------------------------------------------------------
# 8. Geographic Analysis (if IP data available)
# -----------------------------------------------------------------------------
print_section "8. Request Method Analysis"

echo "Request methods distribution:"
awk '{print $6}' "$LOG_FILE" 2>/dev/null | tr -d '"' | sort | uniq -c | sort -rn
echo ""

# Check for dangerous methods
dangerous_methods=$(grep -E "PUT|DELETE|TRACE|CONNECT" "$LOG_FILE" 2>/dev/null)
if [ -n "$dangerous_methods" ]; then
    echo -e "${RED}[ALERT] Dangerous HTTP methods detected:${NC}"
    echo "$dangerous_methods"
    echo ""
    echo "=== [ALERT] Dangerous HTTP Methods ===" >> "$REPORT_FILE"
    echo "$dangerous_methods" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
else
    echo -e "${GREEN}No dangerous methods detected${NC}"
fi
echo ""

# -----------------------------------------------------------------------------
# 9. Large Response Analysis
# -----------------------------------------------------------------------------
print_section "9. Large Response Analysis"

echo "Top 10 largest responses:"
awk '{print $10, $7}' "$LOG_FILE" 2>/dev/null | sort -rn | head -10
echo ""

# Check for potential data exfiltration
large_responses=$(awk '$10 > 1000000 {print $0}' "$LOG_FILE" 2>/dev/null)
if [ -n "$large_responses" ]; then
    echo -e "${YELLOW}[WARNING] Large responses (>1MB) detected:${NC}"
    echo "$large_responses"
    echo ""
    echo "=== [WARNING] Large Responses ===" >> "$REPORT_FILE"
    echo "$large_responses" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
else
    echo -e "${GREEN}No unusually large responses${NC}"
fi
echo ""

# -----------------------------------------------------------------------------
# Summary and Risk Assessment
# -----------------------------------------------------------------------------
print_banner "ANALYSIS COMPLETE"

# Calculate risk score
risk_score=0

# Count alerts
alert_count=$(grep -c "\[ALERT\]" "$REPORT_FILE" 2>/dev/null || echo 0)
warning_count=$(grep -c "\[WARNING\]" "$REPORT_FILE" 2>/dev/null || echo 0)

risk_score=$((alert_count * 10 + warning_count * 5))

echo "Report saved to: $REPORT_FILE"
echo ""
echo "Statistics:"
echo "  Total Requests:     $(wc -l < "$LOG_FILE")"
echo "  Alerts:             $alert_count"
echo "  Warnings:           $warning_count"
echo "  Risk Score:         $risk_score"
echo ""

# Risk assessment
if [ $risk_score -gt 50 ]; then
    echo -e "${RED}⚠️  RISK LEVEL: HIGH - Immediate action required!${NC}"
elif [ $risk_score -gt 20 ]; then
    echo -e "${YELLOW}⚠️  RISK LEVEL: MEDIUM - Investigation recommended${NC}"
elif [ $risk_score -gt 0 ]; then
    echo -e "${CYAN}ℹ️  RISK LEVEL: LOW - Monitor situation${NC}"
else
    echo -e "${GREEN}✓  RISK LEVEL: MINIMAL - No significant issues found${NC}"
fi

echo ""
echo "============================================================"

# Generate summary for report file
{
    echo ""
    echo "============================================================"
    echo "SUMMARY"
    echo "============================================================"
    echo "Total requests analyzed: $(wc -l < "$LOG_FILE")"
    echo "Alerts: $alert_count"
    echo "Warnings: $warning_count"
    echo "Risk Score: $risk_score"
    echo ""
    echo "Status Code Summary:"
    echo "  200 Success:        $count_200"
    echo "  401 Unauthorized:   $count_401"
    echo "  403 Forbidden:      $count_403"
    echo "  404 Not Found:      $count_404"
    echo "  500 Server Error:   $count_500"
    echo ""
    echo "Analysis completed at: $(date)"
    echo "============================================================"
} >> "$REPORT_FILE"

# Recommendations
{
    echo ""
    echo "RECOMMENDATIONS"
    echo "============================================================"
    
    if [ $alert_count -gt 0 ]; then
        echo "1. Review all ALERT items immediately"
        echo "2. Block suspicious IP addresses"
        echo "3. Investigate potential security breaches"
        echo "4. Update security rules and firewall configurations"
    fi
    
    if [ $warning_count -gt 0 ]; then
        echo "5. Monitor WARNING items closely"
        echo "6. Consider implementing rate limiting"
        echo "7. Review access control policies"
    fi
    
    echo "8. Regular log analysis recommended (daily/weekly)"
    echo "9. Implement automated alerting for critical events"
    echo "10. Keep security patches up to date"
    echo ""
} >> "$REPORT_FILE"

echo ""
echo "For detailed findings, review: $REPORT_FILE"
echo ""

exit 0
