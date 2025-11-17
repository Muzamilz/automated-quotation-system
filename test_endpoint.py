"""Quick test to verify the FastAPI endpoint is properly configured."""
import sys
import asyncio
from app.models import QuotationRequest, ClientInfo, LineItem
from app.api.routes import create_quotation


async def test_endpoint():
    """Test the /quote endpoint with sample data."""
    # Create a sample request
    request = QuotationRequest(
        client=ClientInfo(
            name="Test Client",
            contact="test@example.com",
            lang="en"
        ),
        currency="SAR",
        items=[
            LineItem(
                sku="TEST-001",
                qty=10,
                unit_cost=100.0,
                margin_pct=20.0
            )
        ],
        delivery_terms="DAP Test Location",
        notes="Test notes"
    )
    
    try:
        # Call the endpoint function
        response = await create_quotation(request)
        
        # Verify response structure
        assert response.client.name == "Test Client"
        assert response.currency == "SAR"
        assert len(response.line_items) == 1
        assert response.line_items[0].sku == "TEST-001"
        assert response.line_items[0].unit_price_with_margin == 120.0
        assert response.line_items[0].line_total == 1200.0
        assert response.grand_total == 1200.0
        assert response.email_draft is not None
        assert len(response.email_draft) > 0
        
        print("✓ Endpoint test passed!")
        print(f"✓ Generated email draft length: {len(response.email_draft)} characters")
        return True
        
    except Exception as e:
        print(f"✗ Endpoint test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(test_endpoint())
    sys.exit(0 if result else 1)
