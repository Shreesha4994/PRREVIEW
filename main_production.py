"""Production-ready FastAPI application for PR Security Reviewer."""

import time
from datetime import datetime
from fastapi import FastAPI, HTTPException, status, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from config.gcp_config import config
from models.schemas import (
    CodeReviewRequest,
    CodeReviewResponse,
    HealthResponse,
)
from agents.analyzer_agent import AnalyzerAgent
from agents.remediation_agent import RemediationAgent
from agents.validator_agent import ValidatorAgent
from utils.logger import logger
from utils.auth import verify_api_key
from utils.rate_limiter import check_rate_limit, rate_limiter
from utils.error_handlers import (
    validation_exception_handler,
    http_exception_handler,
    general_exception_handler,
    ErrorHandler
)

# Initialize FastAPI app
app = FastAPI(
    title="PR Security Reviewer - Production",
    description="AI-powered security code review system using Google ADK (Production Mode)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
class TimingMiddleware(BaseHTTPMiddleware):
    """Middleware to track request timing."""
    
    async def dispatch(self, request: Request, call_next):
        """Process request and track timing."""
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration_ms = (time.time() - start_time) * 1000
        
        # Add timing header
        response.headers["X-Process-Time"] = f"{duration_ms:.2f}ms"
        
        # Add rate limit headers if available
        if hasattr(request.state, "rate_limit_info"):
            rate_info = request.state.rate_limit_info
            response.headers["X-RateLimit-Limit-Minute"] = str(rate_info["minute_limit"])
            response.headers["X-RateLimit-Remaining-Minute"] = str(rate_info["minute_remaining"])
            response.headers["X-RateLimit-Limit-Hour"] = str(rate_info["hour_limit"])
            response.headers["X-RateLimit-Remaining-Hour"] = str(rate_info["hour_remaining"])
        
        # Log request
        logger.log_request(
            method=request.method,
            path=str(request.url.path),
            status_code=response.status_code,
            duration_ms=duration_ms
        )
        
        return response


app.add_middleware(TimingMiddleware)

# Register error handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Global agent instances
analyzer_agent = None
remediation_agent = None
validator_agent = None
agents_initialized = False


@app.on_event("startup")
async def startup_event():
    """Initialize agents on startup with error handling."""
    global analyzer_agent, remediation_agent, validator_agent, agents_initialized
    
    logger.info("🚀 Starting PR Security Reviewer (Production Mode)")
    logger.info(f"📦 Project: {config.project_id}")
    logger.info(f"🌍 Region: {config.region}")
    
    try:
        # Initialize agents with error handling
        with ErrorHandler("Agent Initialization"):
            logger.info("Initializing Analyzer Agent...")
            analyzer_agent = AnalyzerAgent()
            
            logger.info("Initializing Remediation Agent...")
            remediation_agent = RemediationAgent()
            
            logger.info("Initializing Validator Agent...")
            validator_agent = ValidatorAgent()
            
            agents_initialized = True
            logger.info("✅ All agents initialized successfully!")
            
    except Exception as e:
        logger.critical(
            "Failed to initialize agents",
            error=str(e),
            exc_info=True
        )
        logger.warning("⚠️  Running in FALLBACK mode (pattern-based detection only)")
        agents_initialized = False


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("🛑 Shutting down PR Security Reviewer")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "PR Security Reviewer API - Production Mode",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
        "health": "/health",
        "agents_status": "initialized" if agents_initialized else "fallback_mode"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Enhanced health check endpoint."""
    try:
        # Check if agents are responsive
        vertex_ai_status = agents_initialized
        
        return HealthResponse(
            status="healthy" if vertex_ai_status else "degraded",
            version="1.0.0-production",
            vertex_ai_configured=vertex_ai_status,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return HealthResponse(
            status="unhealthy",
            version="1.0.0-production",
            vertex_ai_configured=False,
            timestamp=datetime.now().isoformat()
        )


@app.get("/health/ready", tags=["Health"])
async def readiness_check():
    """Readiness probe - is the service ready to handle requests."""
    if not agents_initialized:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"ready": False, "reason": "Agents not initialized"}
        )
    
    return {"ready": True, "agents": "operational"}


@app.get("/health/live", tags=["Health"])
async def liveness_check():
    """Liveness probe - is the service alive."""
    return {"alive": True, "timestamp": datetime.now().isoformat()}


@app.get("/metrics", tags=["Monitoring"])
async def get_metrics(api_key: str = Depends(verify_api_key)):
    """Get service metrics."""
    rate_info = rate_limiter.get_rate_limit_info(api_key)
    
    return {
        "service": "pr-security-reviewer",
        "uptime_seconds": time.time() - app.state.start_time if hasattr(app.state, "start_time") else 0,
        "agents_status": "initialized" if agents_initialized else "fallback",
        "rate_limits": rate_info
    }


@app.post("/api/v1/review", response_model=CodeReviewResponse, tags=["Code Review"])
async def review_code(
    request: Request,
    code_request: CodeReviewRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Analyze code for security vulnerabilities and generate secure fixes (Production).
    
    This endpoint:
    1. Authenticates the request
    2. Checks rate limits
    3. Analyzes the code for vulnerabilities
    4. Generates secure code fixes
    5. Validates the fixed code
    6. Returns a comprehensive security review
    """
    start_time = time.time()
    
    # Check rate limit
    await check_rate_limit(request, api_key)
    
    try:
        # Input validation
        if not code_request.code or len(code_request.code.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Code cannot be empty"
            )
        
        if len(code_request.code) > 100000:  # 100KB limit
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Code size exceeds maximum limit of 100KB"
            )
        
        logger.info(
            f"Processing code review request",
            language=code_request.language,
            filename=code_request.filename,
            code_length=len(code_request.code)
        )
        
        # Step 1: Analyze code for vulnerabilities
        if not analyzer_agent:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Analyzer agent not available. Service in maintenance mode."
            )
        
        with ErrorHandler("Code Analysis"):
            analysis_result = analyzer_agent.analyze_code(
                code=code_request.code,
                language=code_request.language,
                filename=code_request.filename
            )
        
        vulnerabilities = analysis_result["vulnerabilities"]
        
        # Step 2: Generate secure code if vulnerabilities found
        secure_code = None
        suggestions = []
        validation_result = None
        
        if vulnerabilities and remediation_agent:
            logger.info(f"Found {len(vulnerabilities)} vulnerabilities, generating fixes")
            
            with ErrorHandler("Code Remediation"):
                remediation_result = remediation_agent.generate_secure_code(
                    code=code_request.code,
                    vulnerabilities=vulnerabilities,
                    language=code_request.language
                )
            
            secure_code = remediation_result.get("secure_code")
            suggestions = remediation_result.get("suggestions", [])
            
            # Step 3: Validate the secure code
            if secure_code and validator_agent:
                logger.info("Validating secure code")
                
                with ErrorHandler("Code Validation"):
                    validation_result = validator_agent.quick_validate(
                        code=secure_code,
                        language=code_request.language
                    )
        else:
            logger.info("No vulnerabilities found or remediation agent unavailable")
        
        # Calculate analysis time
        analysis_time = (time.time() - start_time) * 1000
        
        # Build response
        response = CodeReviewResponse(
            success=True,
            vulnerabilities_found=len(vulnerabilities),
            vulnerabilities=vulnerabilities,
            secure_code=secure_code,
            suggestions=suggestions,
            validation=validation_result,
            analysis_time_ms=round(analysis_time, 2),
            agent_details={
                "analyzer": "AnalyzerAgent (Vertex AI Gemini)" if agents_initialized else "Pattern-based only",
                "remediator": "RemediationAgent (Vertex AI Gemini)" if agents_initialized else "Unavailable",
                "validator": "ValidatorAgent" if agents_initialized else "Basic syntax check",
                "model": config.vertex_ai_model if agents_initialized else "N/A",
                "mode": "production"
            },
            message=f"Analysis complete. Found {len(vulnerabilities)} vulnerability(ies)."
        )
        
        logger.info(
            "Code review completed successfully",
            vulnerabilities_found=len(vulnerabilities),
            analysis_time_ms=analysis_time
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Error during code review",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during code review: {str(e)}"
        )


