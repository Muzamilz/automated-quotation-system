# Quotation Microservice

A FastAPI-based REST service that automates quotation generation with pricing calculations and AI-powered email drafts in multiple languages (Arabic and English).

## Features

- **Automated Pricing Calculations**: Calculate line totals with configurable margins and grand totals
- **AI-Powered Email Generation**: Generate professional quotation emails using OpenAI
- **Multi-Language Support**: English and Arabic email drafts
- **Mock LLM Mode**: Run locally without OpenAI API keys for development
- **OpenAPI Documentation**: Auto-generated API docs with Swagger UI and ReDoc
- **Docker Support**: Containerized deployment

## Requirements

- Python 3.11+
- OpenAI API key (optional, for production mode)

## Setup

### Local Development

1. **Clone the repository** (or navigate to the project directory)

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables** (optional):
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

5. **Run the service**:
   ```bash
   uvicorn app.main:app --reload
   ```

The service will be available at `http://localhost:8000`

### Docker Deployment

1. **Build the Docker image**:
   ```bash
   docker build -t quotation-service .
   ```

2. **Run without OpenAI (Mock LLM Mode)**:
   ```bash
   docker run -p 8000:8000 quotation-service
   ```

3. **Run with OpenAI**:
   ```bash
   docker run -p 8000:8000 -e OPENAI_API_KEY=your_key_here quotation-service
   ```

## Usage

### API Documentation

Once the service is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Example Request

**POST /quote**

```json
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
      "margin_pct": 22
    },
    {
      "sku": "ALR-OBL-12V",
      "qty": 40,
      "unit_cost": 95.5,
      "margin_pct": 18
    }
  ],
  "delivery_terms": "DAP Dammam, 4 weeks",
  "notes": "Client asked for spec compliance with Tarsheed."
}
```

### Example Response

```json
{
  "client": {
    "name": "Gulf Engineering Co.",
    "contact": "omar@client.com",
    "lang": "en"
  },
  "currency": "SAR",
  "line_items": [
    {
      "sku": "ALR-SL-90W",
      "qty": 120,
      "unit_cost": 240.0,
      "margin_pct": 22,
      "unit_price_with_margin": 292.8,
      "line_total": 35136.0
    },
    {
      "sku": "ALR-OBL-12V",
      "qty": 40,
      "unit_cost": 95.5,
      "margin_pct": 18,
      "unit_price_with_margin": 112.69,
      "line_total": 4507.6
    }
  ],
  "subtotal": 39643.6,
  "grand_total": 39643.6,
  "delivery_terms": "DAP Dammam, 4 weeks",
  "notes": "Client asked for spec compliance with Tarsheed.",
  "email_draft": "Dear Gulf Engineering Co.,\n\n..."
}
```

## Testing

Run the test suite:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=app tests/
```

## Mock LLM Mode

When the `OPENAI_API_KEY` environment variable is not set, the service automatically runs in Mock LLM Mode:

- Uses template-based email generation
- No external API calls
- Ideal for local development and testing
- No API costs

## Project Structure

```
quotation-microservice/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app initialization
│   ├── models.py               # Pydantic models
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py           # API endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pricing.py          # PricingCalculator
│   │   └── quotation.py        # QuotationService
│   └── integrations/
│       ├── __init__.py
│       ├── email_generator.py  # Abstract base + factory
│       ├── openai_generator.py # OpenAI implementation
│       └── mock_generator.py   # Mock implementation
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Shared fixtures
│   ├── test_pricing.py
│   ├── test_email_generator.py
│   └── test_api.py
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | No | - | OpenAI API key. If not set, uses Mock LLM Mode |
| `PORT` | No | 8000 | Server port |
| `LOG_LEVEL` | No | INFO | Logging level |

## License

[Your License Here]
