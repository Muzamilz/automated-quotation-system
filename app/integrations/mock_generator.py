"""Mock email draft generator for local development."""
from app.integrations.email_generator import EmailDraftGenerator
from app.models import ClientInfo, LineItemResult


class MockEmailGenerator(EmailDraftGenerator):
    """Mock implementation of email draft generator using templates."""
    
    async def generate_draft(
        self,
        client: ClientInfo,
        line_items: list[LineItemResult],
        grand_total: float,
        currency: str,
        delivery_terms: str,
        notes: str
    ) -> str:
        """
        Generate a template-based email draft.
        
        Args:
            client: Client information including name, contact, and language
            line_items: List of calculated line items with pricing
            grand_total: Total amount for the quotation
            currency: Currency code (e.g., "SAR", "USD")
            delivery_terms: Delivery terms and conditions
            notes: Additional notes or special instructions
            
        Returns:
            Email draft as a string based on client language
        """
        if client.lang == "ar":
            return self._generate_arabic_email(
                client.name, grand_total, currency, delivery_terms, notes
            )
        else:
            return self._generate_english_email(
                client.name, grand_total, currency, delivery_terms, notes
            )
    
    def _generate_english_email(
        self,
        client_name: str,
        total: float,
        currency: str,
        delivery_terms: str,
        notes: str
    ) -> str:
        """Generate English email template."""
        email = f"""Dear {client_name},

Thank you for your interest in our products. Please find below the quotation details:

Total Amount: {total:.2f} {currency}

Delivery Terms: {delivery_terms}
"""
        
        if notes:
            email += f"\nAdditional Notes: {notes}\n"
        
        email += """
We look forward to working with you. Please feel free to contact us if you have any questions.

Best regards,
Sales Team"""
        
        return email
    
    def _generate_arabic_email(
        self,
        client_name: str,
        total: float,
        currency: str,
        delivery_terms: str,
        notes: str
    ) -> str:
        """Generate Arabic email template with RTL formatting."""
        email = f"""عزيزي {client_name}،

شكراً لاهتمامك بمنتجاتنا. يرجى الاطلاع على تفاصيل عرض السعر أدناه:

المبلغ الإجمالي: {total:.2f} {currency}

شروط التسليم: {delivery_terms}
"""
        
        if notes:
            email += f"\nملاحظات إضافية: {notes}\n"
        
        email += """
نتطلع للعمل معكم. يرجى عدم التردد في الاتصال بنا إذا كان لديك أي أسئلة.

مع أطيب التحيات،
فريق المبيعات"""
        
        return email
