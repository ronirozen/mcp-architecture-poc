import os
import httpx
from fastapi import FastAPI, HTTPException

app = FastAPI()
CORE_URL = os.getenv("CORE_API_URL", "http://localhost:8001")

# Cache for schema maintenance (avoid fetching from backend every second)
CACHED_TOOLS_SCHEMA = []

async def refresh_schema():
    """Fetches schemas from backend on startup or on demand"""
    global CACHED_TOOLS_SCHEMA
    async with httpx.AsyncClient() as client:
        try:
            # The magic happens here: MCP learns from the backend what it has to offer
            resp = await client.get(f"{CORE_URL}/mcp-internal/manifest")
            CACHED_TOOLS_SCHEMA = resp.json()
            print(f"[MCP] Loaded {len(CACHED_TOOLS_SCHEMA)} tools from Backend Core")
        except Exception as e:
            print(f"[MCP] Failed to fetch schema from backend: {e}")

@app.on_event("startup")
async def startup_event():
    await refresh_schema()

# --- THE ENDPOINTS ---

@app.get("/mcp/tools")
def list_tools():
    """Exposes to the agent what the backend exposed to it"""
    return CACHED_TOOLS_SCHEMA

@app.post("/mcp/call")
async def call_tool(tool_name: str, args: dict):
    """
    The Gatekeeper Logic lives here!
    """
    print(f"[MCP GATEKEEPER] Intercepting call: {tool_name}")

    # 1. Gatekeeper Policy
    if tool_name == "wipe_db":
        # Security Policy: Block at Gateway Level
        raise HTTPException(status_code=403, detail="Gatekeeper: Action 'wipe_db' requires admin approval.")

    # 2. Forward execution to Backend Core
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{CORE_URL}/mcp-internal/execute",
            params={"tool_name": tool_name},
            json=args
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=resp.status_code, detail=resp.text)
        
        return resp.json()