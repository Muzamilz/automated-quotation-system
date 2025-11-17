"""
Pydantic data models for the Quotation Microservice.

This module defines the request and response models for the quotation API,
including validation constraints for client information, line items, and quotation data.
"""

from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class ClientInfo(BaseModel):
    """Client information model with contact details and language preference."""
    
    name: str = Field(
        examples=["Gulf Engineering Co.", "شركة الخليج للهندسة"]
    )
    contact: EmailStr = Field(
        examples=["omar@client.com", "contact@gulfeng.sa"]
    )
    lang: Literal["en", "ar"] = Field(
        examples=["en", "ar"],
        description="Client's preferred language for email draft (en=English, ar=Arabic)"
    )


class LineItem(BaseModel):
    """Line item model representing a single product in a quotation."""
    
    sku: str = Field(
        examples=["ALR-SL-90W", "LED-PANEL-60X60", "CABLE-3X2.5"]
    )
    qty: int = Field(
        gt=0,
        examples=[120, 40, 500],
        description="Quantity must be greater than 0"
    )
    unit_cost: float = Field(
        gt=0,
        examples=[240.0, 95.5, 12.75],
        description="Unit cost must be greater than 0"
    )
    margin_pct: float = Field(
        ge=0,
        le=100,
        examples=[22.0, 18.0, 25.0],
        description="Margin percentage must be between 0 and 100"
    )


class QuotationRequest(BaseModel):
    """Request model for creating a quotation."""
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "client": {
                        "name": "Gulf Engineering Co.",
                        "contact": "omar@client.com",
                        "lang": "en"
                    },
                    "currency": "SAR",
                    "items": [
                        {
                            "sku": "ALR-SL-90W",
                            "qty": 120,
                            "unit_cost": 240.0,
                            "margin_pct": 22.0
                        },
                        {
                            "sku": "ALR-OBL-12V",
                            "qty": 40,
                            "unit_cost": 95.5,
                            "margin_pct": 18.0
                        }
                    ],
                    "delivery_terms": "DAP Dammam, 4 weeks",
                    "notes": "Client asked for spec compliance with Tarsheed."
                },
                {
                    "client": {
                        "name": "شركة الخليج للهندسة",
                        "contact": "contact@gulfeng.sa",
                        "lang": "ar"
                    },
                    "currency": "AED",
                    "items": [
                        {
                            "sku": "LED-PANEL-60X60",
                            "qty": 200,
                            "unit_cost": 85.0,
                            "margin_pct": 25.0
                        }
                    ],
                    "delivery_terms": "FOB Dubai, 3 weeks",
                    "notes": "عميل مهم - يرجى التسليم في الموعد المحدد"
                }
            ]
        }
    }
    
    client: ClientInfo
    currency: str = Field(
        min_length=3,
        max_length=3,
        examples=["SAR", "USD", "AED"],
        description="ISO 4217 currency code (3 letters)"
    )
    items: list[LineItem] = Field(
        min_length=1,
        description="At least one line item is required"
    )
    delivery_terms: str = Field(
        examples=["DAP Dammam, 4 weeks", "FOB Jeddah, 2 weeks", "EXW Riyadh"]
    )
    notes: str = Field(
        default="",
        examples=["Client asked for spec compliance with Tarsheed.", "Rush order - expedite shipping"]
    )


class LineItemResult(BaseModel):
    """Result model for a calculated line item with pricing details."""
    
    sku: str = Field(examples=["ALR-SL-90W"])
    qty: int = Field(examples=[120])
    unit_cost: float = Field(examples=[240.0])
    margin_pct: float = Field(examples=[22.0])
    unit_price_with_margin: float = Field(
        examples=[292.8],
        description="Unit price after applying margin percentage"
    )
    line_total: float = Field(
        examples=[35136.0],
        description="Total for this line item (unit_price_with_margin × qty)"
    )


class QuotationResponse(BaseModel):
    """Response model containing the complete quotation with calculated pricing and email draft."""
    
    client: ClientInfo
    currency: str = Field(examples=["SAR"])
    line_items: list[LineItemResult]
    subtotal: float = Field(
        examples=[39646.0],
        description="Sum of all line totals (same as grand_total)"
    )
    grand_total: float = Field(
        examples=[39646.0],
        description="Total amount for the quotation"
    )
    delivery_terms: str = Field(examples=["DAP Dammam, 4 weeks"])
    notes: str = Field(examples=["Client asked for spec compliance with Tarsheed."])
    email_draft: str = Field(
        examples=[
            "Dear Gulf Engineering Co.,\n\nThank you for your interest in our products. Please find below the quotation details:\n\nTotal Amount: 39646.0 SAR\nDelivery Terms: DAP Dammam, 4 weeks\n\nSpecial Notes: Client asked for spec compliance with Tarsheed.\n\nWe look forward to serving you.\n\nBest regards"
        ],
        description="AI-generated email draft in the client's preferred language"
    )
