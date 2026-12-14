"""Apify Actor entry point for SEC Form 13F Hedge Fund & Institutional Holdings API."""
from __future__ import annotations

import asyncio
from typing import Any

import httpx
from apify import Actor

from .parser import (
    build_filing_url,
    extract_13f_filings,
    filter_and_sort_holdings,
    is_restatement_amendment,
    parse_13f_infotable_xml,
    pick_efts_cik,
    resolve_known_manager,
    select_infotable_xml_candidates,
)

EFTS_URL = "https://efts.sec.gov/LATEST/search-index"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik10}.json"
ARCHIVE_BASE = "https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{filename}"
HEADERS = {
    "User-Agent": "VImplement/1.0 (victor.berg@vimplement.com)",
    "Accept": "application/json, application/xml, */*",
}
DEFAULT_MANAGERS = [
    "Berkshire Hathaway",
    "Bridgewater Associates",
    "Scion Asset Management",
]
REQUEST_INTERVAL_SECS = 0.14  # <= 7.1 req/sec (strictly <= 8 req/sec, under SEC's 10 req/sec fair-access cap)


class _RatePacer:
    """Spaces SEC EDGAR requests >=0.14s apart (<=7.1 req/sec)."""

    def __init__(self, interval: float = REQUEST_INTERVAL_SECS) -> None:
        self._interval = interval
        self._lock = asyncio.Lock()
        self._next_at = 0.0

    async def wait(self) -> None:
        async with self._lock:
            loop = asyncio.get_running_loop()
            now = loop.time()
            if now < self._next_at:
                await asyncio.sleep(self._next_at - now)
                now = loop.time()
            self._next_at = now + self._interval


async def _sec_get(
    client: httpx.AsyncClient,
    pacer: _RatePacer,
    url: str,
    *,
    params: dict[str, Any] | None = None,
    timeout: float = 25.0,
) -> httpx.Response | None:
    await pacer.wait()
    try:
        r = await client.get(url, params=params, timeout=timeout)
        if r.status_code == 429:
            await asyncio.sleep(1.0)
            await pacer.wait()
            r = await client.get(url, params=params, timeout=timeout)
        if r.status_code != 200:
            return None
        return r
    except Exception as exc:
        Actor.log.warning(f"SEC EDGAR fetch error ({url}): {exc}")
        return None


async def _resolve_manager_cik(
    client: httpx.AsyncClient,
    pacer: _RatePacer,
    query: str,
) -> str | None:
    cik = resolve_known_manager(query)
    if cik:
        return cik

    # Live SEC EDGAR EFTS fallback: try entityName first, then full-text q search.
    for param_key, param_val in (("entityName", query), ("q", f'"{query}"')):
        r = await _sec_get(
            client,
            pacer,
            EFTS_URL,
            params={"forms": "13F-HR", param_key: param_val, "from": 0, "size": 25},
        )
        if r is None:
            continue
        hits = ((r.json().get("hits") or {}).get("hits")) or []
        found = pick_efts_cik(hits, query)
        if found:
            return found
    return None


async def _select_latest_13f_filing(
    client: httpx.AsyncClient,
    pacer: _RatePacer,
    cik10: str,
    submissions: dict[str, Any],
) -> dict[str, str] | None:
    filings_obj = submissions.get("filings") or {}
    candidates = extract_13f_filings(filings_obj.get("recent") or {})

    # High-volume filers (e.g. multi-strategy banks) can push 13F-HR into archive pages.
    if not candidates:
        for file_entry in (filings_obj.get("files") or [])[:3]:
            fname = str(file_entry.get("name") or "").strip()
            if not fname:
                continue
            r = await _sec_get(client, pacer, f"https://data.sec.gov/submissions/{fname}")
            if r is not None:
                candidates = extract_13f_filings(r.json())
                if candidates:
                    break

    if not candidates:
        return None

    latest = candidates[0]
    if latest["form"] == "13F-HR":
        return latest

    # If the latest filing is a 13F-HR/A, check whether it's a full RESTATEMENT or a partial NEW HOLDINGS release.
    same_period_hr = next(
        (c for c in candidates[1:] if c["form"] == "13F-HR" and c["reportDate"] == latest["reportDate"]),
        None,
    )
    if same_period_hr is None:
        return latest

    cik_int = int(cik10)
    acc_nodash = latest["accessionNumber"].replace("-", "")
    prim_url = ARCHIVE_BASE.format(cik_int=cik_int, acc_nodash=acc_nodash, filename="primary_doc.xml")
    prim_resp = await _sec_get(client, pacer, prim_url)
    if prim_resp is not None and is_restatement_amendment(prim_resp.text):
        return latest
    return same_period_hr


