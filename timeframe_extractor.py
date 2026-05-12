from __future__ import annotations

from schemas import SectorStockPriceList

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from statistics import mean, median
from typing import Any,List

from typing import Literal


@dataclass
class StockEvent:
    company_name: str
    sector: str
    start_date: str
    end_date: str
    event_type: str  # "surge" | "decline" | "mixed"
    trading_days: int
    total_return_pct: float
    max_abs_daily_return_pct: float
    severity_score: float
    flagged_dates: list[str]

@dataclass
class SectorEvent:
    start_date: str
    end_date: str
    event_type: Literal["sector-based", "individual", "mixed"]
    sector_direction: Literal["up", "down", "mixed"]
    sector: str
    affected_stocks_count: int
    total_stocks: int
    affected_ratio: float
    direction_agreement: float # [0.5,1] how many of the stock price moved in the same direction
    avg_return_pct: float # average return across all affected stocks, e.g. +5.3%
    median_return_pct: float # median return across all affected stocks, e.g. +9.7%
    strongest_stock: str # the stock with the largest absolute move
    strongest_stock_return_pct: float # actual return from the strongest stock
    confidence_score: float
    companies: list[str]


def _to_date(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value))


def _pct_change(prev_price: float, curr_price: float) -> float:
    if prev_price == 0:
        return 0.0
    return (curr_price - prev_price) / prev_price


def _safe_mean(values: list[float]) -> float:
    return mean(values) if values else 0.0


def _safe_median(values: list[float]) -> float:
    return median(values) if values else 0.0


def _same_or_next_trading_day(prev_date: datetime, curr_date: datetime, max_gap_days: int) -> bool:
    return (curr_date - prev_date).days <= max_gap_days


