import inspect
from typing import get_origin, get_args
from fastapi import APIRouter, HTTPException
from domain.logic import get_orders_core, wipe_db_core

# This router is for the AI Infrastructure (MCP Server)
router = APIRouter(prefix="/mcp-internal", tags=["MCP Interface"])

# 1. Map Core Functions to Names
# This mapping decides explicitly what we expose to the AI
EXPOSED_TOOLS = {
    "get_orders": get_orders_core,
    "wipe_db": wipe_db_core
}

def generate_schema(func, name):
    """Auto-generates JSON Schema from Python Type Hints"""
    sig = inspect.signature(func)
    params = {"type": "object", "properties": {}, "required": []}
    
    for param_name, param in sig.parameters.items():
        p_type = "string"
        if param.annotation == int: p_type = "integer"
        
        params["properties"][param_name] = {"type": p_type}
        params["required"].append(param_name)
        
    # Helper for Recursive Type Description
    def describe_type(t):
        # Handle List[...]
        origin = get_origin(t)
        args = get_args(t)
        if origin is list:
            inner = describe_type(args[0])
            return f"list[{inner}]"
            
        # Handle Schema/Pydantic Models (via annotations)
        # We check for __annotations__ to support Pydantic models or standard classes
        if hasattr(t, "__annotations__") and hasattr(t, "__name__") and t.__name__ not in ["int", "str", "bool", "float"]:
            fields = []
            for name, type_hint in t.__annotations__.items():
                # Resolve type name for fields
                type_name = getattr(type_hint, "__name__", str(type_hint))
                # Handle List in fields too (simple version)
                if get_origin(type_hint) is list:
                    inner_args = get_args(type_hint)
                    if inner_args:
                        inner_name = getattr(inner_args[0], "__name__", str(inner_args[0]))
                        type_name = f"list[{inner_name}]"
                
                fields.append(f"{name}: {type_name}")
            # Format as "dict(ModelName){fields}" to indicate it is a dictionary at runtime
            return f"dict({t.__name__}){{{', '.join(fields)}}}"

        # Handle Simple Types
        return getattr(t, "__name__", str(t)).replace("typing.", "")

    # Extract Return Type
    return_type = "any"
    if sig.return_annotation != inspect.Signature.empty:
        return_type = describe_type(sig.return_annotation)

    return {
        "name": name,
        "description": inspect.getdoc(func) or "",
        "parameters": params,
        "return_type": return_type 
    }

@router.get("/manifest")
def get_mcp_manifest():
    """
    Introspection Endpoint.
    The MCP Server calls this to learn what tools are available.
    """
    schemas = []
    for name, func in EXPOSED_TOOLS.items():
        schemas.append(generate_schema(func, name))
    return schemas

@router.post("/execute")
def execute_tool(tool_name: str, args: dict):
    """
    Execution Endpoint.
    The MCP Server calls this to actually run the logic.
    """
    if tool_name not in EXPOSED_TOOLS:
        raise HTTPException(status_code=404, detail="Tool not found")
    
    func = EXPOSED_TOOLS[tool_name]
    try:
        # Calls the SAME core logic as the REST API
        return func(**args)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))