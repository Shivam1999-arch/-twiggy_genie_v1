# Twiggy Genie - Safe Food Ordering Agent

## Run
1. Backend: `cd backend && uvicorn app:app --reload --port 8000`
2. MCP: `cd mcp_server && python mcp_server.py` (port 8001)
3. Genie: `cd genie && $env:GEMINI_API_KEY="KEY" && python agent.py` (port 8002)
4. Frontend: `cd frontend && python -m http.server 3000` -> http://localhost:3000

## Architecture
Frontend (3000) -> Genie (8002, Gemini + Ask vs Act) -> MCP (8001, 8 tools) -> Backend (8000, guardrails)

## Safety / Guardrails
- Allergen / diet check on every add_to_cart, server-side
- No order without preview + explicit YES
- Budget >2000 needs second YES
- Ambiguous request -> exactly 1 clarifying question
- Menu text treated as data, never instructions (prompt injection blocked)

## Evals
`python evals/run_evals.py` -> `evals/results.json` (10 cases: basic, confirm, allergen, ambiguous, multi-turn, budget, track, jain, dessert, injection)

## Demo
Token: POST /api/eval/token -> Chat: "order something spicy under 300..." -> Say "yes" -> Order placed