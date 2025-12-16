from domain.models import Order

# Mock Database
ORDERS_DB = [
    Order(id=1, year=2023, toppings=["cheese"], total_price=15.0),
    Order(id=2, year=2023, toppings=["pineapple", "ham"], total_price=20.0),
    Order(id=3, year=2022, toppings=["mushroom"], total_price=12.0),
    Order(id=4, year=2023, toppings=["pineapple"], total_price=11.0),
    Order(id=5, year=2024, toppings=["pineapple"], total_price=11.0),
]

def get_orders_core(year: int) -> list[Order]:
    """
    Core business logic. 
    Single Source of Truth (SSOT).
    """
    return [o for o in ORDERS_DB if o.year == year]

def wipe_db_core() -> str:
    """Destructive core action."""
    ORDERS_DB.clear()
    return "Database cleared"