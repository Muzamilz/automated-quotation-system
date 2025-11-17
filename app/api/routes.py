"""
API routes for the Quotation Microservice.

This module defines the REST API endpoints for quotation generation.
"""

import logging
from fastapi import APIRouter, HTTPException, status

from app.models import QuotationRequest, QuotationResponse
from app.services.quotation import QuotationService
from app.services.pricing import PricingCalculator
from app.integrations.email_generator import EmailGeneratorFactory


logger = logging.getLogger(__name__)


# Create API router
router = APIRouter(
    prefix="",
    tags=["quotations"]
)


# Initialize services
pricing_calculator = PricingCalculator()
email_generator = EmailGeneratorFactory.create_email_generator()
quotation_service = QuotationService(pricing_calculator, email_generator)


@router.post(
    "/quote",
    response_model=QuotationResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate a quotation",
    description="Generate a complete quotation with pricing calculations and AI-powered email draft",
    responses={
        200: {
            "description": "Successful quotation generation",
            "content": {
                "application/json": {
                    "example": {
                        "client": {
                            "name": "Gulf Engineering Co.",
                            "contact": "omar@client.com",
                            "lang": "en"
                        },
                        "currency": "SAR",
                        "line_items": [
                            {
                                "sku": "ALR-SL-90W",
                                "qty": 120,
                                "unit_cost": 240.0,
                                "margin_pct": 22.0,
                                "unit_price_with_margin": 292.8,
                                "line_total": 35136.0
                            },
                            {
                                "sku": "ALR-OBL-12V",
                                "qty": 40,
                                "unit_cost": 95.5,
                                "margin_pct": 18.0,
                                "unit_price_with_margin": 112.69,
                                "line_total": 4507.6
                            }
                        ],
                        "subtotal": 39643.6,
                        "grand_total": 39643.6,
                        "delivery_terms": "DAP Dammam, 4 weeks",
                        "notes": "Client asked for spec compliance with Tarsheed.",
                        "email_draft": "Dear Gulf Engineering Co.,\n\nThank you for your interest in our products. Please find below the quotation details:\n\nTotal Amount: 39643.6 SAR\nDelivery Terms: DAP Dammam, 4 weeks\n\nSpecial Notes: Client asked for spec compliance with Tarsheed.\n\nWe look forward to serving you.\n\nBest regards"
                    }
                }
            }
        },
        422: {
            "description": "Validation Error - Invalid request data",
            "content": {
                "application/json": {
                    "examples": {
                        "missing_field": {
                            "summary": "Missing required field",
                            "value": {
                                "detail": [
                                    {
                                        "type": "missing",
                                        "loc": ["body", "client"],
                                        "msg": "Field required",
                                        "input": {}
                                    }
                                ]
                            }
                        },
                        "invalid_email": {
                            "summary": "Invalid email format",
                            "value": {
                                "detail": [
                                    {
                                        "type": "value_error",
                                        "loc": ["body", "client", "contact"],
                                        "msg": "value is not a valid email address",
                                        "input": "invalid-email"
                                    }
                                ]
                            }
                        },
                        "invalid_quantity": {
                            "summary": "Invalid quantity (must be > 0)",
                            "value": {
                                "detail": [
                                    {
                                        "type": "greater_than",
                                        "loc": ["body", "items", 0, "qty"],
                                        "msg": "Input should be greater than 0",
                                        "input": 0
                                    }
                                ]
                            }
                        },
                        "invalid_margin": {
                            "summary": "Invalid margin percentage (must be 0-100)",
                            "value": {
                                "detail": [
                                    {
                                        "type": "less_than_equal",
                                        "loc": ["body", "items", 0, "margin_pct"],
                                        "msg": "Input should be less than or equal to 100",
                                        "input": 150
                                    }
                                ]
                            }
                        },
                        "invalid_currency": {
                            "summary": "Invalid currency code (must be 3 characters)",
                            "value": {
                                "detail": [
                                    {
                                        "type": "string_too_short",
                                        "loc": ["body", "currency"],
                                        "msg": "String should have at least 3 characters",
                                        "input": "US"
                                    }
                                ]
                            }
                        },
                        "empty_items": {
                            "summary": "Empty items list (at least 1 required)",
                            "value": {
                                "detail": [
                                    {
                                        "type": "too_short",
                                        "loc": ["body", "items"],
                                        "msg": "List should have at least 1 item after validation",
                                        "input": []
                                    }
                                ]
                            }
                        }
                    }
                }
            }
        },
        500: {
            "description": "Internal Server Error - Unexpected error during quotation generation",
            "content": {
                "application/json": {
                    "examples": {
                        "general_error": {
                            "summary": "General server error",
                            "value": {
                                "detail": "Internal server error"
                            }
                        },
                        "quotation_generation_error": {
                            "summary": "Quotation generation failure",
                            "value": {
                                "detail": "Failed to generate quotation"
                            }
                        }
                    }
                }
            }
        }
    }
)
async def create_quotation(request: QuotationRequest) -> QuotationResponse:
    """
    Generate a quotation with pricing calculations and email draft.
    
    This endpoint accepts quotation request data including client information,
    line items, and delivery terms. It calculates pricing with margins and
    generates a professional email draft in the client's preferred language.
    
    Args:
        request: QuotationRequest with client info, items, and delivery terms
        
    Returns:
        QuotationResponse with calculated pricing and email draft
        
    Raises:
        HTTPException: 422 for validation errors (handled by FastAPI/Pydantic)
        HTTPException: 500 for unexpected errors (handled by global exception handler)
    """
    try:
        logger.info(f"Processing quotation request for client: {request.client.name}")
        
        # Generate quotation using the service
        response = await quotation_service.generate_quotation(request)
        
        logger.info(f"Successfully generated quotation for client: {request.client.name}")
        return response
        
    except Exception as e:
        logger.error(f"Error generating quotation: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate quotation"
        )
