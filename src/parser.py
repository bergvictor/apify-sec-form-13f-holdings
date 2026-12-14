"""Pure SEC EDGAR Form 13F-HR manager resolution, XML parsing, filtering, and sorting helpers."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any

# Curated map of 45+ live-verified institutional 13F-HR filers (normalized keys -> 10-digit CIK).
KNOWN_MANAGERS: dict[str, str] = {
    "berkshire hathaway": "0001067983",
    "berkshire": "0001067983",
    "warren buffett": "0001067983",
    "bridgewater associates": "0001350694",
    "bridgewater": "0001350694",
    "ray dalio": "0001350694",
    "scion asset management": "0001649339",
    "scion": "0001649339",
    "michael burry": "0001649339",
    "citadel advisors": "0001423053",
    "citadel": "0001423053",
    "ken griffin": "0001423053",
    "renaissance technologies": "0001037389",
    "renaissance": "0001037389",
    "rentec": "0001037389",
    "pershing square capital management": "0001336528",
    "pershing square": "0001336528",
    "bill ackman": "0001336528",
    "appaloosa management": "0001656456",
    "appaloosa": "0001656456",
    "david tepper": "0001656456",
    "tiger global management": "0001167483",
    "tiger global": "0001167483",
    "coatue management": "0001135730",
    "coatue": "0001135730",
    "viking global investors": "0001103804",
    "viking global": "0001103804",
    "baupost group": "0001061768",
    "baupost": "0001061768",
    "seth klarman": "0001061768",
    "third point": "0001040273",
    "dan loeb": "0001040273",
    "point72 asset management": "0001603466",
    "point72": "0001603466",
    "steve cohen": "0001603466",
    "millennium management": "0001273087",
    "millennium": "0001273087",
    "two sigma investments": "0001179392",
    "two sigma": "0001179392",
    "d e shaw": "0001009207",
    "de shaw": "0001009207",
    "soros fund management": "0001029160",
    "soros": "0001029160",
    "duquesne family office": "0001536411",
    "duquesne": "0001536411",
    "druckenmiller": "0001536411",
    "stanley druckenmiller": "0001536411",
    "bill melinda gates foundation": "0001166559",
    "bill and melinda gates foundation": "0001166559",
    "gates foundation": "0001166559",
    "blackrock": "0002012383",
    "vanguard group": "0000102909",
    "vanguard": "0000102909",
    "state street": "0000093751",
    "ark investment management": "0001697748",
    "ark invest": "0001697748",
    "cathie wood": "0001697748",
    "aqr capital management": "0001167557",
    "aqr": "0001167557",
    "elliott investment management": "0001791786",
    "elliott": "0001791786",
    "lone pine capital": "0001061165",
    "lone pine": "0001061165",
    "maverick capital": "0000934639",
    "maverick": "0000934639",
    "greenlight capital": "0001079114",
    "greenlight": "0001079114",
    "david einhorn": "0001079114",
    "icahn enterprises": "0000921669",
    "icahn": "0000921669",
    "carl icahn": "0000921669",
    "altimeter capital management": "0001541617",
    "altimeter": "0001541617",
    "dragoneer investment group": "0001602189",
    "dragoneer": "0001602189",
    "starboard value": "0001517137",
    "starboard": "0001517137",
    "valueact holdings": "0001418814",
    "valueact": "0001418814",
    "trian fund management": "0001345471",
    "trian": "0001345471",
    "parnassus investments": "0000860585",
    "parnassus": "0000860585",
    "jpmorgan chase": "0000019617",
    "jpmorgan": "0000019617",
    "jp morgan": "0000019617",
    "goldman sachs": "0000886982",
    "morgan stanley": "0000895421",
    "fidelity": "0000315066",
    "fmr": "0000315066",
    "tci fund management": "0001647251",
    "tci": "0001647251",
    "chris hohn": "0001647251",
    "himalaya capital": "0001709323",
    "himalaya": "0001709323",
    "li lu": "0001709323",
    "akre capital management": "0001112520",
    "akre": "0001112520",
    "oaktree capital management": "0000949509",
    "oaktree": "0000949509",
    "howard marks": "0000949509",
    "jane street group": "0001595888",
    "jane street": "0001595888",
    "susquehanna international group": "0001446194",
    "susquehanna": "0001446194",
}

_RE_CIK = re.compile(r"^(?:cik)?\s*0*(\d{1,10})$", re.IGNORECASE)
_RE_NON_ALNUM = re.compile(r"[^a-z0-9]+")
_ORG_SUFFIXES = {
    "inc", "llc", "lp", "llp", "ltd", "corp", "corporation", "co", "company",
    "management", "capital", "asset", "associates", "partners", "advisors",
    "advisers", "investments", "investment", "investors", "group", "fund",
    "holdings", "trust", "family", "office", "global", "the", "and",
}

# SEC Release 34-95148 switched Form 13F <value> from thousands to exact USD effective 2023-01-03.
SEC_EXACT_USD_CUTOFF = "2023-01-03"


def _normalize_name(raw: str) -> str:
    return _RE_NON_ALNUM.sub(" ", raw.lower()).strip()


def resolve_known_manager(query: str) -> str | None:
    """Resolve raw CIK or well-known fund name to a 10-digit CIK; returns None to trigger EFTS lookup."""
    raw = str(query or "").strip()
    if not raw:
        return None
    m = _RE_CIK.match(raw)
    if m:
        return m.group(1).zfill(10)

    norm = _normalize_name(raw)
    if not norm:
        return None
    if norm in KNOWN_MANAGERS:
        return KNOWN_MANAGERS[norm]

    core_tokens = [t for t in norm.split() if t not in _ORG_SUFFIXES]
    core = " ".join(core_tokens)
    if core and core in KNOWN_MANAGERS:
        return KNOWN_MANAGERS[core]

    # Longest word-boundary match so e.g. "Berkshire Hathaway Inc" matches "berkshire hathaway"
    # without accidentally matching short acronyms inside unrelated words.
    padded = f" {norm} "
    for key in sorted(KNOWN_MANAGERS, key=len, reverse=True):
        if len(key) >= 4 and f" {key} " in padded:
            return KNOWN_MANAGERS[key]
    return None


def pick_efts_cik(hits: list[dict[str, Any]], query: str) -> str | None:
    """Select the best matching 10-digit 13F filer CIK from SEC EFTS hits."""
    q_tokens = [t for t in _normalize_name(query).split() if len(t) >= 2 and t not in _ORG_SUFFIXES]
    best: tuple[int, str, str] | None = None  # (token_hits, file_date, cik10)

    for hit in hits:
        src = hit.get("_source") or {}
        ciks = [str(c).strip() for c in (src.get("ciks") or []) if str(c).strip().isdigit()]
        if not ciks:
            continue
        cik10 = ciks[0].zfill(10)
        names_norm = " ".join(_normalize_name(str(n)) for n in (src.get("display_names") or []))
        score = sum(1 for tok in q_tokens if tok in names_norm)
        fdate = str(src.get("file_date") or "")
        cand = (score, fdate, cik10)
        if best is None or cand > best:
            best = cand
    return best[2] if best else None


def extract_13f_filings(filing_block: dict[str, Any]) -> list[dict[str, str]]:
    """Extract 13F-HR / 13F-HR/A records from a SEC submissions filing block."""
    forms = filing_block.get("form") or []
    filing_dates = filing_block.get("filingDate") or []
    report_dates = filing_block.get("reportDate") or []
    accessions = filing_block.get("accessionNumber") or []

    out: list[dict[str, str]] = []
    for i, form in enumerate(forms):
        if form not in ("13F-HR", "13F-HR/A"):
            continue
        acc = str(accessions[i]).strip() if i < len(accessions) else ""
        if not acc:
            continue
        out.append(
            {
                "form": str(form),
                "filingDate": str(filing_dates[i]).strip() if i < len(filing_dates) else "",
                "reportDate": str(report_dates[i]).strip() if i < len(report_dates) else "",
                "accessionNumber": acc,
            }
        )
    return out


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def is_restatement_amendment(primary_doc_xml: str) -> bool:
    """Return True if a 13F-HR/A primary_doc.xml restates the entire holdings table (not partial NEW HOLDINGS)."""
    try:
        root = ET.fromstring(primary_doc_xml)
    except ET.ParseError:
        return False
    for el in root.iter():
        lname = _local(el.tag).lower()
        text = (el.text or "").strip().upper()
        if lname == "amendmenttype" and text:
            return "RESTATEMENT" in text
        if lname == "isrestatement" and text:
            return text in {"1", "TRUE", "YES"}
    return False


def select_infotable_xml_candidates(index_payload: dict[str, Any]) -> list[str]:
    """Order XML filenames from SEC filing index.json: largest non-primary_doc XML first, primary_doc.xml last."""
    items = (index_payload.get("directory") or {}).get("item") or []
    non_primary: list[tuple[int, str]] = []
    has_primary = False
    for it in items:
        name = str(it.get("name") or "").strip()
        lower = name.lower()
        if not lower.endswith(".xml"):
            continue
        if lower == "primary_doc.xml":
            has_primary = True
            continue
        try:
            size = int(it.get("size") or 0)
        except (TypeError, ValueError):
            size = 0
        non_primary.append((size, name))

    non_primary.sort(key=lambda pair: pair[0], reverse=True)
    ordered = [name for _, name in non_primary]
    if has_primary:
        ordered.append("primary_doc.xml")
    return ordered


def build_filing_url(cik10: str, accession_number: str) -> str:
    cik_int = int(str(cik10).strip())
    acc = str(accession_number).strip()
    acc_nodash = acc.replace("-", "")
    return f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{acc}-index.htm"


def _int_val(raw: str | None) -> int:
    if not raw:
        return 0
    cleaned = raw.replace(",", "").replace("$", "").strip()
    if not cleaned:
        return 0
    try:
        return int(round(float(cleaned)))
    except ValueError:
        return 0


def _norm_put_call(raw: str | None) -> str | None:
    val = (raw or "").strip().upper()
    if val in ("PUT", "CALL"):
        return val
    return None


def parse_13f_infotable_xml(
    xml_text: str,
    *,
    manager_name: str,
    manager_cik: str,
    filing_date: str | None,
    report_date: str | None,
    accession_number: str,
    filing_url: str,
    aggregate_submanagers: bool = True,
) -> tuple[list[dict[str, Any]], int]:
    """Parse SEC Form 13F informationTable XML (namespaced or plain) into analyst-grade holdings.

    Returns (holdings_with_portfolio_weights, total_portfolio_value_usd).
    """
    root = ET.fromstring(xml_text)
    cik10 = str(manager_cik).strip().zfill(10)
    is_pre_2023 = bool(filing_date and filing_date < SEC_EXACT_USD_CUTOFF)
    value_multiplier = 1000 if is_pre_2023 else 1

    raw_rows: list[dict[str, Any]] = []
    for el in root.iter():
        if _local(el.tag).lower() != "infotable":
            continue
        issuer = ""
        title_class: str | None = None
        cusip: str | None = None
        value_usd = 0
        shares = 0
        shares_type: str | None = None
        put_call: str | None = None
        discretion: str | None = None
        v_sole = 0
        v_shared = 0
        v_none = 0

        for child in el:
            cname = _local(child.tag).lower()
            text = (child.text or "").strip()
            if cname == "nameofissuer":
                issuer = text
            elif cname == "titleofclass":
                title_class = text or None
            elif cname == "cusip":
                cusip = text.upper() or None
            elif cname == "value":
                value_usd = _int_val(text) * value_multiplier
            elif cname == "shrsorprnamt":
                for sub in child:
                    sname = _local(sub.tag).lower()
                    stext = (sub.text or "").strip()
                    if sname == "sshprnamt":
                        shares = _int_val(stext)
                    elif sname == "sshprnamttype":
                        shares_type = stext.upper() or None
            elif cname == "putcall":
                put_call = _norm_put_call(text)
            elif cname == "investmentdiscretion":
                discretion = text.upper() or None
            elif cname == "votingauthority":
                for sub in child:
                    sname = _local(sub.tag).lower()
                    stext = (sub.text or "").strip()
                    if sname == "sole":
                        v_sole = _int_val(stext)
                    elif sname == "shared":
                        v_shared = _int_val(stext)
                    elif sname == "none":
                        v_none = _int_val(stext)

        if not issuer and not cusip:
            continue

        raw_rows.append(
            {
                "managerName": manager_name,
                "managerCik": cik10,
                "filingDate": filing_date or None,
                "reportDate": report_date or None,
                "accessionNumber": accession_number,
                "issuerName": issuer,
                "titleOfClass": title_class,
                "cusip": cusip,
                "valueUsd": value_usd,
                "sharesOrPrincipal": shares,
                "sharesType": shares_type,
                "putCall": put_call,
                "investmentDiscretion": discretion,
                "votingSole": v_sole,
                "votingShared": v_shared,
                "votingNone": v_none,
                "portfolioWeightPct": 0.0,
                "filingUrl": filing_url,
            }
        )

    if aggregate_submanagers and raw_rows:
        grouped: dict[tuple[Any, ...], dict[str, Any]] = {}
        discretions: dict[tuple[Any, ...], list[str]] = {}
        for row in raw_rows:
            if row["cusip"]:
                key: tuple[Any, ...] = (row["cusip"], row["sharesType"], row["putCall"])
            else:
                key = (row["issuerName"].upper(), (row["titleOfClass"] or "").upper(), row["sharesType"], row["putCall"])
            if key not in grouped:
                grouped[key] = dict(row)
                discretions[key] = [row["investmentDiscretion"]] if row["investmentDiscretion"] else []
            else:
                acc = grouped[key]
                acc["valueUsd"] += row["valueUsd"]
                acc["sharesOrPrincipal"] += row["sharesOrPrincipal"]
                acc["votingSole"] += row["votingSole"]
                acc["votingShared"] += row["votingShared"]
                acc["votingNone"] += row["votingNone"]
                disc = row["investmentDiscretion"]
                if disc and disc not in discretions[key]:
                    discretions[key].append(disc)
        rows = []
        for key, acc in grouped.items():
            if discretions[key]:
                acc["investmentDiscretion"] = "/".join(discretions[key])
            rows.append(acc)
    else:
        rows = raw_rows

    total_value_usd = sum(r["valueUsd"] for r in rows)
    if total_value_usd > 0:
        for r in rows:
            r["portfolioWeightPct"] = round((r["valueUsd"] / total_value_usd) * 100.0, 4)

    return rows, total_value_usd


def filter_and_sort_holdings(
    rows: list[dict[str, Any]],
    *,
    min_position_value_usd: int = 0,
    issuer_filter: str = "",
    include_put_call: str = "all",
    sort_by: str = "value_desc",
    max_holdings: int = 50,
) -> list[dict[str, Any]]:
    """Apply value, issuer/CUSIP, option-type filters, sort order, and per-manager cap."""
    needle = issuer_filter.strip().upper()
    mode = include_put_call.strip().lower()

    filtered: list[dict[str, Any]] = []
    for r in rows:
        if min_position_value_usd > 0 and r["valueUsd"] < min_position_value_usd:
            continue
        if needle:
            issuer_u = (r.get("issuerName") or "").upper()
            cusip_u = (r.get("cusip") or "").upper()
            if needle not in issuer_u and needle not in cusip_u:
                continue
        pc = r.get("putCall")
        if mode == "shares_only" and pc is not None:
            continue
        if mode == "options_only" and pc not in ("PUT", "CALL"):
            continue
        filtered.append(r)

    if sort_by == "shares_desc":
        filtered.sort(key=lambda r: (-r["sharesOrPrincipal"], -r["valueUsd"], (r["issuerName"] or "").upper()))
    elif sort_by == "issuer_asc":
        filtered.sort(key=lambda r: ((r["issuerName"] or "").upper(), -r["valueUsd"]))
    else:
        filtered.sort(key=lambda r: (-r["valueUsd"], (r["issuerName"] or "").upper()))

    return filtered[:max_holdings]
