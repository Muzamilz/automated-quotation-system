"""Quotation service orchestrator."""
from app.models import QuotationRequest, QuotationResponse, LineItemResult
from app.services.pricing import PricingCalculator
from app.integrations.email_generator import EmailDraftGenerator


class QuotationService:
    """Service that orchestrates quotation generation process."""
    
    def __init__(self, pricing_calculator: PricingCalculator, email_generator: EmailDraftGenerator):
        """
        Initialize the quotation service with dependencies.
        
        Args:
            pricing_calculator: Calculator for pricing operations
            email_generator: Generator for email drafts
        """
        self.pricing_calculator = pricing_calculator
        self.email_generator = email_generator
    
    async def generate_quotation(self, request: QuotationRequest) -> QuotationResponse:
        """
        Generate a complete quotation with pricing and email draft.
        
        This method orchestrates the entire quotation generation process:
        1. Calculate pricing for all line items
        2. Generate email draft
        3. Assemble complete response
        
        Args:
            request: Quotation request with client info and line items
            
        Returns:
            Complete quotation response with calculated pricing and email draft
        """
        # Calculate all line items using PricingCalculator
        line_item_results = []
        line_totals = []
        
        for item in request.items:
            unit_price_with_margin = self.pricing_calculator.calculate_unit_price_with_margin(
                item.unit_cost, 
                item.margin_pct
            )
            
            line_total = self.pricing_calculator.calculate_line_total(
                item.unit_cost,
                item.margin_pct,
                item.qty
            )
            
            line_item_results.append(LineItemResult(
                sku=item.sku,
                qty=item.qty,
                unit_cost=item.unit_cost,
                margin_pct=item.margin_pct,
                unit_price_with_margin=unit_price_with_margin,
                line_total=line_total
            ))
            
            line_totals.append(line_total)
        
        # Calculate grand total
        grand_total = self.pricing_calculator.calculate_grand_total(line_totals)
        
        # Generate email draft using EmailDraftGenerator
        email_draft = await self.email_generator.generate_draft(
            client=request.client,
            line_items=line_item_results,
            grand_total=grand_total,
            currency=request.currency,
            delivery_terms=request.delivery_terms,
            notes=request.notes
        )
        
        # Assemble and return complete QuotationResponse
        return QuotationResponse(
            client=request.client,
            currency=request.currency,
            line_items=line_item_results,
            subtotal=grand_total,  # In this design, subtotal equals grand_total
            grand_total=grand_total,
            delivery_terms=request.delivery_terms,
            notes=request.notes,
            email_draft=email_draft
        )
