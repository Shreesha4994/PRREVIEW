# 🔗 GitHub Integration Guide

Complete guide for integrating PR Security Reviewer with GitHub.

---

## 🚀 Quick Setup (5 Minutes)

### Step 1: Add GitHub Actions Workflow

The workflow file is already created at `.github/workflows/security-scan.yml`

### Step 2: Configure GitHub Secrets

1. Go to your GitHub repository
2. Navigate to **Settings → Secrets and variables → Actions**
3. Click **New repository secret**
4. Add these secrets:

| Secret Name | Value | Required |
|-------------|-------|----------|
| `PR_REVIEWER_URL` | Your API URL (e.g., `http://your-server:8000`) | Yes |
| `PR_REVIEWER_API_KEY` | Your API key from `.env` | Yes |

### Step 3: Test the Integration

1. Create a test branch:
   ```bash
   git checkout -b test-security-scan
   ```

2. Add a file with a vulnerability:
   ```bash
   cat > test_vuln.py << 'EOF'
   # Test file with vulnerability
   password = "hardcoded123"
   user_input = input()
   query = f"SELECT * FROM users WHERE id={user_input}"
   EOF
   ```

3. Commit and push:
   ```bash
   git add test_vuln.py
   git commit -m "Test: Add vulnerable code"
   git push origin test-security-scan
   ```

4. Create a Pull Request and watch the action run! 🎉

---

## 📋 What the GitHub Action Does

When you create or update a PR, the action automatically:

1. ✅ **Detects changed files** (Python, JavaScript, Java)
2. 🔍 **Scans each file** for security vulnerabilities
3. 📊 **Posts results** as PR comment
4. ❌ **Blocks merge** if critical vulnerabilities found
5. 📁 **Uploads results** as artifacts

---

## 🎨 Example PR Comment

When vulnerabilities are found, you'll see:

```markdown
## 🔒 PR Security Review Results

⚠️ **Found 2 security vulnerability(ies)**

Scanned 3 file(s).

### 📋 Details:

#### 📄 `auth.py`

🔴 **hardcoded_credentials** (Line 5)
- **Severity:** CRITICAL
- **Description:** Hardcoded password detected
- **CWE ID:** CWE-798
- **Fix:** Store credentials in environment variables

🔴 **sql_injection** (Line 8)
- **Severity:** CRITICAL
- **Description:** SQL query uses string concatenation
- **CWE ID:** CWE-89
- **Fix:** Use parameterized queries

---

💡 **Recommendation:** Please review and fix these vulnerabilities before merging.

*Powered by PR Security Reviewer*
```

---

## ⚙️ Configuration Options

### Customize Scan Behavior

Edit `.github/workflows/security-scan.yml`:

**1. Change file types to scan:**
```yaml
files: |
  **/*.py      # Python
  **/*.js      # JavaScript
  **/*.java    # Java
  **/*.go      # Add Go
  **/*.rb      # Add Ruby
```

**2. Change when scans run:**
```yaml
on:
  pull_request:
    types: [opened, synchronize]  # Only on open/update
  # Remove 'push' if you don't want scans on direct commits
```

**3. Make scans non-blocking:**
```yaml
- name: Set status check
  if: always()
  run: |
    # Comment out the 'exit 1' to make it non-blocking
    echo "⚠️ Found vulnerabilities but allowing merge"
```

---

## 🔧 Advanced: Webhook Integration

For real-time PR comments without GitHub Actions, add webhook support:

### Step 1: Add Webhook Endpoint

Add this to `main_production.py`:

```python
from fastapi import Request, HTTPException
import hmac
import hashlib

@app.post("/github/webhook", tags=["GitHub"])
async def github_webhook(request: Request):
    """Handle GitHub webhook events."""
    # Verify webhook signature
    signature = request.headers.get("X-Hub-Signature-256")
    if not signature:
        raise HTTPException(400, "Missing signature")
    
    # Get payload
    payload = await request.body()
    
    # Verify signature (use your webhook secret)
    secret = os.environ.get("GITHUB_WEBHOOK_SECRET", "").encode()
    expected = "sha256=" + hmac.new(secret, payload, hashlib.sha256).hexdigest()
    
    if not hmac.compare_digest(signature, expected):
        raise HTTPException(401, "Invalid signature")
    
    # Process webhook
    data = await request.json()
    
    if data.get("action") in ["opened", "synchronize"]:
        # Handle PR event
        pr_number = data["pull_request"]["number"]
        repo = data["repository"]["full_name"]
        
        # Scan changed files...
        # Post comment...
    
    return {"status": "processed"}
```

