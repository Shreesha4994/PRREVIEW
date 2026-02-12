"""Flask application for PR Security Reviewer - SAP BTP Compatible."""

import time
import os
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from functools import wraps

from config.gcp_config import config
from agents.analyzer_agent import AnalyzerAgent
from agents.remediation_agent import RemediationAgent
from agents.validator_agent import ValidatorAgent
from tools.fallback_scanner import FallbackScanner
from utils.logger import logger
from utils.rate_limiter import rate_limiter

# Initialize Flask app
app = Flask(__name__)

# Enable CORS
CORS(app, origins=config.allowed_origins)

# Global agent instances
analyzer_agent = None
remediation_agent = None
validator_agent = None
agents_initialized = False
app_start_time = time.time()


def require_api_key(f):
    """Decorator to require API key authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        
        if not api_key or api_key != config.api_key:
            logger.warning("Invalid API key attempt", ip=request.remote_addr)
            return jsonify({
                "success": False,
                "error": "Invalid or missing API key"
            }), 401
        
        return f(*args, **kwargs)
    return decorated_function


def check_rate_limit_decorator(f):
    """Decorator to check rate limits."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key', 'unknown')
        
        allowed, message = rate_limiter.check_rate_limit(api_key)
        if not allowed:
            return jsonify({
                "success": False,
                "error": message
            }), 429
        
        # Add rate limit info to response
        rate_info = rate_limiter.get_rate_limit_info(api_key)
        
        # Execute function
        result = f(*args, **kwargs)
        
        # Add headers if response is a tuple
        if isinstance(result, tuple):
            response, status = result
        else:
            response = result
            status = 200
        
        if isinstance(response, dict):
            response = jsonify(response)
        
        # Add rate limit headers
        response.headers['X-RateLimit-Limit-Minute'] = str(rate_info['minute_limit'])
        response.headers['X-RateLimit-Remaining-Minute'] = str(rate_info['minute_remaining'])
        response.headers['X-RateLimit-Limit-Hour'] = str(rate_info['hour_limit'])
        response.headers['X-RateLimit-Remaining-Hour'] = str(rate_info['hour_remaining'])
        
        return response, status
    
    return decorated_function


@app.before_request
def before_request():
    """Log request start time."""
    request.start_time = time.time()


@app.after_request
def after_request(response):
    """Log request completion and add timing headers."""
    if hasattr(request, 'start_time'):
        duration_ms = (time.time() - request.start_time) * 1000
        response.headers['X-Process-Time'] = f"{duration_ms:.2f}ms"
        
        logger.log_request(
            method=request.method,
            path=request.path,
            status_code=response.status_code,
            duration_ms=duration_ms
        )
    
    return response


# Initialize agents on startup
def initialize_agents():
    """Initialize agents on application startup."""
    global analyzer_agent, remediation_agent, validator_agent, agents_initialized
    
    logger.info("🚀 Initializing PR Security Reviewer (Flask/SAP BTP)")
    logger.info(f"📦 Project: {config.project_id}")
    logger.info(f"🌍 Region: {config.region}")
    
    try:
        logger.info("Initializing Analyzer Agent...")
        analyzer_agent = AnalyzerAgent()
        
        logger.info("Initializing Remediation Agent...")
        remediation_agent = RemediationAgent()
        
        logger.info("Initializing Validator Agent...")
        validator_agent = ValidatorAgent()
        
        agents_initialized = True
        logger.info("✅ All agents initialized successfully!")
        
    except Exception as e:
        logger.critical(f"Failed to initialize agents: {e}", exc_info=True)
        logger.warning("⚠️  Falling back to pattern-based scanner")
        
        # Initialize fallback scanner
        try:
            fallback = FallbackScanner()
            analyzer_agent = fallback
            remediation_agent = fallback
            agents_initialized = False
            logger.info("✅ Fallback scanner initialized successfully!")
        except Exception as fallback_error:
            logger.critical(f"Failed to initialize fallback scanner: {fallback_error}")
            analyzer_agent = None
            remediation_agent = None
            agents_initialized = False


# Root endpoint
@app.route('/', methods=['GET'])
def root():
    """Root endpoint."""
    return jsonify({
        "message": "PR Security Reviewer API - SAP BTP",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
        "health": "/health",
        "agents_status": "initialized" if agents_initialized else "fallback_mode",
        "platform": "SAP BTP Cloud Foundry"
    })


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy" if agents_initialized else "degraded",
        "version": "1.0.0-sap-btp",
        "vertex_ai_configured": agents_initialized,
        "timestamp": datetime.now().isoformat(),
        "uptime_seconds": round(time.time() - app_start_time, 2)
    })


@app.route('/health/ready', methods=['GET'])
def readiness_check():
    """Readiness probe."""
    if not agents_initialized:
        return jsonify({
            "ready": False,
            "reason": "Agents not initialized"
        }), 503
    
    return jsonify({"ready": True, "agents": "operational"})


@app.route('/health/live', methods=['GET'])
def liveness_check():
    """Liveness probe."""
    return jsonify({
        "alive": True,
        "timestamp": datetime.now().isoformat()
    })


