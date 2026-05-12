from pydantic import BaseModel
from datetime import date


class StockPrice(BaseModel):
    date: date
    price: float
