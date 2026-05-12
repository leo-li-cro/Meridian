from pydantic import BaseModel, Field

from .company_stock_price_list import CompanyStockPriceList


class SectorStockPriceList(BaseModel):
    sector_stock_price_list: list[CompanyStockPriceList] = Field(
        description="A list of company stock price lists for a sector"
    )
