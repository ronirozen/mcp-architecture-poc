from typing import List
from fastapi import APIRouter

from domain.models import Order
from domain.logic import get_orders_core

# This router is for the Human UI (React)
router = APIRouter(prefix="/api/v1", tags=["Frontend API"])

@router.get("/orders", response_model=List[Order])
def get_orders_endpoint(year: int):
    """
    Standard REST Endpoint.
    Used by the Dashboard to show tables/charts.
    """
    # Directly calls the core logic
    return get_orders_core(year)