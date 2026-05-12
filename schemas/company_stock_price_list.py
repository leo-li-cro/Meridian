from pydantic import BaseModel, Field

from .stock_price import StockPrice


class CompanyStockPriceList(BaseModel):
    company_name: str
    ticker: str
    sector: str | None = None
    stock_price_list: list[StockPrice] = Field(description="A list of stock prices for a company")
