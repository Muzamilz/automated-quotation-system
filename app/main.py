"""
FastAPI application initialization for the Quotation Microservice.

This module sets up the FastAPI application with middleware, exception handlers,
and API documentation configuration.
"""

import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


# Initialize FastAPI application
app = FastAPI(
    title="Quotation Microservice",
    description="""
## Quotation Microservice API

A REST API service for automated sales quotation generation with AI-powered email drafts.

### Features

* **Automated Pricing Calculations**: Calculate line totals and grand totals with configurable margin percentages
* **Multi-language Support**: Generate email drafts in English and Arabic
* **AI-Powered Email Generation**: Uses OpenAI GPT-3.5-turbo for professional email drafts
* **Mock Mode**: Fallback to template-based emails when OpenAI API key is not configured
* **Input Validation**: Comprehensive validation using Pydantic models

### Workflow

1. Submit quotation request with client info, line items, and delivery terms
2. System calculates pricing with margins for each line item
3. AI generates a professional email draft in the client's preferred language
4. Receive complete quotation response with all calculations and email draft

### Authentication

Currently no authentication required. Configure as needed for production deployment.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "Quotation Service Support",
        "email": "support@example.com"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    }
)


# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include API routes
app.include_router(router)


# General exception handler for 500 errors
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle unexpected exceptions and return 500 error.
    
    Args:
        request: The incoming request
        exc: The exception that was raised
        
    Returns:
        JSON response with error details
    """
    logger.error(f"Unexpected error processing request {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


@app.get("/")
async def root():
    """Root endpoint providing service information."""
    return {
        "service": "Quotation Microservice",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }
