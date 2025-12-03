#!/bin/bash
# Test script for TraderBoy API

echo "Testing TraderBoy API..."
echo ""

# Test health endpoint
echo "1. Health Check:"
curl -s http://localhost:8000/health | python3 -m json.tool
echo ""

# Test models endpoint
echo "2. Models Endpoint:"
curl -s http://localhost:8000/v1/models | python3 -m json.tool
echo ""

# Test chat completions (simulating n8n request)
echo "3. Chat Completions (n8n format):"
curl -s -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "traderboy-v1",
    "messages": [
      {
        "role": "system",
        "content": "You are a crypto market analyst."
      },
      {
        "role": "user",
        "content": "BTC price: 95800 USD\nETH price: 3030 USD\n\nCreate a short market analysis."
      }
    ]
  }' | python3 -m json.tool

echo ""
echo "Tests complete!"
