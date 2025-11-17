"""Pricing calculation service for quotations."""


class PricingCalculator:
    """Stateless service for pricing calculations."""

    @staticmethod
    def calculate_unit_price_with_margin(unit_cost: float, margin_pct: float) -> float:
        """
        Calculate unit price with margin applied.
        
        Formula: unit_cost × (1 + margin_pct / 100)
        
        Args:
            unit_cost: Base cost per unit
            margin_pct: Margin percentage (e.g., 22 for 22%)
            
        Returns:
            Unit price with margin, rounded to 2 decimal places
        """
        unit_price = unit_cost * (1 + margin_pct / 100)
        return round(unit_price, 2)

    @staticmethod
    def calculate_line_total(unit_cost: float, margin_pct: float, qty: int) -> float:
        """
        Calculate line total combining unit price calculation with quantity.
        
        Args:
            unit_cost: Base cost per unit
            margin_pct: Margin percentage
            qty: Quantity
            
        Returns:
            Line total, rounded to 2 decimal places
        """
        unit_price = PricingCalculator.calculate_unit_price_with_margin(unit_cost, margin_pct)
        line_total = unit_price * qty
        return round(line_total, 2)

    @staticmethod
    def calculate_grand_total(line_totals: list[float]) -> float:
        """
        Calculate grand total by summing all line totals.
        
        Args:
            line_totals: List of line total amounts
            
        Returns:
            Grand total, rounded to 2 decimal places
        """
        grand_total = sum(line_totals)
        return round(grand_total, 2)
