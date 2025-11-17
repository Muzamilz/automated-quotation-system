"""Shared test fixtures for the Quotation Microservice test suite."""
import pytest
from app.models import QuotationRequest, ClientInfo, LineItem


@pytest.fixture
def sample_quotation_request():
    """Sample quotation request with multiple line items."""
    return QuotationRequest(
        client=ClientInfo(
            name="Gulf Engineering Co.",
            contact="omar@client.com",
            lang="en"
        ),
        currency="SAR",
        items=[
            LineItem(
                sku="ALR-SL-90W",
                qty=120,
                unit_cost=240.0,
                margin_pct=22.0
            ),
            LineItem(
                sku="ALR-OBL-12V",
                qty=40,
                unit_cost=95.5,
                margin_pct=18.0
            )
        ],
        delivery_terms="DAP Dammam, 4 weeks",
        notes="Client asked for spec compliance with Tarsheed."
    )


@pytest.fixture
def sample_quotation_request_arabic():
    """Sample quotation request with Arabic language preference."""
    return QuotationRequest(
        client=ClientInfo(
            name="شركة الخليج للهندسة",
            contact="contact@gulfeng.sa",
            lang="ar"
        ),
        currency="AED",
        items=[
            LineItem(
                sku="LED-PANEL-60X60",
                qty=200,
                unit_cost=85.0,
                margin_pct=25.0
            )
        ],
        delivery_terms="FOB Dubai, 3 weeks",
        notes="عميل مهم - يرجى التسليم في الموعد المحدد"
    )


@pytest.fixture
def single_item_request():
    """Simple quotation request with a single line item."""
    return QuotationRequest(
        client=ClientInfo(
            name="Test Client",
            contact="test@example.com",
            lang="en"
        ),
        currency="USD",
        items=[
            LineItem(
                sku="TEST-001",
                qty=10,
                unit_cost=100.0,
                margin_pct=20.0
            )
        ],
        delivery_terms="FOB Test Location",
        notes=""
    )
