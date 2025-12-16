from pydantic import BaseModel
from typing import List

class Order(BaseModel):
    id: int
    year: int
    toppings: List[str]
    total_price: float