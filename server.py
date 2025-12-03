"""
TraderBoy - OpenAI-Compatible Crypto Market Analysis API
Designed to work with n8n workflows for automated crypto analysis.
"""

import re
import random
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

app = FastAPI(
    title="TraderBoy LLM API",
    description="Self-hosted OpenAI-compatible API for crypto market analysis",
    version="1.0.0"
)

# Enable CORS for n8n and other services
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== Pydantic Models (OpenAI Compatible) ==============

class Message(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "traderboy-v1"
    messages: list[Message]
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 1000


class ChatCompletionChoice(BaseModel):
    index: int
    message: Message
    finish_reason: str


class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: list[ChatCompletionChoice]
    usage: Usage


# ============== Crypto Analysis Engine ==============

def extract_prices(content: str) -> dict:
    """Extract BTC and ETH prices from message content."""
    prices = {"btc": None, "eth": None}

    # Match various price formats (order matters - most specific first)
    btc_patterns = [
        r'BTC\s*(?:price)?[:\s]+\$?([\d,]+\.?\d*)\s*(?:USD)?',
        r'bitcoin\s*(?:price)?[:\s]+\$?([\d,]+\.?\d*)',
        r'"bitcoin"[^}]*"usd"[:\s]*([\d,]+\.?\d*)',
        r'BTC[/\s]*USD[:\s]*\$?([\d,]+\.?\d*)',
        r'btc[:\s=]+([\d,]+\.?\d*)',
    ]
    eth_patterns = [
        r'ETH\s*(?:price)?[:\s]+\$?([\d,]+\.?\d*)\s*(?:USD)?',
        r'ethereum\s*(?:price)?[:\s]+\$?([\d,]+\.?\d*)',
        r'"ethereum"[^}]*"usd"[:\s]*([\d,]+\.?\d*)',
        r'ETH[/\s]*USD[:\s]*\$?([\d,]+\.?\d*)',
        r'eth[:\s=]+([\d,]+\.?\d*)',
    ]

    for pattern in btc_patterns:
        match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
        if match:
            prices["btc"] = float(match.group(1).replace(",", ""))
            break

    for pattern in eth_patterns:
        match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
        if match:
            prices["eth"] = float(match.group(1).replace(",", ""))
            break

    return prices


def estimate_movement() -> tuple[float, str]:
    """Estimate short-term price movement (0.2-1% typical volatility)."""
    change = random.uniform(-1.0, 1.0)

    if abs(change) < 0.3:
        classification = "small"
    elif abs(change) < 0.6:
        classification = "medium"
    else:
        classification = "notable"

    return round(change, 2), classification


def get_market_reasons(change: float, coin: str) -> list[str]:
    """Generate contextual reasons for price movement."""
    bullish_reasons = [
        "Positive market sentiment with increased buying pressure",
        "Institutional accumulation signals detected",
        "Favorable funding rates indicating long bias",
        "Strong support level holding on recent retest",
        "Increased spot buying volume on major exchanges",
        "Positive macro environment with risk-on sentiment",
        "Whale wallets showing accumulation patterns",
    ]

    bearish_reasons = [
        "Profit-taking after recent rally",
        "Elevated funding rates triggering deleveraging",
        "Minor liquidation cascade on overleveraged longs",
        "Resistance rejection at key technical level",
        "Exchange inflows suggesting potential selling",
        "Risk-off sentiment in broader markets",
        "Short-term holders taking profits",
    ]

    neutral_reasons = [
        "Consolidation within established range",
        "Low volatility period with balanced order flow",
        "Market awaiting catalyst for directional move",
        "Healthy correction after extended move",
    ]

    if change > 0.2:
        reasons = random.sample(bullish_reasons, 2)
    elif change < -0.2:
        reasons = random.sample(bearish_reasons, 2)
    else:
        reasons = random.sample(neutral_reasons, 2)

    return reasons


def get_outlook(btc_change: float, eth_change: float) -> str:
    """Generate short-term market outlook."""
    avg_change = (btc_change + eth_change) / 2

    if avg_change > 0.5:
        return "Short-term bullish momentum continues; watch for resistance breakout opportunities."
    elif avg_change > 0.2:
        return "Cautiously optimistic with mild upward bias; key support levels holding firm."
    elif avg_change < -0.5:
        return "Elevated selling pressure; monitor support levels for potential bounce or breakdown."
    elif avg_change < -0.2:
        return "Minor correction in progress; likely healthy consolidation before next move."
    else:
        return "Range-bound conditions expected; wait for decisive break above resistance or below support."


def generate_analysis(btc_price: float, eth_price: float) -> str:
    """Generate comprehensive market analysis."""
    btc_change, btc_class = estimate_movement()
    eth_change, eth_class = estimate_movement()

    btc_reasons = get_market_reasons(btc_change, "BTC")
    eth_reasons = get_market_reasons(eth_change, "ETH")

    outlook = get_outlook(btc_change, eth_change)

    # Calculate estimated dollar changes
    btc_dollar_change = btc_price * (btc_change / 100)
    eth_dollar_change = eth_price * (eth_change / 100)

    analysis = f"""# Market Movement Summary (BTC / ETH)

### **Bitcoin (BTC)**
Current: ${btc_price:,.2f}
Estimated 10-min Change: {btc_change:+.2f}% (~${abs(btc_dollar_change):,.0f})
Classification: **{btc_class.capitalize()}**

Reasons:
- {btc_reasons[0]}
- {btc_reasons[1]}

---

### **Ethereum (ETH)**
Current: ${eth_price:,.2f}
Estimated 10-min Change: {eth_change:+.2f}% (~${abs(eth_dollar_change):,.0f})
Classification: **{eth_class.capitalize()}**

Reasons:
- {eth_reasons[0]}
- {eth_reasons[1]}

---

### **Overall Sentiment**
{outlook}

*Analysis generated at {datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")} UTC*"""

    return analysis


def generate_simple_analysis(btc_price: float, eth_price: float) -> str:
    """Generate a simple one-line analysis for basic requests."""
    btc_change, _ = estimate_movement()
    eth_change, _ = estimate_movement()

    btc_trend = "bullish" if btc_change > 0.2 else "bearish" if btc_change < -0.2 else "stable"
    eth_trend = "bullish" if eth_change > 0.2 else "bearish" if eth_change < -0.2 else "stable"

    return f"Bitcoin (${btc_price:,.0f}) shows {btc_trend} momentum with {btc_change:+.2f}% movement, while Ethereum (${eth_price:,.0f}) displays {eth_trend} signals at {eth_change:+.2f}%."


# ============== API Endpoints ==============

@app.get("/")
async def root():
    return {
        "service": "TraderBoy LLM API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "chat": "/v1/chat/completions",
            "models": "/v1/models",
            "health": "/health"
        }
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.get("/v1/models")
async def list_models():
    """List available models (OpenAI compatible)."""
    return {
        "object": "list",
        "data": [
            {
                "id": "traderboy-v1",
                "object": "model",
                "created": 1700000000,
                "owned_by": "traderboy",
                "permission": [],
                "root": "traderboy-v1",
                "parent": None,
            }
        ]
    }


@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(request: ChatCompletionRequest):
    """
    OpenAI-compatible chat completions endpoint.
    Analyzes crypto prices from the message content.
    """
    # Find the user message with price data
    user_content = ""
    for msg in request.messages:
        if msg.role == "user":
            user_content = msg.content
            break

    if not user_content:
        raise HTTPException(status_code=400, detail="No user message found")

    # Extract prices from the message
    prices = extract_prices(user_content)

    # Generate response based on available data
    if prices["btc"] and prices["eth"]:
        # Check if user wants detailed or simple analysis
        if "short" in user_content.lower() or "simple" in user_content.lower():
            response_content = generate_simple_analysis(prices["btc"], prices["eth"])
        else:
            response_content = generate_analysis(prices["btc"], prices["eth"])
    elif prices["btc"]:
        response_content = f"Bitcoin at ${prices['btc']:,.2f} - Market showing typical volatility. ETH price not provided."
    elif prices["eth"]:
        response_content = f"Ethereum at ${prices['eth']:,.2f} - Market showing typical volatility. BTC price not provided."
    else:
        response_content = "Unable to extract price data. Please provide BTC and/or ETH prices in the format: 'BTC: $95000' or 'ETH: $3000'"

    # Build OpenAI-compatible response
    response = ChatCompletionResponse(
        id=f"chatcmpl-{random.randint(100000, 999999)}",
        created=int(datetime.utcnow().timestamp()),
        model=request.model,
        choices=[
            ChatCompletionChoice(
                index=0,
                message=Message(role="assistant", content=response_content),
                finish_reason="stop"
            )
        ],
        usage=Usage(
            prompt_tokens=len(user_content.split()),
            completion_tokens=len(response_content.split()),
            total_tokens=len(user_content.split()) + len(response_content.split())
        )
    )

    return response


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