@app.post("/api/v1/analyze-only", tags=["Code Review"])
async def analyze_only(
    request: Request,
    code_request: CodeReviewRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Analyze code for vulnerabilities without generating fixes (Production).
    """
    # Check rate limit
    await check_rate_limit(request, api_key)
    
    try:
        if not analyzer_agent:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Analyzer agent not available"
            )
        
        logger.info(f"Analyzing code ({code_request.language})")
        
        with ErrorHandler("Code Analysis"):
            analysis_result = analyzer_agent.analyze_code(
                code=code_request.code,
                language=code_request.language,
                filename=code_request.filename
            )
        
        return {
            "success": True,
            "vulnerabilities_found": len(analysis_result["vulnerabilities"]),
            "vulnerabilities": analysis_result["vulnerabilities"],
            "ai_insights": analysis_result.get("ai_insights", {})
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error during analysis", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during analysis: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    
    # Store start time
    app.state.start_time = time.time()
    
    logger.info("🚀 Starting PR Security Reviewer API (Production Mode)")
    logger.info(f"📍 Host: {config.api_host}:{config.api_port}")
    logger.info(f"🔐 Authentication: Enabled")
    logger.info(f"⚡ Rate Limiting: Enabled")
    logger.info(f"📝 Logging: Production Mode")
    
    uvicorn.run(
        "main_production:app",
        host=config.api_host,
        port=config.api_port,
        reload=False,  # Disabled in production
        log_level="info"
    )