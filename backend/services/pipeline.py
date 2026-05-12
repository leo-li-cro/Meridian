from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any, Awaitable, Callable

from dotenv import load_dotenv
from openai import OpenAI

from agents import Agent, Runner, trace
from agents.mcp import MCPServerStdio

from deterministic_filter import dedup_by_title_summary
from schemas import CompanyList, EventSummary, EventSummaryList, SectorStockPriceList
from system_instructions_and_prompts import (
    FIND_COMPANIES_INSTRUCTIONS,
    GET_STOCK_PRICES_INSTRUCTIONS,
    RANKING_EVENTS_INSTRUCTIONS,
    RANKING_EVENTS_INSTRUCTIONS_DEDUP,
    RANKING_EVENTS_PROMPT,
    format_company_event_prompt,
    format_sector_event_prompt,
)
from timeframe_extractor import (
    SectorEvent,
    classify_sector_events,
    extract_timeframes_for_stocks,
    filter_sector_based_events,
)
from yahoo_finance_data import assign_sectors_from_yahoo_finance

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_STOCKS_JSON = PROJECT_ROOT / "company_data" / "us_stocks.json"

load_dotenv(PROJECT_ROOT / ".env", override=True)

SendUpdate = Callable[[str, dict[str, Any]], Awaitable[None]]

MODEL = "gpt-4.1-mini"

openai_api_key = os.getenv("OPENAI_API_KEY")
openai_client = OpenAI(api_key=openai_api_key) if openai_api_key else None


def load_my_local_tickers() -> list[str]:
    with _STOCKS_JSON.open(encoding="utf-8") as f:
        data = json.load(f)
    return [entry["symbol"].upper() for entry in data]


VALID_TICKERS = frozenset(load_my_local_tickers())


def build_find_companies_request(sector: str, notes: str | None) -> str:
    text = f"Find me publicly traded companies in the {sector} sector."
    if notes and str(notes).strip():
        text += f"\n\nAdditional context: {notes.strip()}"
    return text


async def get_valid_company_list(company_list: CompanyList, agent: Agent) -> CompanyList:
    valid_companies = []
    invalid = []

    for c in company_list.company_list:
        if c.ticker.upper() in VALID_TICKERS:
            valid_companies.append(c)
        else:
            invalid.append(c)

    if not invalid:
        company_list.company_list = valid_companies
        return company_list

    correction_prompt = f"""
        Fix the tickers. Replace invalid tickers with valid ones.
        Only use real tickers from this list: {list(VALID_TICKERS)}.

        Return the SAME structure.

        Input:
        {company_list.model_dump_json()}
        """
    result = await Runner.run(agent, correction_prompt)
    corrected_list: CompanyList = result.final_output

    final_valid = [
        c for c in corrected_list.company_list if c.ticker.upper() in VALID_TICKERS
    ]

    corrected_list.company_list = final_valid
    return corrected_list


def mcp_params() -> dict[str, Any]:
    return {
        "command": "uv",
        "args": ["run", "mcp_server.py"],
        "cwd": str(PROJECT_ROOT),
    }


def _confidence_to_score(conf: str) -> float:
    return {"high": 0.92, "medium": 0.78, "low": 0.58}.get(conf, 0.7)


def _ranked_events_for_ui(summaries: list[EventSummary], limit: int = 5) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for i, ev in enumerate(summaries[:limit]):
        url = (ev.url or "").strip()
        out.append(
            {
                "id": f"re-{i + 1}",
                "rank": i + 1,
                "title": ev.event_title,
                "summary": ev.summary,
                "url": url or None,
                "relevance_score": _confidence_to_score(ev.confidence),
                "sources_count": 1 if url else 0,
                "event_date": ev.date,
                "tags": [ev.source] if ev.source else ["Research"],
            }
        )
    return out


def _companies_for_ui(sector_stock_price_list: SectorStockPriceList) -> list[dict[str, Any]]:
    return [
        {
            "id": f"c-{i}",
            "ticker": c.ticker,
            "name": c.company_name,
            "sector": c.sector or "",
            "market_cap_label": "—",
            "change_pct": 0.0,
        }
        for i, c in enumerate(sector_stock_price_list.sector_stock_price_list)
    ]


