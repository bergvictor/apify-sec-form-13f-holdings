# SEC Form 13F Hedge Fund & Institutional Holdings API (EDGAR)

Fast, zero-proxy **SEC EDGAR Form 13F hedge fund & institutional holdings scraper and API** — pull exact USD equity and PUT/CALL option positions, share counts, CUSIPs, voting authority, and full-portfolio weights (`portfolioWeightPct`) straight from official SEC `13F-HR` XML filings at **`$6 / 1,000` holdings** (`$0.006/holding`, `$0/mo` minimum).

Track **Berkshire Hathaway, Bridgewater Associates, Scion Asset Management, Citadel, Renaissance Technologies, Pershing Square, Appaloosa, Tiger Global, Coatue, Viking Global, Baupost, Point72, Millennium, Two Sigma, D.E. Shaw, Duquesne, BlackRock, Vanguard, ARK Invest** (45+ built-in funds), **any 10-digit SEC CIK**, or **any institutional manager name** via live SEC EDGAR full-text lookup.

---

## Why Use This API vs `$49-$400/mo` 13F Data Feeds

| Feature | This Actor (`vimplement`) | WhaleWisdom Pro | SEC-API.io | Financial Modeling Prep |
| --- | --- | --- | --- | --- |
| **Pricing** | **`$6 / 1,000` holdings** (`$0.006/row`, `$0/mo`) | `$75 - $300+/mo` subscription | `$55 - $299/mo` subscription | `$29 - $149/mo` subscription |
| **Data Source** | Official SEC EDGAR `submissions` + `13F-HR` XML | SEC EDGAR | SEC EDGAR | SEC EDGAR |
| **Proxies / API Keys** | **None required** | Paid API key required | Paid API key required | Paid API key required |
| **Exact USD Accuracy** | **Post-2023 exact USD** + sub-manager consolidation | Yes | Raw XML rows (split by sub-manager) | Periodic delays |
| **True Portfolio Weight %** | **Computed before filtering** (`portfolioWeightPct`) | Yes | DIY | DIY |
| **MCP + n8n Native** | **Yes** (1-click Apify MCP URL + JSON REST API) | Custom HTTP | Custom HTTP | Custom HTTP |

## What This Actor Extracts

- **Zero-Proxy Official SEC EDGAR Pipeline:** Fetches `data.sec.gov/submissions/CIK{cik10}.json`, resolves the latest complete `13F-HR` (or full `RESTATEMENT` `13F-HR/A`, skipping partial `NEW HOLDINGS` releases that omit the rest of the portfolio), locates the information table XML via `index.json`, and handles both namespaced (`ns1:`, default `xmlns`) and plain XML cleanly.
- **Exact USD Valuation & Consolidated Positions:** Respects SEC's exact-dollar 13F reporting format (zero 1000x scaling errors) and consolidates split subsidiary (`otherManager`) entries for the same `(cusip, sharesType, putCall)` so funds like Berkshire Hathaway report one accurate Apple position (`$75.9B`, `24.95%`) instead of 12 fragmented rows.
- **True Full-Portfolio Weights (`portfolioWeightPct`):** Always calculated against each manager's entire 13F portfolio **before** applying `issuerFilter`, `minPositionValueUsd`, `includePutCall`, or `maxHoldingsPerManager`.
- **45+ Built-In Top Funds + Live EDGAR Search + Raw CIKs:** Pass familiar names (`"Berkshire Hathaway"`, `"Michael Burry"`, `"Bill Ackman"`, `"ARK Invest"`), raw CIKs (`"0001067983"`), or any unlisted SEC 13F manager name resolved live via SEC EDGAR EFTS.
- **Flexible Analyst Filters:** Filter by minimum USD value (`minPositionValueUsd`), issuer name or CUSIP (`issuerFilter`), shares vs PUT/CALL options (`includePutCall`), sort order (`value_desc`, `shares_desc`, `issuer_asc`), and per-manager or global limits.

## Transparent Pay-Per-Event Pricing

- **Actor start:** `$0.001`
- **Per extracted holding (`holding`):** `$0.006` (`$6` per `1,000` holdings — filtered-out positions are free).

## Example Input

