"""Unit tests for email generator implementations."""
import pytest
from app.integrations.mock_generator import MockEmailGenerator
from app.models import ClientInfo, LineItemResult


class TestMockEmailGenerator:
    """Test suite for MockEmailGenerator class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = MockEmailGenerator()
    
    @pytest.mark.asyncio
    async def test_generate_english_email(self):
        """Test English email generation."""
        client = ClientInfo(name="Test Client", contact="test@example.com", lang="en")
        line_items = [
            LineItemResult(
                sku="TEST-001",
                qty=10,
                unit_cost=100.0,
                margin_pct=20.0,
                unit_price_with_margin=120.0,
                line_total=1200.0
            )
        ]
        
        email = await self.generator.generate_draft(
            client=client,
            line_items=line_items,
            grand_total=1200.0,
            currency="USD",
            delivery_terms="FOB Test Location",
            notes="Test notes"
        )
        
        assert "Dear Test Client" in email
        assert "1200.00 USD" in email
        assert "FOB Test Location" in email
        assert "Test notes" in email
        assert "Best regards" in email
    
    @pytest.mark.asyncio
    async def test_generate_arabic_email(self):
        """Test Arabic email generation."""
        client = ClientInfo(name="شركة الاختبار", contact="test@example.com", lang="ar")
        line_items = [
            LineItemResult(
                sku="TEST-001",
                qty=10,
                unit_cost=100.0,
                margin_pct=20.0,
                unit_price_with_margin=120.0,
                line_total=1200.0
            )
        ]
        
        email = await self.generator.generate_draft(
            client=client,
            line_items=line_items,
            grand_total=1200.0,
            currency="SAR",
            delivery_terms="DAP Riyadh",
            notes="ملاحظات الاختبار"
        )
        
        assert "عزيزي شركة الاختبار" in email
        assert "1200.00 SAR" in email
        assert "DAP Riyadh" in email
        assert "ملاحظات الاختبار" in email
        assert "مع أطيب التحيات" in email
    
    @pytest.mark.asyncio
    async def test_generate_email_without_notes(self):
        """Test email generation without additional notes."""
        client = ClientInfo(name="Test Client", contact="test@example.com", lang="en")
        line_items = [
            LineItemResult(
                sku="TEST-001",
                qty=10,
                unit_cost=100.0,
                margin_pct=20.0,
                unit_price_with_margin=120.0,
                line_total=1200.0
            )
        ]
        
        email = await self.generator.generate_draft(
            client=client,
            line_items=line_items,
            grand_total=1200.0,
            currency="USD",
            delivery_terms="FOB Test Location",
            notes=""
        )
        
        assert "Dear Test Client" in email
        assert "1200.00 USD" in email
        assert "Additional Notes" not in email
    
    @pytest.mark.asyncio
    async def test_generate_email_with_large_total(self):
        """Test email generation with large monetary values."""
        client = ClientInfo(name="Big Client", contact="big@example.com", lang="en")
        line_items = [
            LineItemResult(
                sku="BULK-001",
                qty=1000,
                unit_cost=500.0,
                margin_pct=25.0,
                unit_price_with_margin=625.0,
                line_total=625000.0
            )
        ]
        
        email = await self.generator.generate_draft(
            client=client,
            line_items=line_items,
            grand_total=625000.0,
            currency="SAR",
            delivery_terms="DAP Jeddah",
            notes=""
        )
        
        assert "625000.00 SAR" in email
        assert "Dear Big Client" in email
    
    @pytest.mark.asyncio
    async def test_email_structure_completeness(self):
        """Test that generated email has all required sections."""
        client = ClientInfo(name="Test Client", contact="test@example.com", lang="en")
        line_items = [
            LineItemResult(
                sku="TEST-001",
                qty=10,
                unit_cost=100.0,
                margin_pct=20.0,
                unit_price_with_margin=120.0,
                line_total=1200.0
            )
        ]
        
        email = await self.generator.generate_draft(
            client=client,
            line_items=line_items,
            grand_total=1200.0,
            currency="USD",
            delivery_terms="FOB Test Location",
            notes="Important client"
        )
        
        # Check for key sections
        assert len(email) > 100  # Email should be substantial
        assert email.count("\n") >= 5  # Multiple lines
        assert "Dear" in email or "عزيزي" in email  # Greeting
        assert "Total Amount" in email or "المبلغ الإجمالي" in email  # Total section
        assert "Delivery Terms" in email or "شروط التسليم" in email  # Delivery section