def _discovered_companies_for_ui(company_list: CompanyList) -> list[dict[str, Any]]:
    """Shape matches API company rows for the frontend (post–ticker validation)."""
    return [
        {
            "id": f"disc-{i}",
            "ticker": c.ticker.upper(),
            "name": c.name,
            "core_business": c.core_business,
            "sector": "—",
            "market_cap_label": "—",
            "change_pct": 0.0,
        }
        for i, c in enumerate(company_list.company_list)
    ]


def _timeframes_for_ui(events: list[SectorEvent]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for i, ev in enumerate(events):
        sig = "high" if ev.confidence_score >= 0.9 else "medium" if ev.confidence_score >= 0.8 else "low"
        out.append(
            {
                "id": f"tf-{i}",
                "company_ticker": ev.companies[0] if ev.companies else "",
                "label": f"{ev.sector} · {ev.event_type}",
                "start_date": ev.start_date,
                "end_date": ev.end_date,
                "significance": sig,
                "summary": (
                    f"Affected {ev.affected_stocks_count}/{ev.total_stocks} stocks · "
                    f"agreement {ev.direction_agreement:.0%}"
                ),
            }
        )
    return out


async def run_pipeline(
    job_id: str,
    analysis_input: dict[str, Any],
    send_update: SendUpdate,
) -> None:
    """Run the full agent + MCP workflow with WebSocket progress updates."""
    try:
        await _run_pipeline_impl(job_id, analysis_input, send_update)
    except Exception as e:
        await send_update(
            job_id,
            {"status": "error", "message": str(e) or e.__class__.__name__},
        )


async def _run_pipeline_impl(
    job_id: str,
    analysis_input: dict[str, Any],
    send_update: SendUpdate,
) -> None:
    sector = str(analysis_input.get("sector", "")).strip()
    if not sector:
        await send_update(job_id, {"status": "error", "message": "sector is required"})
        return

    notes_raw = analysis_input.get("notes")
    notes: str | None = str(notes_raw).strip() if notes_raw is not None else None
    if notes == "":
        notes = None

    if openai_client is None:
        await send_update(
            job_id,
            {"status": "error", "message": "OPENAI_API_KEY is not set"},
        )
        return

    request = build_find_companies_request(sector, notes)

    async with MCPServerStdio(
        params=mcp_params(),
        client_session_timeout_seconds=300,
    ) as mcp_server:
        await send_update(job_id, {"status": "finding_companies"})
        agent = Agent(
            name="company_finder_agent",
            instructions=FIND_COMPANIES_INSTRUCTIONS,
            model=MODEL,
            mcp_servers=[mcp_server],
            output_type=CompanyList,
        )
        with trace("company_finder_agent"):
            result = await Runner.run(agent, request)
        company_list: CompanyList = result.final_output

        await send_update(job_id, {"status": "validating_companies"})
        company_list = await get_valid_company_list(company_list, agent)

        await send_update(
            job_id,
            {
                "status": "companies_discovered",
                "companies": _discovered_companies_for_ui(company_list),
            },
        )
        await send_update(job_id, {"status": "fetching_stock_prices"})
        agent = Agent(
            name="stock_price_agent",
            instructions=GET_STOCK_PRICES_INSTRUCTIONS,
            model=MODEL,
            mcp_servers=[mcp_server],
            output_type=SectorStockPriceList,
        )
        with trace("stock_price_agent"):
            result = await Runner.run(
                agent,
                f"""
                                    Your task:
                                    Use the get_stock_time_series_for_companies tool on the provided CompanyList.
                                    Return json string of SectorStockPriceList structure.

                                    Input CompanyList:
                                    {company_list.model_dump_json(indent=2)}
                                    """,
            )
        sector_stock_price_list: SectorStockPriceList = result.final_output

        await send_update(job_id, {"status": "assigning_sectors"})
        await asyncio.to_thread(assign_sectors_from_yahoo_finance, sector_stock_price_list)

        await send_update(job_id, {"status": "detecting_timeframes"})
        stock_events = await asyncio.to_thread(
            extract_timeframes_for_stocks,
            sector_stock_price_list,
        )
        sector_events = await asyncio.to_thread(
            classify_sector_events,
            stock_events,
            total_stocks=len(sector_stock_price_list.sector_stock_price_list),
        )

        await send_update(job_id, {"status": "filtering_sector_events"})
        filtered_events = await asyncio.to_thread(
            filter_sector_based_events,
            sector_events,
        )

        event_agent = Agent(
            name="sector_event_analyst_agent",
            instructions=(
                "You are a financial analyst. Follow each task message exactly. "
                "When a task asks for web search, you must call the "
                "get_search_result_for_events tool exactly once for that task. "
                "Use only information supported by the tool results. "
                "Do not invent events. "
                "If the task says to exclude company names from the search query, then DO NOT INCLUDE them."
            ),
            model=MODEL,
            mcp_servers=[mcp_server],
            output_type=EventSummaryList,
        )
        all_event_summaries = EventSummaryList(event_summary_list=[])

        await send_update(
            job_id,
            {
                "status": "searching_real_world_events",
                "total_events": len(filtered_events)
            },
        )

        async def _run_company_and_sector_event_agent(i: int, event: SectorEvent) -> EventSummaryList:
            async def _company_run() -> EventSummaryList:
                with trace(f"company_event_analyst_agent_{i+1}_company"):
                    result = await Runner.run(event_agent, format_company_event_prompt(event))
                return result.final_output

            async def _sector_run() -> EventSummaryList:
                with trace(f"sector_event_analyst_agent_{i+1}_sector"):
                    result = await Runner.run(event_agent, format_sector_event_prompt(event))
                return result.final_output

            first, second = await asyncio.gather(_company_run(), _sector_run())
            merged = EventSummaryList(event_summary_list=[])
            merged.event_summary_list.extend(first.event_summary_list)
            merged.event_summary_list.extend(second.event_summary_list)
            return merged
        print("running company and sector event agents in parallel")
        event_summary_lists = await asyncio.gather(
            *(_run_company_and_sector_event_agent(i, p) for i, p in enumerate(filtered_events))
        )
        for event_summary_list in event_summary_lists:
            all_event_summaries.event_summary_list.extend(
                event_summary_list.event_summary_list
            )
        print("company and sector event agents completed")
        print(all_event_summaries.model_dump_json())

        await send_update(job_id, {"status": "ranking_events"})
        all_event_summaries = await asyncio.to_thread(
            dedup_by_title_summary,
            all_event_summaries,
        )

        def _dedup_llm_sync() -> EventSummaryList:
            completion = openai_client.chat.completions.parse(
                model=MODEL,
                messages=[
                    {"role": "system", "content": RANKING_EVENTS_INSTRUCTIONS_DEDUP},
                    {"role": "user", "content": all_event_summaries.model_dump_json()},
                ],
                response_format=EventSummaryList,
            )
            msg = completion.choices[0].message
            if msg.parsed is not None:
                return msg.parsed
            if msg.content:
                return EventSummaryList.model_validate_json(msg.content)
            return all_event_summaries

        all_event_summaries_dedup = await asyncio.to_thread(_dedup_llm_sync)

        ranking_events_prompt = RANKING_EVENTS_PROMPT.substitute(
            event_summary_list_json=all_event_summaries_dedup.model_dump_json()
        )

        def _rank_sync() -> Any:
            return openai_client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": RANKING_EVENTS_INSTRUCTIONS},
                    {"role": "user", "content": ranking_events_prompt},
                ],
            )

        completion = await asyncio.to_thread(_rank_sync)
        ranking_text = completion.choices[0].message.content or ""

        top_summaries = all_event_summaries_dedup.event_summary_list[:5]
        await send_update(
            job_id,
            {
                "status": "done",
                "result": {
                    "sector": sector,
                    "notes": notes,
                    "event_summaries_count": len(all_event_summaries_dedup.event_summary_list),
                    "ranking": ranking_text,
                    "companies": _companies_for_ui(sector_stock_price_list),
                    "timeframes": _timeframes_for_ui(filtered_events),
                    "ranked_events": _ranked_events_for_ui(top_summaries, limit=5),
                },
            },
        )
