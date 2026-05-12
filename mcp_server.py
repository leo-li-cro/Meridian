import json
import os
import requests
from datetime import date, datetime
from pathlib import Path
from typing import Any

from tavily import TavilyClient
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

from schemas import CompanyStockPriceList, StockPrice, SectorStockPriceList, CompanyList

load_dotenv(override=True)
tavily_api_key = os.getenv("TAVILY_API_KEY")
tavily_client = TavilyClient(api_key=tavily_api_key)
twelvedata_api_key = os.getenv("TWELVEDATA_API_KEY")

MAX_RESULTS = 4
MAX_CONTENT_CHARS_PER_RESULT = 14000

_US_STOCKS_JSON = Path(__file__).resolve().parent / "company_data" / "us_stocks.json"


def load_us_stock_symbols() -> list[str]:
    """Load all stock ticker symbols from ``company_data/us_stocks.json`` (``symbol`` field per row)."""
    with _US_STOCKS_JSON.open(encoding="utf-8") as f:
        data: list[dict[str, Any]] = json.load(f)
    return [row["symbol"] for row in data]


mcp = FastMCP("mcp_server")

def get_stock_time_series(symbol):
    url = "https://api.twelvedata.com/time_series"

    params = {
        "symbol": symbol,
        "apikey": twelvedata_api_key,
        "interval": "1day",
        "outputsize": "50"
    }

    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()

    return r.json()

def search_result_to_reduced_json(search_result: dict[str, Any]) -> str:
    """Build a JSON string with query, optional answer, and trimmed result snippets."""
    raw_results = search_result.get("results") or []
    reduced_results = []
    for item in raw_results[:MAX_RESULTS]:
        if not isinstance(item, dict):
            continue
        content = item.get("content") or ""
        if len(content) > MAX_CONTENT_CHARS_PER_RESULT:
            content = content[:MAX_CONTENT_CHARS_PER_RESULT] + "…"
        reduced_results.append(
            {
                "url": item.get("url"),
                "title": item.get("title"),
                "content": content,
            }
        )
    payload: dict[str, Any] = {
        "query": search_result.get("query"),
        "results": reduced_results,
    }
    answer = search_result.get("answer")
    if answer:
        payload["answer"] = answer
    return json.dumps(payload, ensure_ascii=False)


@mcp.tool()
async def get_search_result_for_companies(query: str) -> str:
    """Search the web for current information about publicly traded companies.

    Use this tool to:
    - find candidate companies matching the user's description
    - verify the official company name
    - verify the current stock ticker
    - verify that the company is currently publicly traded in the U.S. market

    Input:
    - `query`: a focused search query string.
      You may rewrite a vague user description into a more precise search query.
      When useful, include terms like:
      - company
      - stock ticker
      - NYSE
      - Nasdaq
      - U.S. listed
      - publicly traded

    Returns:
    A JSON string containing:
    - `query`: the search query used
    - `results`: up to 4 web results, each with:
      - `url`
      - `title`
      - `content` (trimmed)
    - `answer`: an optional short synthesized answer

    Use these snippets to infer company names, tickers, and business fit. Your structured
    output (`CompanyList`) should include `core_business` per company when you synthesize
    the final answer (not as a field on each raw search row).

    Important:
    - This tool does NOT return a validated final company list automatically.
    - Use the returned results only to identify and verify:
      1. company name
      2. stock ticker
      3. current U.S. listing status
      4. business fit with the user's description
    - If any of those are uncertain, exclude the company.
    - Never guess a ticker from partial evidence.
    """
    search_result = tavily_client.search(query=query)
    return search_result_to_reduced_json(search_result)

def _parse_stock_price_row(stock: dict[str, Any]) -> StockPrice | None:
    """Map Twelve Data time_series row (or legacy date/price) to StockPrice."""
    dt_raw = stock.get("datetime") or stock.get("date")
    price_raw = stock.get("close") or stock.get("price")
    if dt_raw is None or price_raw is None:
        return None
    if isinstance(dt_raw, datetime):
        day = dt_raw.date()
    elif isinstance(dt_raw, date):
        day = dt_raw
    elif isinstance(dt_raw, str):
        day = date.fromisoformat(dt_raw[:10])
    else:
        return None
    return StockPrice(date=day, price=float(price_raw))


