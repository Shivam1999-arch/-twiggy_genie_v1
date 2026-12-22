# mcp_server/server.py - Twiggy MCP Server
# Streamable HTTP at /mcp, Bearer per user
# MCP -> calls Commerce API (backend/app.py) via HTTP, so auth + guardrails stay in ONE place
# Run: python server.py  (runs on port 8001)
import os, json
import requests
from mcp.server.fastmcp import FastMCP

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
mcp = FastMCP("twiggy")

def headers(token: str):
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

def call(method, path, token, body=None):
    url = f"{BACKEND_URL}{path}"
    r = requests.request(method, url, headers=headers(token), json=body, timeout=10)
    try:
        return r.json()
    except:
        return {"success": False, "error": f"Backend error {r.status_code}: {r.text[:200]}"}

@mcp.tool()
def search_restaurants(token: str, cuisine: str = "", city: str = "", max_price: float | None = None, max_eta: int | None = None, veg: bool | None = None) -> dict:
    """Search restaurants. Filter by cuisine, city, max_price, max_eta (minutes), veg=True/False. Returns restaurants with eta_min."""
    params = []
    if cuisine: params.append(f"cuisine={cuisine}")
    if city: params.append(f"city={city}")
    if max_price is not None: params.append(f"max_price={max_price}")
    if max_eta is not None: params.append(f"max_eta={max_eta}")
    if veg is not None: params.append(f"veg={str(veg).lower()}")
    qs = "?" + "&".join(params) if params else ""
    res = call("GET", f"/api/restaurants{qs}", token)
    # res is a list
    if isinstance(res, list):
        return {"success": True, "count": len(res), "restaurants": res[:20]}
    return res

@mcp.tool()
def get_menu(token: str, restaurant_id: str) -> dict:
    """Get menu for a restaurant. Returns dishes with veg_type, jain_friendly, spice_level, allergens, price, prep_minutes, eta_min."""
    res = call("GET", f"/api/restaurants/{restaurant_id}/menu", token)
    if isinstance(res, list):
        return {"success": True, "count": len(res), "menu": res}
    return res

@mcp.tool()
def add_to_cart(token: str, dish_id: str, qty: int = 1) -> dict:
    """Add dish to cart. Guardrails in backend will BLOCK if dish violates diet/allergen or restaurant closed. Returns success=False + error if blocked."""
    return call("POST", "/api/cart/add", token, {"dish_id": dish_id, "qty": qty})

@mcp.tool()
def view_cart(token: str) -> dict:
    """View current cart with items and total."""
    return call("GET", "/api/cart", token)

@mcp.tool()
def preview_order(token: str) -> dict:
    """Preview order. Returns confirmation_id + total + items. MUST be called before place_order. Show this to user and wait for YES. If total > 2000, returns NEEDS_BUDGET_CONFIRM - ask user again."""
    return call("POST", "/api/orders/preview", token, {})

@mcp.tool()
def place_order(token: str, confirmation_id: str) -> dict:
    """Place order. REQUIRES valid, unexpired confirmation_id from preview_order. Will FAIL if confirmation_id is invalid, expired, or cart changed after preview."""
    return call("POST", "/api/orders/place", token, {"confirmation_id": confirmation_id})

@mcp.tool()
def track_order(token: str, order_id: str) -> dict:
    """Track order status: PLACED -> ACCEPTED -> PREPARING -> OUT_FOR_DELIVERY -> DELIVERED"""
    return call("GET", f"/api/orders/{order_id}", token)

@mcp.tool()
def cancel_order(token: str, order_id: str) -> dict:
    """Cancel order. Only works if status is PLACED or ACCEPTED."""
    return call("POST", f"/api/orders/{order_id}/cancel", token, {})

if __name__ == "__main__":
    # Streamable HTTP on /mcp, port 8001
    mcp.settings.port = 8001
    mcp.settings.host = "0.0.0.0"
    mcp.run(transport="streamable-http")