def extract_timeframes_for_stocks(
    sector_stock_price_list: SectorStockPriceList,
    *,
    lookback_days: int = 20,
    zscore_threshold: float = 2.5,
    min_daily_move_pct: float = 0.08,   # 8%
    multi_day_window: int = 3,
    min_multi_day_move_pct: float = 0.15,  # 15%
    merge_gap_days: int = 3,
    min_event_score: float = 1.0,
) -> list[StockEvent]:
    """
    What it does:
    1) computes daily returns
    2) flags dates using:
       - absolute daily move threshold
       - relative-to-history threshold using rolling std
       - optional multi-day threshold
    3) merges nearby flagged dates into event windows
    4) scores each event
    """
    all_events: list[StockEvent] = []

    for sector_stock_price in sector_stock_price_list.sector_stock_price_list:
        company_name = sector_stock_price.company_name
        sector = sector_stock_price.sector or ""

        points = sorted(
            sector_stock_price.stock_price_list,
            key=lambda x: _to_date(x.date),
        )

        if len(points) < lookback_days + 2:
            continue

        dates = [_to_date(p.date) for p in points]
        prices = [float(p.price) for p in points]
        volumes = [float(getattr(p, "volume", 0) or 0) for p in points]

        daily_returns: list[float] = [0.0]
        for i in range(1, len(prices)):
            daily_returns.append(_pct_change(prices[i - 1], prices[i]))

        flagged: list[dict[str, Any]] = []

        for i in range(lookback_days, len(points)):
            trailing_returns = daily_returns[i - lookback_days:i]
            trailing_abs_returns = [abs(r) for r in trailing_returns]

            if not trailing_returns:
                continue

            avg_abs_return = _safe_mean(trailing_abs_returns)
            if avg_abs_return == 0:
                avg_abs_return = 1e-9

            curr_ret = daily_returns[i]
            abs_curr_ret = abs(curr_ret)

            # Relative-to-volatility rule using mean absolute return
            relative_move = abs_curr_ret / avg_abs_return

            # Fixed daily move rule
            daily_move_trigger = abs_curr_ret >= min_daily_move_pct

            # Relative rule
            relative_trigger = relative_move >= zscore_threshold

            # Multi-day move rule
            multi_day_trigger = False
            multi_day_return = 0.0
            start_idx = max(0, i - multi_day_window + 1)
            if start_idx < i:
                multi_day_return = _pct_change(prices[start_idx], prices[i])
                multi_day_trigger = abs(multi_day_return) >= min_multi_day_move_pct

            # Optional volume confirmation
            volume_spike_ratio = 0.0
            volume_trigger = False
            if any(v > 0 for v in volumes[i - lookback_days:i + 1]):
                trailing_volumes = [v for v in volumes[i - lookback_days:i] if v > 0]
                avg_volume = _safe_mean(trailing_volumes)
                if avg_volume > 0 and volumes[i] > 0:
                    volume_spike_ratio = volumes[i] / avg_volume
                    volume_trigger = volume_spike_ratio >= 2.0

            if daily_move_trigger or relative_trigger or multi_day_trigger:
                flagged.append(
                    {
                        "idx": i,
                        "date": dates[i],
                        "daily_return": curr_ret,
                        "abs_daily_return": abs_curr_ret,
                        "relative_move": relative_move,
                        "multi_day_return": multi_day_return,
                        "volume_spike_ratio": volume_spike_ratio,
                        "volume_trigger": volume_trigger,
                    }
                )

        if not flagged:
            continue

        # Merge nearby flagged dates into event windows
        clusters: list[list[dict[str, Any]]] = []
        current_cluster = [flagged[0]]

        for item in flagged[1:]:
            prev = current_cluster[-1]
            if _same_or_next_trading_day(prev["date"], item["date"], merge_gap_days):
                current_cluster.append(item)
            else:
                clusters.append(current_cluster)
                current_cluster = [item]

        clusters.append(current_cluster)

        # Build events
        for cluster in clusters:
            start_date = cluster[0]["date"]
            end_date = cluster[-1]["date"]

            start_idx = cluster[0]["idx"] - 1 if cluster[0]["idx"] > 0 else cluster[0]["idx"]
            end_idx = cluster[-1]["idx"]

            event_start_price = prices[start_idx]
            event_end_price = prices[end_idx]
            total_return = _pct_change(event_start_price, event_end_price)

            daily_rets = [x["daily_return"] for x in cluster]
            abs_daily_rets = [x["abs_daily_return"] for x in cluster]
            relative_moves = [x["relative_move"] for x in cluster]
            multi_day_moves = [abs(x["multi_day_return"]) for x in cluster]
            volume_ratios = [x["volume_spike_ratio"] for x in cluster if x["volume_spike_ratio"] > 0]

            up_days = sum(1 for r in daily_rets if r > 0)
            down_days = sum(1 for r in daily_rets if r < 0)

            if up_days > 0 and down_days == 0:
                event_type = "surge"
            elif down_days > 0 and up_days == 0:
                event_type = "decline"
            elif total_return > 0:
                event_type = "surge"
            elif total_return < 0:
                event_type = "decline"
            else:
                event_type = "mixed"

            # Severity score
            # weighted combination of:
            # - event total move
            # - biggest daily move
            # - abnormality vs recent history
            # - multi-day persistence
            # - volume confirmation
            score = (
                abs(total_return) * 100 * 0.40
                + max(abs_daily_rets, default=0.0) * 100 * 0.25
                + _safe_median(relative_moves) * 0.20
                + max(multi_day_moves, default=0.0) * 100 * 0.10
                + max(volume_ratios, default=0.0) * 0.05
            )

            if score < min_event_score:
                continue

            all_events.append(
                StockEvent(
                    company_name=company_name,
                    sector=sector,
                    start_date=start_date.date().isoformat(),
                    end_date=end_date.date().isoformat(),
                    event_type=event_type,
                    trading_days=len(cluster),
                    total_return_pct=round(total_return * 100, 2),
                    max_abs_daily_return_pct=round(max(abs_daily_rets, default=0.0) * 100, 2),
                    severity_score=round(score, 2),
                    flagged_dates=[x["date"].date().isoformat() for x in cluster],
                )
            )

    return all_events

def _parse_date(value: str) -> date:
    return datetime.fromisoformat(value).date()


def _aggregate_sector_label(company_events: list[dict[str, Any]]) -> str:
    """Single sector if all agree; comma-separated sorted unique labels if mixed; '' if unknown."""
    nonempty = [s for s in (ev.get("sector") or "" for ev in company_events) if s]
    if not nonempty:
        return ""
    uniq = sorted(set(nonempty))
    if len(uniq) == 1:
        return uniq[0]
    return ", ".join(uniq)


