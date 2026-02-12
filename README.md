# PR Security Reviewer

AI-powered security code review system using Google Agent Development Kit (ADK) and Vertex AI.

## Overview

This application analyzes Pull Request code for security vulnerabilities and automatically generates secure, executable code fixes. It uses a multi-agent system powered by Google's Vertex AI Gemini model.

## Features

- 🔍 **Vulnerability Detection**: Detects SQL injection, hardcoded credentials, command injection, path traversal, XSS, weak crypto, and more
- 🔧 **Automated Remediation**: Generates secure, production-ready code fixes
- ✅ **Code Validation**: Validates that fixes are syntactically correct and executable
- 🤖 **Multi-Agent System**: Specialized agents for analysis, remediation, and validation
- 🌐 **REST API**: FastAPI-based API for easy integration
- 🚀 **Cloud-Ready**: Docker support and ready for Google Cloud Run deployment

## Architecture

```
┌─────────────────────────────────────────────┐
│         PR Security Review API              │
└─────────────────────────────────────────────┘
                    │
      ┌─────────────┼─────────────┐
      │             │             │
┌─────▼─────┐ ┌────▼────┐  ┌────▼────┐
│ Analyzer  │ │Remedia- │  │Validator│
│  Agent    │ │tion     │  │  Agent  │
│           │ │ Agent   │  │         │
└─────┬─────┘ └────┬────┘  └────┬────┘
      │            │            │
      └────────────┼────────────┘
                   │
          ┌────────▼────────┐
          │  Vertex AI      │
          │  (Gemini)       │
          └─────────────────┘
```

## Project Structure

```
pr-security-reviewer/
├── agents/                 # Multi-agent system
│   ├── base_agent.py      # Base agent with Vertex AI
│   ├── analyzer_agent.py  # Vulnerability detection
│   ├── remediation_agent.py # Secure code generation
│   └── validator_agent.py # Code validation
├── tools/                 # Analysis tools
│   ├── vulnerability_scanner.py # Pattern matching
│   └── code_validator.py # Syntax validation
├── models/               # Data models
│   └── schemas.py       # Pydantic schemas
├── config/              # Configuration
│   ├── gcp_config.py   # Google Cloud config
│   └── security_rules.json # Vulnerability patterns
├── tests/              # Test samples
│   └── vulnerable_samples.py
├── main.py            # FastAPI application
├── requirements.txt   # Dependencies
└── Dockerfile        # Container configuration
```

## Prerequisites

- Python 3.11+
- Google Cloud Project with Vertex AI enabled
- Google Cloud credentials (service account key)

## Installation

### 1. Clone the repository

```bash
cd pr-security-reviewer
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Google Cloud credentials

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Update `.env` with your credentials:

```env
GOOGLE_CLOUD_PROJECT=ai-connect-sap26bk-356
GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json
GCP_REGION=us-central1
VERTEX_AI_MODEL=gemini-pro
VERTEX_AI_LOCATION=us-central1
```

Place your service account key file in the project directory.

### 4. Run the application

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, access the interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### POST /api/v1/review

Analyze code for vulnerabilities and generate secure fixes.

**Request:**
```json
{
  "code": "string",
  "language": "python",
  "filename": "optional_filename.py",
  "context": "optional context"
}
```

**Response:**
```json
{
  "success": true,
  "vulnerabilities_found": 2,
  "vulnerabilities": [...],
  "secure_code": "fixed code here",
  "suggestions": [...],
  "validation": {...},
  "analysis_time_ms": 1234.56,
  "message": "Analysis complete"
}
```

### POST /api/v1/analyze-only

Analyze code without generating fixes.

### GET /health

Health check endpoint.

## Usage Example

### Using cURL

```bash
curl -X POST "http://localhost:8000/api/v1/review" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "password = \"hardcoded123\"\nuser_id = input()\nquery = \"SELECT * FROM users WHERE id=\" + user_id",
    "language": "python",
    "filename": "auth.py"
  }'
```

### Using Python

```python
import requests

code = '''
password = "hardcoded123"
user_id = input()
query = "SELECT * FROM users WHERE id=" + user_id
'''

response = requests.post(
    "http://localhost:8000/api/v1/review",
    json={
        "code": code,
        "language": "python",
        "filename": "auth.py"
    }
)

result = response.json()
print(f"Found {result['vulnerabilities_found']} vulnerabilities")
print(f"Secure code:\n{result['secure_code']}")
```

## Docker Deployment

### Build the image

```bash
docker build -t pr-security-reviewer .
```

### Run the container

```bash
docker run -p 8000:8000 \
  -e GOOGLE_CLOUD_PROJECT=ai-connect-sap26bk-356 \
  -e GOOGLE_APPLICATION_CREDENTIALS=/app/key.json \
  -v $(pwd)/service-account-key.json:/app/key.json \
  pr-security-reviewer
```

## Google Cloud Run Deployment

### 1. Build and push to Container Registry

```bash
gcloud builds submit --tag gcr.io/ai-connect-sap26bk-356/pr-security-reviewer
```

### 2. Deploy to Cloud Run

```bash
gcloud run deploy pr-security-reviewer \
  --image gcr.io/ai-connect-sap26bk-356/pr-security-reviewer \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --timeout 300
```

## Supported Vulnerability Types

- **Hardcoded Credentials**: API keys, passwords, tokens
- **SQL Injection**: String concatenation in queries
- **Command Injection**: Unsafe system calls
- **Path Traversal**: Unsanitized file paths
- **XSS Vulnerabilities**: Unescaped HTML output
- **Weak Cryptography**: MD5, SHA1, ECB mode
- **Dangerous Functions**: eval(), exec()

## Testing

Test with vulnerable code samples:

```bash
python -c "
from tests.vulnerable_samples import get_sample
import requests

sample = get_sample('sql_injection')
response = requests.post(
    'http://localhost:8000/api/v1/review',
    json={'code': sample['code'], 'language': sample['language']}
)
print(response.json())
"
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_CLOUD_PROJECT` | GCP project ID | ai-connect-sap26bk-356 |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to service account key | ./service-account-key.json |
| `GCP_REGION` | GCP region | us-central1 |
| `VERTEX_AI_MODEL` | Vertex AI model name | gemini-pro |
| `VERTEX_AI_LOCATION` | Vertex AI location | us-central1 |
| `API_HOST` | API host | 0.0.0.0 |
| `API_PORT` | API port | 8000 |
| `TEMPERATURE` | AI temperature | 0.2 |
| `MAX_OUTPUT_TOKENS` | Max output tokens | 2048 |

## License

This project is created for the Google ADK Hackathon.

## Contributing

This is a hackathon project. For questions or issues, please contact the team.