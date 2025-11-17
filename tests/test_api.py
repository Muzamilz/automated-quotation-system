"""Integration tests for the Quotation API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


class TestQuotationAPI:
    """Test suite for /quote endpoint."""
    
    def test_root_endpoint(self):
        """Test root endpoint returns service information."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Quotation Microservice"
        assert data["version"] == "1.0.0"
        assert data["docs"] == "/docs"
    
    def test_create_quotation_success(self):
        """Test successful quotation creation with valid data."""
        request_data = {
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
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify client info
        assert data["client"]["name"] == "Gulf Engineering Co."
        assert data["client"]["contact"] == "omar@client.com"
        assert data["client"]["lang"] == "en"
        
        # Verify currency
        assert data["currency"] == "SAR"
        
        # Verify line items
        assert len(data["line_items"]) == 2
        
        # First line item
        assert data["line_items"][0]["sku"] == "ALR-SL-90W"
        assert data["line_items"][0]["qty"] == 120
        assert data["line_items"][0]["unit_cost"] == 240.0
        assert data["line_items"][0]["margin_pct"] == 22.0
        assert data["line_items"][0]["unit_price_with_margin"] == 292.8
        assert data["line_items"][0]["line_total"] == 35136.0
        
        # Second line item
        assert data["line_items"][1]["sku"] == "ALR-OBL-12V"
        assert data["line_items"][1]["qty"] == 40
        assert data["line_items"][1]["unit_cost"] == 95.5
        assert data["line_items"][1]["margin_pct"] == 18.0
        assert data["line_items"][1]["unit_price_with_margin"] == 112.69
        assert data["line_items"][1]["line_total"] == 4507.6
        
        # Verify totals
        assert data["subtotal"] == 39643.6
        assert data["grand_total"] == 39643.6
        
        # Verify other fields
        assert data["delivery_terms"] == "DAP Dammam, 4 weeks"
        assert data["notes"] == "Client asked for spec compliance with Tarsheed."
        
        # Verify email draft exists
        assert "email_draft" in data
        assert len(data["email_draft"]) > 0
        assert isinstance(data["email_draft"], str)
    
    def test_create_quotation_arabic(self):
        """Test quotation creation with Arabic language preference."""
        request_data = {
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
            "notes": "عميل مهم"
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["client"]["lang"] == "ar"
        assert data["currency"] == "AED"
        assert len(data["line_items"]) == 1
        assert data["line_items"][0]["unit_price_with_margin"] == 106.25
        assert data["line_items"][0]["line_total"] == 21250.0
        assert data["grand_total"] == 21250.0
        
        # Email should be in Arabic (mock mode)
        assert "email_draft" in data
        assert len(data["email_draft"]) > 0
    
    def test_create_quotation_single_item(self):
        """Test quotation with a single line item."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "USD",
            "items": [
                {
                    "sku": "TEST-001",
                    "qty": 10,
                    "unit_cost": 100.0,
                    "margin_pct": 20.0
                }
            ],
            "delivery_terms": "FOB Test Location",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["line_items"]) == 1
        assert data["line_items"][0]["unit_price_with_margin"] == 120.0
        assert data["line_items"][0]["line_total"] == 1200.0
        assert data["grand_total"] == 1200.0
    
    # Validation error tests (422 responses)
    
    def test_missing_client_field(self):
        """Test validation error when client field is missing."""
        request_data = {
            "currency": "SAR",
            "items": [
                {"sku": "TEST-001", "qty": 10, "unit_cost": 100.0, "margin_pct": 20.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_email_format(self):
        """Test validation error for invalid email format."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "invalid-email",
                "lang": "en"
            },
            "currency": "USD",
            "items": [
                {"sku": "TEST-001", "qty": 10, "unit_cost": 100.0, "margin_pct": 20.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_quantity_zero(self):
        """Test validation error when quantity is zero."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "USD",
            "items": [
                {"sku": "TEST-001", "qty": 0, "unit_cost": 100.0, "margin_pct": 20.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_quantity_negative(self):
        """Test validation error when quantity is negative."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "USD",
            "items": [
                {"sku": "TEST-001", "qty": -5, "unit_cost": 100.0, "margin_pct": 20.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_unit_cost_zero(self):
        """Test validation error when unit cost is zero."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "USD",
            "items": [
                {"sku": "TEST-001", "qty": 10, "unit_cost": 0.0, "margin_pct": 20.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_margin_negative(self):
        """Test validation error when margin is negative."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "USD",
            "items": [
                {"sku": "TEST-001", "qty": 10, "unit_cost": 100.0, "margin_pct": -5.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_margin_over_100(self):
        """Test validation error when margin exceeds 100%."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "USD",
            "items": [
                {"sku": "TEST-001", "qty": 10, "unit_cost": 100.0, "margin_pct": 150.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_currency_too_short(self):
        """Test validation error when currency code is too short."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "US",
            "items": [
                {"sku": "TEST-001", "qty": 10, "unit_cost": 100.0, "margin_pct": 20.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_currency_too_long(self):
        """Test validation error when currency code is too long."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "USDD",
            "items": [
                {"sku": "TEST-001", "qty": 10, "unit_cost": 100.0, "margin_pct": 20.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_empty_items_list(self):
        """Test validation error when items list is empty."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "en"
            },
            "currency": "USD",
            "items": [],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_language_code(self):
        """Test validation error for invalid language code."""
        request_data = {
            "client": {
                "name": "Test Client",
                "contact": "test@example.com",
                "lang": "fr"  # Only 'en' and 'ar' are allowed
            },
            "currency": "USD",
            "items": [
                {"sku": "TEST-001", "qty": 10, "unit_cost": 100.0, "margin_pct": 20.0}
            ],
            "delivery_terms": "FOB Test",
            "notes": ""
        }
        
        response = client.post("/quote", json=request_data)
        assert response.status_code == 422
    
    def test_openapi_schema_available(self):
        """Test that OpenAPI schema is accessible."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "paths" in schema
        assert "/quote" in schema["paths"]
