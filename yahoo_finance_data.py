"""Helpers for enriching sector data from local fundamentals (Yahoo-style JSONL)."""

from __future__ import annotations

import json
from pathlib import Path

from schemas import SectorStockPriceList

_COMPANY_FUNDAMENTALS_PATH = (
    Path(__file__).resolve().parent / "company_data" / "company_fundamentals.jsonl"
)

_symbol_to_sector: dict[str, str | None] | None = None


def _load_symbol_to_sector() -> dict[str, str | None]:
    global _symbol_to_sector
    if _symbol_to_sector is not None:
        return _symbol_to_sector
    mapping: dict[str, str | None] = {}
    with _COMPANY_FUNDAMENTALS_PATH.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            sym = obj.get("symbol")
            if sym is None:
                continue
            mapping[str(sym).upper()] = obj.get("sector")
    _symbol_to_sector = mapping
    return _symbol_to_sector


def assign_sectors_from_yahoo_finance(sector_stock_prices: SectorStockPriceList) -> None:
    """Set each company's ``sector`` from ``company_data/company_fundamentals.jsonl`` where ``symbol`` matches ``ticker``.

    Walks each ``CompanyStockPriceList`` and each ``StockPrice`` row (per your structure). ``StockPrice`` rows
    have no ticker; the fundamentals row is chosen by the parent ``ticker`` == JSON ``symbol``. Mutates in place.
    """
    by_symbol = _load_symbol_to_sector()
    for company in sector_stock_prices.sector_stock_price_list:
        for _stock_price in company.stock_price_list:
            pass
        key = company.ticker.strip().upper()
        if key in by_symbol:
            company.sector = by_symbol[key]
