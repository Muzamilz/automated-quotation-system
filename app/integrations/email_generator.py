"""Email draft generator abstraction and factory."""
import os
import logging
from abc import ABC, abstractmethod
from app.models import ClientInfo, LineItemResult


logger = logging.getLogger(__name__)


class EmailDraftGenerator(ABC):
    """Abstract base class for email draft generators."""
    
    @abstractmethod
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
        Generate an email draft for a quotation.
        
        Args:
            client: Client information including name, contact, and language
            line_items: List of calculated line items with pricing
            grand_total: Total amount for the quotation
            currency: Currency code (e.g., "SAR", "USD")
            delivery_terms: Delivery terms and conditions
            notes: Additional notes or special instructions
            
        Returns:
            Email draft as a string
        """
        pass


class EmailGeneratorFactory:
    """Factory for creating appropriate email generator based on environment."""
    
    @staticmethod
    def create_email_generator() -> EmailDraftGenerator:
        """
        Create and return an email generator instance.
        
        Returns OpenAIEmailGenerator if OPENAI_API_KEY is set,
        otherwise returns MockEmailGenerator for local development.
        
        Returns:
            EmailDraftGenerator instance
        """
        openai_api_key = os.getenv("OPENAI_API_KEY")
        
        if openai_api_key:
            # Import here to avoid circular dependencies and unnecessary imports
            from app.integrations.openai_generator import OpenAIEmailGenerator
            logger.info("Using OpenAI email generator")
            return OpenAIEmailGenerator()
        else:
            # Import here to avoid circular dependencies and unnecessary imports
            from app.integrations.mock_generator import MockEmailGenerator
            logger.warning("No OpenAI API key found, using mock email generator")
            return MockEmailGenerator()