```json
{
  "managers": [
    "Berkshire Hathaway",
    "Bridgewater Associates",
    "Scion Asset Management"
  ],
  "minPositionValueUsd": 0,
  "issuerFilter": "",
  "includePutCall": "all",
  "sortBy": "value_desc",
  "maxHoldingsPerManager": 50,
  "maxTotalHoldings": 150
}
```

## Example Output Item

```json
{
  "managerName": "BERKSHIRE HATHAWAY INC",
  "managerCik": "0001067983",
  "filingDate": "2026-11-16",
  "reportDate": "2026-09-30",
  "accessionNumber": "0001193125-26-463399",
  "issuerName": "APPLE INC",
  "titleOfClass": "COM",
  "cusip": "037833100",
  "valueUsd": 75901188420,
  "sharesOrPrincipal": 227917808,
  "sharesType": "SH",
  "putCall": null,
  "investmentDiscretion": "DFND",
  "votingSole": 227917808,
  "votingShared": 0,
  "votingNone": 0,
  "portfolioWeightPct": 24.9514,
  "filingUrl": "https://www.sec.gov/Archives/edgar/data/1067983/000119312526463399/0001193125-26-463399-index.htm"
}
```

## Quickstart: Python

```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("vimplement/sec-form-13f-hedge-fund-holdings-api").call(
    run_input={
        "managers": ["Berkshire Hathaway", "Scion Asset Management"],
        "sortBy": "value_desc",
        "maxHoldingsPerManager": 15,
        "maxTotalHoldings": 30,
    }
)
for h in client.dataset(run["defaultDatasetId"]).iterate_items():
    opt = f" [{h['putCall']}]" if h["putCall"] else ""
    print(f"{h['managerName']} | {h['issuerName']}{opt} | ${h['valueUsd']:,} ({h['portfolioWeightPct']:.2f}%)")
```

## Quickstart: n8n & MCP (Claude Desktop, Cursor, Windsurf)

Connect directly to AI agents via Apify's hosted MCP Server:

```text
https://mcp.apify.com/?actors=vimplement/sec-form-13f-hedge-fund-holdings-api
```

**n8n HTTP Request / Apify Node Setup:**
1. Add the **Apify -> Run Actor and Get Dataset Items** node (or `POST https://api.apify.com/v2/acts/vimplement~sec-form-13f-hedge-fund-holdings-api/run-sync-get-dataset-items?token=YOUR_TOKEN`).
2. Pass your fund watchlist (`managers`) and optional `issuerFilter` (e.g. `"NVIDIA"` across top 10 hedge funds) on a quarterly or weekly schedule.
3. Pipe structured JSON rows into Slack, Telegram, Google Sheets, Airtable, Postgres, or your quant pipeline.

---

## Official Global MCP Registry & Interactive Setup Hubs

Connect this Actor alongside all **20 Zero-Proxy Apify APIs** in seconds:

- **Official Global MCP Registry:** [`io.github.bergvictor/vimplement-mcp-toolkit`](https://registry.modelcontextprotocol.io/v0/servers?search=vimplement) — live listing in the official Model Context Protocol Registry.
- **Interactive MCP Config Generator:** [vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/) — 1-click copy configs for Claude Desktop, Cursor, VS Code, Windsurf, and n8n.
- **19 Free Importable n8n Workflows:** [vimplement-tools.pages.dev/n8n-templates/](https://vimplement-tools.pages.dev/n8n-templates/) — 1-click copy or download ready-to-import JSON templates (also on [GitHub](https://github.com/bergvictor/vimplement-mcp-toolkit)).
- **18 Free Live Browser Tools:** [vimplement-tools.pages.dev](https://vimplement-tools.pages.dev) — instant no-signup lookups & checkers right in your browser.
- **20 Zero-Proxy Apify APIs:** [apify.com/vimplement](https://apify.com/vimplement) — SEC Form 4 Insider Trades (`$6/1k`), SEC Form D Startup Funding (`$8/1k`), Kalshi & Polymarket (`$4/1k`), US Federal Register (`$5/1k`), USASpending (`$5/1k`), SAM.gov (`$5/1k`), ClinicalTrials.gov (`$4/1k`), OpenFDA (`$4–$5/1k`), and more.
- **Done-For-You 48h Pipeline Setup (`$299` flat):** [Book a custom quarterly 13F / Form 4 quant alert or n8n workflow](https://www.vimplement.com/en/book?need=weekly-workflow&service=aiAutomation) — live in 48 hours, fixed price, no retainers.