### Step 2: Configure GitHub Webhook

1. Go to repository **Settings → Webhooks**
2. Click **Add webhook**
3. Configure:
   - **Payload URL:** `http://your-server:8000/github/webhook`
   - **Content type:** `application/json`
   - **Secret:** Your webhook secret
   - **Events:** Select "Pull requests"

---

## 📊 Monitoring

### View Scan Results

1. Go to PR → **Checks** tab
2. Click on **PR Security Review**
3. Download **security-scan-results** artifact

### Example Results JSON:

```json
{
  "total_vulnerabilities": 2,
  "files_scanned": 3,
  "results": [
    {
      "file": "auth.py",
      "vulnerabilities": [
        {
          "type": "hardcoded_credentials",
          "severity": "critical",
          "line_number": 5,
          "description": "Hardcoded password detected"
        }
      ]
    }
  ]
}
```

---

## 🎯 Best Practices

### 1. Required Checks

Make the security scan a required check:
1. Go to **Settings → Branches**
2. Add branch protection rule
3. Enable **Require status checks to pass**
4. Select **PR Security Review**

### 2. Automated Fixes

Add a bot that automatically creates fix PRs:

```yaml
- name: Create fix PR
  if: failure()
  run: |
    # Get secure code from API
    # Create new branch
    # Commit fixes
    # Open PR
```

### 3. Notifications

Add Slack/Discord notifications:

```yaml
- name: Notify team
  if: failure()
  run: |
    curl -X POST $SLACK_WEBHOOK \
      -d '{"text":"🚨 Security vulnerabilities found in PR #${{ github.event.pull_request.number }}"}'
```

---

## 🔍 Troubleshooting

### Issue: "API connection failed"

**Solutions:**
- Check `PR_REVIEWER_URL` is accessible from GitHub Actions
- For local testing, use ngrok: `ngrok http 8000`
- Or deploy to a public server

### Issue: "Authentication failed"

**Solutions:**
- Verify `PR_REVIEWER_API_KEY` matches your `.env`
- Check for extra spaces in secret value
- Test API manually: `curl -H "X-API-Key: your-key" http://your-server:8000/health`

### Issue: "No files scanned"

**Solutions:**
- Check file extensions in workflow
- Verify files are in the PR diff
- Check GitHub Actions logs

---

## 📚 Examples

### Example 1: Scan Only Critical Files

```yaml
files: |
  **/auth*.py
  **/security*.py
  **/login*.py
```

### Example 2: Different Rules Per Branch

```yaml
on:
  pull_request:
    branches:
      - main  # Strict scanning
  push:
    branches:
      - develop  # Lenient scanning
```

### Example 3: Custom Severity Threshold

Modify the Python script to only fail on critical:

```python
if vuln['severity'] == 'critical':
    total_vulnerabilities += 1
```

---

## 🚀 Next Steps

1. **Test the integration** with a sample PR
2. **Customize the workflow** for your needs
3. **Make it required** for all PRs
4. **Monitor results** and adjust rules
5. **Automate fixes** with bot

---

## 📞 Support

- **Workflow not running?** Check Actions tab in GitHub
- **API not responding?** Check server logs in `logs/`
- **Need custom rules?** Edit `config/security_rules.json`

---

## ✅ Integration Checklist

- [ ] GitHub Actions workflow added
- [ ] Secrets configured (URL + API Key)
- [ ] Test PR created and scanned
- [ ] PR comments working
- [ ] Made check required (optional)
- [ ] Team notified about new security checks
- [ ] Documentation shared with team

---

**Status:** ✅ GitHub Integration Ready  
**Tested:** GitHub Actions, PR Comments  
**Supported:** Python, JavaScript, Java, TypeScript