def classify_sector_events(
    stock_events: list[StockEvent],
    *,
    total_stocks: int,
    max_gap_days: int = 2,
    sector_threshold: float = 0.6,
    individual_threshold: float = 0.25,
    direction_agreement_threshold: float = 0.75,
) -> list[SectorEvent]:
    """
    Input:
        stock_events: list[StockEvent]
            Each StockEvent is expected to have:
            - company_name
            - sector
            - start_date
            - end_date
            - event_type ("surge", "decline", "mixed")
            - total_return_pct
            - severity_score

        total_stocks:
            Number of stocks in the sector universe you analyzed.

    Output:
        list[SectorEvent]
            Unified event table with scores and final classification.
            Each result includes ``sector``: one label if all contributing stock
            events agree, otherwise comma-separated sorted unique labels.
    """

    if not stock_events:
        return []

    # Normalize input into dictionaries for easier handling
    normalized = []
    for ev in stock_events:
        normalized.append(
            {
                "company_name": ev.company_name,
                "sector": ev.sector or "",
                "start_date": _parse_date(ev.start_date),
                "end_date": _parse_date(ev.end_date),
                "event_type": ev.event_type,
                "total_return_pct": float(ev.total_return_pct),
                "severity_score": float(ev.severity_score),
            }
        )

    # Sort by event start date
    normalized.sort(key=lambda x: x["start_date"])

    # Group overlapping / near-overlapping company events into broader windows
    clusters = []
    current_cluster = [normalized[0]]

    for ev in normalized[1:]:
        current_end = max(item["end_date"] for item in current_cluster)
        if (ev["start_date"] - current_end).days <= max_gap_days:
            current_cluster.append(ev)
        else:
            clusters.append(current_cluster)
            current_cluster = [ev]

    clusters.append(current_cluster)

    results: list[SectorEvent] = []

    for cluster in clusters:
        start_date = min(ev["start_date"] for ev in cluster)
        end_date = max(ev["end_date"] for ev in cluster)

        # Keep only strongest event per company inside same cluster
        by_company = {}
        for ev in cluster:
            company = ev["company_name"]
            if company not in by_company or ev["severity_score"] > by_company[company]["severity_score"]:
                by_company[company] = ev

        company_events = list(by_company.values())

        affected_stocks_count = len(company_events)
        affected_ratio = affected_stocks_count / total_stocks if total_stocks else 0.0

        returns = [ev["total_return_pct"] for ev in company_events]
        companies = [ev["company_name"] for ev in company_events]

        up_count = sum(1 for r in returns if r > 0)
        down_count = sum(1 for r in returns if r < 0)
        nonzero_count = up_count + down_count

        direction_agreement = (
            max(up_count, down_count) / nonzero_count if nonzero_count > 0 else 0.0
        )

        if direction_agreement < 0.85:
            sector_direction = "mixed"
        elif up_count > down_count:
            sector_direction = "up"
        else:
            sector_direction = "down"

        avg_return_pct = mean(returns) if returns else 0.0
        median_return_pct = median(returns) if returns else 0.0

        strongest = max(company_events, key=lambda x: abs(x["total_return_pct"]))
        strongest_stock = strongest["company_name"]
        strongest_stock_return_pct = strongest["total_return_pct"]

        avg_severity = mean(ev["severity_score"] for ev in company_events) if company_events else 0.0

        # Simple confidence score in [0, 1]-ish range, then clamp
        confidence_score = (
            0.45 * affected_ratio
            + 0.35 * direction_agreement
            + 0.20 * min(avg_severity / 10.0, 1.0)
        )
        confidence_score = max(0.0, min(confidence_score, 1.0))

        # Final label
        if (
            affected_ratio >= sector_threshold
            and direction_agreement >= direction_agreement_threshold
        ):
            event_type = "sector-based"
        elif affected_ratio <= individual_threshold and affected_stocks_count <= 2:
            event_type = "individual"
        else:
            event_type = "mixed"

        sector_label = _aggregate_sector_label(company_events)

        results.append(
            SectorEvent(
                start_date=start_date.isoformat(),
                end_date=end_date.isoformat(),
                event_type=event_type,
                sector_direction=sector_direction,
                sector=sector_label,
                affected_stocks_count=affected_stocks_count,
                total_stocks=total_stocks,
                affected_ratio=round(affected_ratio, 3),
                direction_agreement=round(direction_agreement, 3),
                avg_return_pct=round(avg_return_pct, 2),
                median_return_pct=round(median_return_pct, 2),
                strongest_stock=strongest_stock,
                strongest_stock_return_pct=round(strongest_stock_return_pct, 2),
                confidence_score=round(confidence_score, 3),
                companies=companies,
            )
        )

    return results


def filter_sector_based_events(events: list[SectorEvent]) -> list[SectorEvent]:
    """Select sector events for downstream search prompts.

    Include **all** ``sector-based`` events, sorted by ``confidence_score``
    descending. When the input has at least four events but fewer than four
    sector-based, add the highest-confidence non-sector events until there are
    at least four. When the input has fewer than four events total, return all
    of them (sector-based first, then others, by confidence).
    """
    if not events:
        return []

    by_conf = lambda e: e.confidence_score

    sector_based = sorted(
        [e for e in events if e.event_type == "sector-based"],
        key=by_conf,
        reverse=True,
    )
    others = sorted(
        [e for e in events if e.event_type != "sector-based"],
        key=by_conf,
        reverse=True,
    )

    if len(events) < 4:
        return sector_based + others

    out = list(sector_based)
    min_want = 4
    if len(out) >= min_want:
        return out

    need = min_want - len(out)
    out.extend(others[:need])
    return out

def main():
    print("")

if __name__ == "__main__":
    main()