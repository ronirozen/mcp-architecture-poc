from fastapi import FastAPI
from adapters import rest_api, mcp_interface

app = FastAPI(title="PizzaCorp Core System")

# 1. Mount the REST Adapter (Port 8001/api/v1/...)
app.include_router(rest_api.router)

# 2. Mount the MCP Adapter (Port 8001/mcp-internal/...)
app.include_router(mcp_interface.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)