# mcp_server/test_mcp.py - Test MCP without Inspector
import asyncio, sys
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

TOKEN = "eval_a10633c0-709_080e5bf2"  # get fresh token from /api/eval/token

async def main():
    async with streamablehttp_client("http://localhost:8001/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("Connected to MCP!")
            tools = await session.list_tools()
            print(f"Tools found: {len(tools.tools)}")
            for t in tools.tools:
                print(f" - {t.name}")
            # Test search_restaurants
            res = await session.call_tool("search_restaurants", {"token": TOKEN, "city": "Bengaluru"})
            print("\n--- search_restaurants result ---")
            print(str(res.content[0].text)[:1000])

asyncio.run(main())