"""Unit tests for the PricingCalculator service."""
import pytest
from app.services.pricing import PricingCalculator


class TestPricingCalculator:
    """Test suite for PricingCalculator class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.calculator = PricingCalculator()
    
    # Tests for calculate_unit_price_with_margin
    
    def test_calculate_unit_price_with_zero_margin(self):
        """Test unit price calculation with 0% margin."""
        result = self.calculator.calculate_unit_price_with_margin(100.0, 0.0)
        assert result == 100.0
    
    def test_calculate_unit_price_with_22_percent_margin(self):
        """Test unit price calculation with 22% margin."""
        result = self.calculator.calculate_unit_price_with_margin(240.0, 22.0)
        assert result == 292.8
    
    def test_calculate_unit_price_with_18_percent_margin(self):
        """Test unit price calculation with 18% margin."""
        result = self.calculator.calculate_unit_price_with_margin(95.5, 18.0)
        assert result == 112.69
    
    def test_calculate_unit_price_with_50_percent_margin(self):
        """Test unit price calculation with 50% margin."""
        result = self.calculator.calculate_unit_price_with_margin(100.0, 50.0)
        assert result == 150.0
    
    def test_calculate_unit_price_with_100_percent_margin(self):
        """Test unit price calculation with 100% margin (doubles the price)."""
        result = self.calculator.calculate_unit_price_with_margin(50.0, 100.0)
        assert result == 100.0
    
    def test_calculate_unit_price_decimal_precision(self):
        """Test that unit price is rounded to 2 decimal places."""
        result = self.calculator.calculate_unit_price_with_margin(33.33, 15.0)
        assert result == 38.33
        assert isinstance(result, float)
    
    def test_calculate_unit_price_with_small_cost(self):
        """Test unit price calculation with small unit cost."""
        result = self.calculator.calculate_unit_price_with_margin(0.50, 20.0)
        assert result == 0.60
    
    # Tests for calculate_line_total
    
    def test_calculate_line_total_basic(self):
        """Test line total calculation with basic values."""
        result = self.calculator.calculate_line_total(100.0, 20.0, 10)
        assert result == 1200.0
    
    def test_calculate_line_total_with_22_percent_margin(self):
        """Test line total calculation matching example from requirements."""
        result = self.calculator.calculate_line_total(240.0, 22.0, 120)
        assert result == 35136.0
    
    def test_calculate_line_total_with_18_percent_margin(self):
        """Test line total calculation with 18% margin."""
        result = self.calculator.calculate_line_total(95.5, 18.0, 40)
        assert result == 4507.6
    
    def test_calculate_line_total_single_quantity(self):
        """Test line total with quantity of 1."""
        result = self.calculator.calculate_line_total(100.0, 25.0, 1)
        assert result == 125.0
    
    def test_calculate_line_total_large_quantity(self):
        """Test line total with large quantity."""
        result = self.calculator.calculate_line_total(10.0, 30.0, 1000)
        assert result == 13000.0
    
    def test_calculate_line_total_decimal_precision(self):
        """Test that line total is rounded to 2 decimal places."""
        result = self.calculator.calculate_line_total(33.33, 15.0, 7)
        assert result == 268.31
    
    def test_calculate_line_total_zero_margin(self):
        """Test line total with zero margin."""
        result = self.calculator.calculate_line_total(50.0, 0.0, 5)
        assert result == 250.0
    
    # Tests for calculate_grand_total
    
    def test_calculate_grand_total_single_line(self):
        """Test grand total with a single line item."""
        result = self.calculator.calculate_grand_total([1200.0])
        assert result == 1200.0
    
    def test_calculate_grand_total_multiple_lines(self):
        """Test grand total with multiple line items."""
        result = self.calculator.calculate_grand_total([35136.0, 4507.6])
        assert result == 39643.6
    
    def test_calculate_grand_total_three_lines(self):
        """Test grand total with three line items."""
        result = self.calculator.calculate_grand_total([1000.0, 2500.0, 750.5])
        assert result == 4250.5
    
    def test_calculate_grand_total_empty_list(self):
        """Test grand total with empty list returns 0."""
        result = self.calculator.calculate_grand_total([])
        assert result == 0.0
    
    def test_calculate_grand_total_decimal_precision(self):
        """Test that grand total is rounded to 2 decimal places."""
        result = self.calculator.calculate_grand_total([10.555, 20.444, 30.001])
        assert result == 61.0
    
    def test_calculate_grand_total_large_values(self):
        """Test grand total with large monetary values."""
        result = self.calculator.calculate_grand_total([100000.0, 250000.0, 50000.0])
        assert result == 400000.0
    
    # Integration tests combining multiple calculations
    
    def test_full_pricing_workflow(self):
        """Test complete pricing workflow for a quotation."""
        # Line 1: SKU ALR-SL-90W
        unit_price_1 = self.calculator.calculate_unit_price_with_margin(240.0, 22.0)
        line_total_1 = self.calculator.calculate_line_total(240.0, 22.0, 120)
        
        # Line 2: SKU ALR-OBL-12V
        unit_price_2 = self.calculator.calculate_unit_price_with_margin(95.5, 18.0)
        line_total_2 = self.calculator.calculate_line_total(95.5, 18.0, 40)
        
        # Grand total
        grand_total = self.calculator.calculate_grand_total([line_total_1, line_total_2])
        
        assert unit_price_1 == 292.8
        assert line_total_1 == 35136.0
        assert unit_price_2 == 112.69
        assert line_total_2 == 4507.6
        assert grand_total == 39643.6
    
    def test_pricing_consistency(self):
        """Test that line_total matches unit_price * quantity."""
        unit_cost = 150.0
        margin_pct = 25.0
        qty = 50
        
        unit_price = self.calculator.calculate_unit_price_with_margin(unit_cost, margin_pct)
        line_total = self.calculator.calculate_line_total(unit_cost, margin_pct, qty)
        
        # Verify consistency
        expected_line_total = round(unit_price * qty, 2)
        assert line_total == expected_line_total
