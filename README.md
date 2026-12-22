# SEC Form 13F Hedge Fund & Institutional Holdings API (EDGAR)

[![Watch 55s Live Demo on YouTube](https://img.youtube.com/vi/W5KuH8rVCoE/maxresdefault.jpg)](https://youtu.be/W5KuH8rVCoE)
> **Watch the live walkthrough:** [SEC Form 13F Hedge Fund Holdings API ($6/1k | n8n + MCP Demo)](https://youtu.be/W5KuH8rVCoE)

Fast, zero-proxy **SEC EDGAR Form 13F hedge fund & institutional holdings scraper and API** — pull exact USD equity and PUT/CALL option positions, share counts, CUSIPs, voting authority, and full-portfolio weights (`portfolioWeightPct`) straight from official SEC `13F-HR` XML filings at **`$6 / 1,000` holdings** (`$0.006/holding`, `$0/mo` minimum).

> **Try free & compare before you automate:**
> - **Free Live Browser Checker (zero signup):** [Free SEC Form 13F Hedge Fund Holdings Lookup](https://vimplement-tools.pages.dev/sec-13f-holdings/)
> - **BOFU Comparison, Guide & MIT MCP:** [SEC EDGAR API Alternative (vs SEC-API.io & WhaleWisdom)](https://vimplement-tools.pages.dev/sec-edgar-api-alternative/) · [SEC Form 4 & 13F Insider Whale Tracker Guide](https://vimplement-tools.pages.dev/guides/sec-form-4-13f-insider-whale-tracker/) · [Standalone MIT SEC EDGAR MCP Server](https://github.com/bergvictor/sec-edgar-mcp-server)
> - **Ecosystem & Setup:** [22 Free Tools](https://vimplement-tools.pages.dev) · [22 MIT n8n Workflows](https://vimplement-tools.pages.dev/n8n-templates/) · [22 Live APIs](https://apify.com/vimplement) · [Async Done-For-You 48h Setup (`$299` flat)](https://vimplement-tools.pages.dev/dfy-setup/?preset=sec)

## Why Use This API vs `$49–$299/mo` SEC-API.io, WhaleWisdom & Dataroma

| Feature | This Actor (`vimplement`) | SEC-API.io | WhaleWisdom | Dataroma / Paid APIs |
| --- | --- | --- | --- | --- |
| **Pricing** | **`$6 / 1,000` holdings** (`$0.006/row`, `$0/mo`) | `$49–$299/mo` subscription | `$75–$300+/mo` subscription | Web UI only / `$29–$149/mo` APIs |
| **Data Source** | Official SEC EDGAR `submissions` + `13F-HR` XML | SEC EDGAR | SEC EDGAR | SEC EDGAR (curated subset / API) |
| **Proxies / API Keys** | **None required** | Paid API key required | Paid API key required | Manual scraping / paid API key |
| **Exact USD Accuracy** | **Post-2023 exact USD** + sub-manager consolidation | Raw XML rows (split by sub-manager) | Yes | Summary only / periodic delays |
| **True Portfolio Weight %** | **Computed before filtering** (`portfolioWeightPct`) | DIY | Yes | Web view only / DIY |
| **MCP + n8n Native** | **Yes** (Official MCP Registry + MIT n8n workflows) | Custom HTTP | Custom HTTP | No native MCP |

## 10-Second Claude Code / Cursor MCP Setup

Add this to Claude Desktop, Claude Code, Cursor, VS Code, or Windsurf (or generate multi-Actor configs at **[vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/)**):

```json
{
  "mcpServers": {
    "sec-form-13f": {
      "type": "http",
      "url": "https://mcp.apify.com/?actors=vimplement/sec-form-13f-hedge-fund-holdings-api",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

- **n8n Synchronous Endpoint:** `POST https://api.apify.com/v2/acts/vimplement~sec-form-13f-hedge-fund-holdings-api/run-sync-get-dataset-items`
- **Standalone MIT Local MCP Server:** [github.com/bergvictor/sec-edgar-mcp-server](https://github.com/bergvictor/sec-edgar-mcp-server) — zero-key open-source `stdio` MCP server (`io.github.bergvictor/sec-edgar-mcp-server`) covering SEC Form 13F holdings, Form 4 insider trades, 8-K & Form D.
- **Optional Done-For-You 48h Async SEC Holdings Pipeline (`$299` flat):** [Request an async 13F hedge fund whale alert pipeline wired into Slack, Sheets, Airtable, or n8n](https://vimplement-tools.pages.dev/dfy-setup/?preset=sec) — `$0` retainer, no calls required.

## What This Actor Extracts

Track **Berkshire Hathaway, Bridgewater Associates, Scion Asset Management, Citadel, Renaissance Technologies, Pershing Square, Appaloosa, Tiger Global, Coatue, Viking Global, Baupost, Point72, Millennium, Two Sigma, D.E. Shaw, Duquesne, BlackRock, Vanguard, ARK Invest** (45+ built-in funds), **any 10-digit SEC CIK**, or **any institutional manager name** via live SEC EDGAR full-text lookup.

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

## Quickstart: n8n Automated Alerts

1. Add the **Apify -> Run Actor and Get Dataset Items** node (or `POST https://api.apify.com/v2/acts/vimplement~sec-form-13f-hedge-fund-holdings-api/run-sync-get-dataset-items` with header `Authorization: Bearer YOUR_APIFY_TOKEN`).
2. Pass your fund watchlist (`managers`) and optional `issuerFilter` (e.g. `"NVIDIA"` across top 10 hedge funds) on a quarterly or weekly schedule.
3. Pipe structured JSON rows into Slack, Telegram, Google Sheets, Airtable, Postgres, or your quant pipeline.

---

## Official Global MCP Registry & Interactive Setup Hubs

Connect this Actor alongside all **22 Live APIs** in seconds:

- **Official Global MCP Registry (`v1.22.0`):** [`io.github.bergvictor/vimplement-mcp-toolkit`](https://registry.modelcontextprotocol.io/v0/servers?search=vimplement) — live listing in the official Model Context Protocol Registry.
- **Interactive MCP Config Generator:** [vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/) — 1-click copy configs for Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, and n8n.
- **22 Free MIT n8n Workflows:** [vimplement-tools.pages.dev/n8n-templates/](https://vimplement-tools.pages.dev/n8n-templates/) — 1-click copy or download ready-to-import JSON templates (also on [GitHub](https://github.com/bergvictor/vimplement-mcp-toolkit)).
- **Standalone MIT SEC EDGAR MCP Server:** [github.com/bergvictor/sec-edgar-mcp-server](https://github.com/bergvictor/sec-edgar-mcp-server) — open-source zero-key `stdio` MCP server in the Official Global MCP Registry (`io.github.bergvictor/sec-edgar-mcp-server`).
- **Technical Guide:** [SEC Form 4 & 13F Insider Whale Tracker Guide](https://vimplement-tools.pages.dev/guides/sec-form-4-13f-insider-whale-tracker/) — track quarterly 13F institutional positions alongside real-time Form 4 C-Suite buys.
- **22 Free Live Browser Tools:** [vimplement-tools.pages.dev](https://vimplement-tools.pages.dev) — instant no-signup lookups including our [SEC Form 13F Hedge Fund Holdings Lookup](https://vimplement-tools.pages.dev/sec-13f-holdings/).
- **22 Live Apify APIs:** [apify.com/vimplement](https://apify.com/vimplement) — SEC Form 4 Insider Trades (`$6/1k`), SEC Form D Startup Funding (`$8/1k`), Kalshi & Polymarket (`$4/1k`), US Federal Register (`$5/1k`), USASpending (`$5/1k`), SAM.gov (`$5/1k`), ClinicalTrials.gov (`$4/1k`), OpenFDA (`$4–$5/1k`), and more.
- **Optional Done-For-You 48h Async Pipeline Setup (`$299` flat):** [Request an async quarterly 13F / Form 4 quant alert or n8n workflow setup](https://vimplement-tools.pages.dev/dfy-setup/?preset=sec) — delivered async in 48 hours, fixed price, no calls or retainers.
