# Quick Start Guide - PR Security Reviewer

This guide will help you get the PR Security Reviewer up and running quickly.

## Prerequisites

✅ Python 3.11 or higher  
✅ Google Cloud Project with Vertex AI enabled  
✅ Google Cloud credentials (service account key)  

## Setup Steps

### 1. Navigate to Project Directory

```bash
cd pr-security-reviewer
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and update with your Google Cloud credentials:

```env
GOOGLE_CLOUD_PROJECT=ai-connect-sap26bk-356
GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json
GCP_REGION=us-central1
VERTEX_AI_MODEL=gemini-pro
VERTEX_AI_LOCATION=us-central1
```

**Important:** Place your service account key JSON file in the project directory.

### 5. Start the API Server

```bash
python main.py
```

Or using uvicorn:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

### 6. Access API Documentation

Open your browser and navigate to:
- **Swagger UI:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

## Testing the API

### Test 1: Health Check

```bash
curl http://localhost:8000/health
```

### Test 2: Analyze Vulnerable Code

```bash
curl -X POST "http://localhost:8000/api/v1/review" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "password = \"hardcoded123\"\nuser_id = input()\nquery = \"SELECT * FROM users WHERE id=\" + user_id",
    "language": "python"
  }'
```

### Test 3: Run Test Suite

```bash
python test_api.py
```

## Example Code Review

### Python Example

```python
import requests

code = """
import os

# Hardcoded API key
API_KEY = "sk-1234567890abcdef"

def delete_files(filename):
    # Command injection vulnerability
    os.system(f"rm -rf {filename}")
"""

response = requests.post(
    "http://localhost:8000/api/v1/review",
    json={
        "code": code,
        "language": "python",
        "filename": "vulnerable.py"
    }
)

result = response.json()
print(f"✅ Found {result['vulnerabilities_found']} vulnerabilities")

# Print secure code
if result.get('secure_code'):
    print("\n🔒 Secure Code:")
    print(result['secure_code'])
```

## Deployment to Google Cloud Run

### Option 1: Using Deployment Script

```bash
# Make sure you're authenticated
gcloud auth login
gcloud config set project ai-connect-sap26bk-356

# Run deployment script
./deploy.sh
```

### Option 2: Manual Deployment

```bash
# Build and push image
gcloud builds submit --tag gcr.io/ai-connect-sap26bk-356/pr-security-reviewer

# Deploy to Cloud Run
gcloud run deploy pr-security-reviewer \
  --image gcr.io/ai-connect-sap26bk-356/pr-security-reviewer \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi
```

## Docker Usage

### Build Docker Image

```bash
docker build -t pr-security-reviewer .
```

### Run with Docker

```bash
docker run -p 8000:8000 \
  -e GOOGLE_CLOUD_PROJECT=ai-connect-sap26bk-356 \
  -e GOOGLE_APPLICATION_CREDENTIALS=/app/key.json \
  -v $(pwd)/service-account-key.json:/app/key.json \
  pr-security-reviewer
```

## Common Issues

### Issue: "Agents not initialized"

**Solution:** Make sure your Google Cloud credentials are properly configured and Vertex AI API is enabled in your project.

```bash
gcloud services enable aiplatform.googleapis.com
```

### Issue: "Module not found"

**Solution:** Ensure all dependencies are installed:

```bash
pip install -r requirements.txt
```

### Issue: "Permission denied"

**Solution:** Make scripts executable:

```bash
chmod +x deploy.sh test_api.py
```

## Next Steps

1. ✅ Review the full API documentation at `/docs`
2. ✅ Test with different vulnerability samples in `tests/vulnerable_samples.py`
3. ✅ Customize security rules in `config/security_rules.json`
4. ✅ Deploy to Google Cloud Run for production use

## Support

For issues or questions, please refer to:
- Main documentation: `README.md`
- API documentation: `http://localhost:8000/docs`
- Test samples: `tests/vulnerable_samples.py`

---

**Happy Secure Coding! 🔒**