@app.route('/metrics', methods=['GET'])
@require_api_key
def get_metrics():
    """Get service metrics."""
    api_key = request.headers.get('X-API-Key')
    rate_info = rate_limiter.get_rate_limit_info(api_key)
    
    return jsonify({
        "service": "pr-security-reviewer",
        "uptime_seconds": round(time.time() - app_start_time, 2),
        "agents_status": "initialized" if agents_initialized else "fallback",
        "rate_limits": rate_info,
        "platform": "SAP BTP Cloud Foundry"
    })


@app.route('/api/v1/review', methods=['POST'])
@require_api_key
@check_rate_limit_decorator
def review_code():
    """Analyze code for security vulnerabilities and generate secure fixes."""
    start_time = time.time()
    
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "Invalid JSON"
            }), 400
        
        code = data.get('code', '')
        language = data.get('language', 'python')
        filename = data.get('filename', 'unknown')
        
        # Input validation
        if not code or len(code.strip()) == 0:
            return jsonify({
                "success": False,
                "error": "Code cannot be empty"
            }), 400
        
        if len(code) > 100000:
            return jsonify({
                "success": False,
                "error": "Code size exceeds maximum limit of 100KB"
            }), 413
        
        logger.info(
            f"Processing code review request",
            language=language,
            filename=filename,
            code_length=len(code)
        )
        
        # Step 1: Analyze code
        if not analyzer_agent:
            return jsonify({
                "success": False,
                "error": "Analyzer agent not available"
            }), 503
        
        analysis_result = analyzer_agent.analyze_code(
            code=code,
            language=language,
            filename=filename
        )
        
        vulnerabilities = analysis_result["vulnerabilities"]
        
        # Step 2: Generate secure code if needed
        secure_code = None
        suggestions = []
        validation_result = None
        
        if vulnerabilities and remediation_agent:
            logger.info(f"Found {len(vulnerabilities)} vulnerabilities, generating fixes")
            
            remediation_result = remediation_agent.generate_secure_code(
                code=code,
                vulnerabilities=vulnerabilities,
                language=language
            )
            
            secure_code = remediation_result.get("secure_code")
            suggestions = remediation_result.get("suggestions", [])
            
            # Step 3: Validate secure code
            if secure_code and validator_agent:
                logger.info("Validating secure code")
                validation_result = validator_agent.quick_validate(
                    code=secure_code,
                    language=language
                )
        
        # Calculate timing
        analysis_time = (time.time() - start_time) * 1000
        
        # Build response
        response_data = {
            "success": True,
            "vulnerabilities_found": len(vulnerabilities),
            "vulnerabilities": [
                {
                    "type": v.type,
                    "severity": v.severity,
                    "line_number": v.line_number,
                    "description": v.description,
                    "cwe_id": v.cwe_id,
                    "remediation": v.remediation
                } for v in vulnerabilities
            ],
            "secure_code": secure_code,
            "suggestions": suggestions,
            "validation": validation_result.__dict__ if validation_result else None,
            "analysis_time_ms": round(analysis_time, 2),
            "agent_details": {
                "analyzer": "AnalyzerAgent (Vertex AI)" if agents_initialized else "Pattern-based",
                "model": config.vertex_ai_model if agents_initialized else "N/A",
                "mode": "production-sap-btp"
            },
            "message": f"Analysis complete. Found {len(vulnerabilities)} vulnerability(ies)."
        }
        
        logger.info(
            "Code review completed",
            vulnerabilities_found=len(vulnerabilities),
            analysis_time_ms=analysis_time
        )
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error during code review: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Error during code review: {str(e)}"
        }), 500


@app.route('/api/v1/analyze-only', methods=['POST'])
@require_api_key
@check_rate_limit_decorator
def analyze_only():
    """Analyze code for vulnerabilities without generating fixes."""
    try:
        data = request.get_json()
        
        if not analyzer_agent:
            return jsonify({
                "success": False,
                "error": "Analyzer agent not available"
            }), 503
        
        code = data.get('code', '')
        language = data.get('language', 'python')
        filename = data.get('filename', 'unknown')
        
        logger.info(f"Analyzing code ({language})")
        
        analysis_result = analyzer_agent.analyze_code(
            code=code,
            language=language,
            filename=filename
        )
        
        return jsonify({
            "success": True,
            "vulnerabilities_found": len(analysis_result["vulnerabilities"]),
            "vulnerabilities": [
                {
                    "type": v.type,
                    "severity": v.severity,
                    "line_number": v.line_number,
                    "description": v.description,
                    "cwe_id": v.cwe_id,
                    "remediation": v.remediation
                } for v in analysis_result["vulnerabilities"]
            ],
            "ai_insights": analysis_result.get("ai_insights", {})
        })
        
    except Exception as e:
        logger.error(f"Error during analysis: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Error during analysis: {str(e)}"
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "success": False,
        "error": "Endpoint not found",
        "available_endpoints": ["/", "/health", "/api/v1/review", "/api/v1/analyze-only"]
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500


# Initialize agents on module load (for gunicorn)
initialize_agents()

if __name__ == '__main__':
    # Get port from environment (SAP BTP sets this)
    port = int(os.environ.get('PORT', config.api_port))
    
    logger.info("🚀 Starting Flask application")
    logger.info(f"📍 Port: {port}")
    logger.info(f"🔐 Authentication: Enabled")
    logger.info(f"⚡ Rate Limiting: Enabled")
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=port,
        debug=False
    )