async def _fetch_manager_holdings(
    client: httpx.AsyncClient,
    pacer: _RatePacer,
    cik10: str,
    fallback_name: str,
) -> tuple[str, list[dict[str, Any]], int]:
    sub_resp = await _sec_get(client, pacer, SUBMISSIONS_URL.format(cik10=cik10))
    if sub_resp is None:
        Actor.log.warning(f"No SEC submissions JSON found for CIK {cik10} ({fallback_name})")
        return fallback_name, [], 0

    sub_data = sub_resp.json()
    manager_name = str(sub_data.get("name") or fallback_name).strip()
    filing = await _select_latest_13f_filing(client, pacer, cik10, sub_data)
    if filing is None:
        Actor.log.warning(f"No 13F-HR filing found for {manager_name} (CIK {cik10})")
        return manager_name, [], 0

    cik_int = int(cik10)
    acc = filing["accessionNumber"]
    acc_nodash = acc.replace("-", "")
    index_url = ARCHIVE_BASE.format(cik_int=cik_int, acc_nodash=acc_nodash, filename="index.json")
    idx_resp = await _sec_get(client, pacer, index_url)
    if idx_resp is None:
        Actor.log.warning(f"Could not read filing index.json for {manager_name} ({acc})")
        return manager_name, [], 0

    xml_candidates = select_infotable_xml_candidates(idx_resp.json())
    filing_url = build_filing_url(cik10, acc)

    for xml_name in xml_candidates:
        xml_url = ARCHIVE_BASE.format(cik_int=cik_int, acc_nodash=acc_nodash, filename=xml_name)
        xml_resp = await _sec_get(client, pacer, xml_url, timeout=35.0)
        if xml_resp is None:
            continue
        try:
            rows, total_val = parse_13f_infotable_xml(
                xml_resp.text,
                manager_name=manager_name,
                manager_cik=cik10,
                filing_date=filing["filingDate"],
                report_date=filing["reportDate"],
                accession_number=acc,
                filing_url=filing_url,
            )
        except Exception as exc:
            Actor.log.debug(f"XML candidate {xml_name} skipped for {manager_name} ({acc}): {exc}")
            continue
        if rows:
            Actor.log.info(
                f"Parsed {len(rows)} holdings (${total_val:,}) for {manager_name} "
                f"(CIK {cik10}, reportDate={filing['reportDate']}, filingDate={filing['filingDate']})"
            )
            return manager_name, rows, total_val

    Actor.log.warning(f"No <infoTable> holdings XML parsed for {manager_name} ({acc})")
    return manager_name, [], 0


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        raw_managers = inp.get("managers")
        if raw_managers is None:
            managers = list(DEFAULT_MANAGERS)
        else:
            managers = [str(m).strip() for m in raw_managers if str(m).strip()]
            if not managers:
                managers = list(DEFAULT_MANAGERS)

        min_pos_val = max(0, int(inp.get("minPositionValueUsd", 0) or 0))
        issuer_filter = str(inp.get("issuerFilter") or "").strip()
        include_put_call = str(inp.get("includePutCall") or "all").strip().lower()
        if include_put_call not in ("all", "shares_only", "options_only"):
            include_put_call = "all"
        sort_by = str(inp.get("sortBy") or "value_desc").strip().lower()
        if sort_by not in ("value_desc", "shares_desc", "issuer_asc"):
            sort_by = "value_desc"
        max_per_manager = max(1, min(5000, int(inp.get("maxHoldingsPerManager", 50) or 50)))
        max_total = max(1, min(10000, int(inp.get("maxTotalHoldings", 150) or 150)))

        pacer = _RatePacer(REQUEST_INTERVAL_SECS)
        pushed_count = 0
        total_portfolio_usd = 0
        managers_resolved: list[dict[str, Any]] = []
        seen_ciks: set[str] = set()
        budget_exhausted = False

        async with httpx.AsyncClient(headers=HEADERS, timeout=25.0) as client:
            for query in managers:
                if pushed_count >= max_total or budget_exhausted:
                    break
                cik10 = await _resolve_manager_cik(client, pacer, query)
                if not cik10:
                    Actor.log.warning(f"Could not resolve SEC 13F CIK for manager: {query!r}")
                    continue
                if cik10 in seen_ciks:
                    continue
                seen_ciks.add(cik10)

                mgr_name, all_rows, mgr_total_val = await _fetch_manager_holdings(client, pacer, cik10, query)
                if not all_rows:
                    continue

                total_portfolio_usd += mgr_total_val
                matched = filter_and_sort_holdings(
                    all_rows,
                    min_position_value_usd=min_pos_val,
                    issuer_filter=issuer_filter,
                    include_put_call=include_put_call,
                    sort_by=sort_by,
                    max_holdings=max_per_manager,
                )

                emitted_for_mgr = 0
                for row in matched:
                    if pushed_count >= max_total:
                        break
                    await Actor.push_data(row)
                    pushed_count += 1
                    emitted_for_mgr += 1
                    try:
                        charge_res = await Actor.charge("holding", count=1)
                        if getattr(charge_res, "event_charge_limit_reached", False):
                            budget_exhausted = True
                            break
                    except Exception:
                        pass

                managers_resolved.append(
                    {
                        "query": query,
                        "managerName": mgr_name,
                        "managerCik": cik10,
                        "reportDate": all_rows[0]["reportDate"],
                        "filingDate": all_rows[0]["filingDate"],
                        "totalPortfolioValueUsd": mgr_total_val,
                        "totalUniqueHoldings": len(all_rows),
                        "holdingsReturned": emitted_for_mgr,
                    }
                )

        await Actor.set_value(
            "OUTPUT",
            {
                "ok": pushed_count,
                "total": pushed_count,
                "managersRequested": len(managers),
                "managersProcessed": len(managers_resolved),
                "totalPortfolioValueUsd": total_portfolio_usd,
                "managersResolved": managers_resolved,
                "filters": {
                    "minPositionValueUsd": min_pos_val,
                    "issuerFilter": issuer_filter or None,
                    "includePutCall": include_put_call,
                    "sortBy": sort_by,
                    "maxHoldingsPerManager": max_per_manager,
                    "maxTotalHoldings": max_total,
                },
            },
        )