@mcp.tool()
async def get_stock_time_series_for_companies(companies: CompanyList) -> str:
    """Retrieve historical daily stock price time series for a list of U.S.-listed companies.

    Use this tool to:
    - fetch historical daily stock prices for already-identified companies
    - enrich a verified company list with structured time series data

    Input:
    - `companies`: a CompanyList object containing:
      - `company_list`: list of companies, each with:
        - `name`: official company name
        - `ticker`: verified U.S. stock ticker
        - `core_business`: short description (ignored for price fetch; only `ticker` is used)

    Returns:
    A JSON string that parses into a `SectorStockPriceList` (same shape as Pydantic
    `model_dump_json` / `model_validate_json`):
    - `sector_stock_price_list`: array of `CompanyStockPriceList`, one per input company, each with:
      - `company_name`: string
      - `ticker`: string (U.S. listing symbol)
      - `stock_price_list`: array of daily rows, each with:
        - `date`: ISO date string (YYYY-MM-DD)
        - `price`: number (closing price)

    Important:
    - This tool does NOT discover or validate companies — it only retrieves price data
    - The tool assumes tickers are correct; incorrect tickers will lead to bad or empty data
    - Use this tool only after completing company identification and verification steps
    - If the company list is empty or uncertain, do NOT call this tool
    """
    sector_stock_price_list: list[CompanyStockPriceList] = []

    for company in companies.company_list:
        stock_time_series = get_stock_time_series(company.ticker)
        values = stock_time_series.get("values") or []
        stock_prices: list[StockPrice] = []
        for stock in values:
            row = _parse_stock_price_row(stock if isinstance(stock, dict) else {})
            if row is not None:
                stock_prices.append(row)
        sector_stock_price_list.append(
            CompanyStockPriceList(
                company_name=company.name,
                ticker=company.ticker,
                stock_price_list=stock_prices,
            )
        )

    payload = SectorStockPriceList(sector_stock_price_list=sector_stock_price_list)
    return payload.model_dump_json(ensure_ascii=False)

# TODO implement this
@mcp.tool()
async def get_yahoo_finance_data_for_companies(companies: CompanyList) -> str:
    """Search the web for current information about publicly traded companies.

    Use this tool to:
    - find candidate companies matching the user's description
    - verify the official company name
    - verify the current stock ticker
    - verify that the company is currently publicly traded in the U.S. market

    Input:
    - `query`: a focused search query string.
      You may rewrite a vague user description into a more precise search query.
      When useful, include terms like:
      - company
      - stock ticker
      - NYSE
      - Nasdaq
      - U.S. listed
      - publicly traded

    Returns:
    A JSON string containing:
    - `query`: the search query used
    - `results`: up to 4 web results, each with:
      - `url`
      - `title`
      - `content`
    - `answer`: an optional short synthesized answer

    Important:
    - This tool does NOT return a validated final company list automatically.
    - Use the returned results only to identify and verify:
      1. company name
      2. stock ticker
      3. current U.S. listing status
      4. business fit with the user's description
    - If any of those are uncertain, exclude the company.
    - Never guess a ticker from partial evidence.
    """
    search_result = tavily_client.search(query="")
    return search_result_to_reduced_json(search_result)

@mcp.tool()
async def get_search_result_for_events(query: str) -> str:
    """Search the web for real-world events that could explain significant stock price movements in a specific sector and timeframe.

        Use this tool to:
        - find news, announcements, or events within a given time window
        - find events that happened in the provided sector, they don't have to include the companies listed above
        - verify event dates and relevance to market movements
        - gather supporting sources for each event

        Input:
        - `query`: a focused search query string.
        You may rewrite the provided context into more effective search queries.
        When useful, include:
        - sector name
        - company names
        - specific dates or date ranges
        - keywords like:
            - news
            - announcement
            - funding
            - partnership
            - regulation
            - earnings

        Returns:
        A JSON string containing:
        - `query`: the search query used
        - `results`: up to 4 web results, each with:
        - `url`
        - `title`
        - `content`
        - `answer`: an optional short synthesized answer

        Important:
        - This tool does NOT determine the final cause of stock movement.
        - Use the results to identify candidate events only.
        - Prioritize events that:
        1. occur within or near the given timeframe
        2. impact multiple companies in the sector
        3. align with the direction of price movement (positive or negative)
        - Ignore irrelevant or weakly related news.
        - Do not fabricate events — only use information supported by sources.
    """
    search_result = tavily_client.search(query=query)
    return search_result_to_reduced_json(search_result)

if __name__ == "__main__":
    mcp.run(transport='stdio')
