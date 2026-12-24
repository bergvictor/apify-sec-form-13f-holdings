# SEC Form 13F Hedge Fund & Institutional Holdings API (EDGAR)

[![Watch 55s Live Demo on YouTube](https://img.youtube.com/vi/W5KuH8rVCoE/maxresdefault.jpg)](https://youtu.be/W5KuH8rVCoE)
> **Watch the live walkthrough:** [SEC Form 13F Hedge Fund Holdings API ($3/1k | n8n + MCP Demo)](https://youtu.be/W5KuH8rVCoE)

Fast, zero-proxy **SEC EDGAR Form 13F hedge fund & institutional holdings scraper and API** — pull exact USD equity and PUT/CALL option positions, share counts, CUSIPs, voting authority, and full-portfolio weights (`portfolioWeightPct`) straight from official SEC `13F-HR` XML filings at **`$3 / 1,000` holdings** (`$0.003/holding` on Free; down to **`$1.80 / 1,000`** on Gold — up to 40% off, `$0.00005` start, `$0/mo` minimum).

> **Try free & compare before you automate:**
> - **Free Live Browser Checker (zero signup):** [Free SEC Form 13F Hedge Fund Holdings Lookup](https://vimplement-tools.pages.dev/sec-13f-holdings/)
> - **Glama-Verified Zero-Auth Remote MCP & `x402` USDC:** [15-Tool Remote MCP (`0` API keys, `v1.24.0`)](https://vimplement-tools.pages.dev/mcp-server/) · [Live `/api/mcp` Endpoint](https://vimplement-tools.pages.dev/api/mcp) · [`x402` Base Mainnet USDC (`$0.005–$0.01/call`)](https://vimplement-tools.pages.dev/x402/) · [OpenAPI 3.0.3](https://vimplement-tools.pages.dev/api/x402/openapi.json)
> - **BOFU Comparison, Guide & MIT MCP:** [SEC EDGAR API Alternative (vs SEC-API.io & WhaleWisdom)](https://vimplement-tools.pages.dev/sec-edgar-api-alternative/) · [SEC Form 4 & 13F Insider Whale Tracker Guide](https://vimplement-tools.pages.dev/guides/sec-form-4-13f-insider-whale-tracker/) · [Standalone MIT SEC EDGAR MCP Server](https://github.com/bergvictor/sec-edgar-mcp-server)
> - **Ecosystem & Done-For-You Builds:** [22 Free Tools](https://vimplement-tools.pages.dev) · [22 MIT n8n Workflows](https://vimplement-tools.pages.dev/n8n-templates/) · [22 Live APIs](https://apify.com/vimplement) · [Done-For-You 48h Automation Packages (`$499–$1,499`)](https://vimplement-tools.pages.dev/automation-packages/) · [Async `$299` SEC Setup](https://vimplement-tools.pages.dev/dfy-setup/?preset=sec)

## Why Use This API vs `$49–$299/mo` SEC-API.io, WhaleWisdom & Dataroma

| Feature | This Actor (`vimplement`) | SEC-API.io | WhaleWisdom | Dataroma / Paid APIs |
| --- | --- | --- | --- | --- |
| **Pricing** | **`$3 / 1,000` holdings** (`$0.003/row`; Gold **`$1.80/1k`**, `$0.00005` start, `$0/mo`) | `$49–$299/mo` subscription | `$75–$300+/mo` subscription | Web UI only / `$29–$149/mo` APIs |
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
- **Glama-Verified Healthy Zero-Auth Remote MCP (`0` API keys):** Prefer instant access without an Apify token? Connect directly to [`https://vimplement-tools.pages.dev/api/mcp`](https://vimplement-tools.pages.dev/api/mcp) (`claude mcp add --transport http vimplement-live https://vimplement-tools.pages.dev/api/mcp` — exposes **`sec_form13f_holdings`** + 14 other live tools, `v1.24.0`).
- **Standalone MIT Local MCP Server:** [github.com/bergvictor/sec-edgar-mcp-server](https://github.com/bergvictor/sec-edgar-mcp-server) — zero-key open-source `stdio` MCP server in the Official Global MCP Registry (`io.github.bergvictor/sec-edgar-mcp-server`) covering SEC Form 13F holdings, Form 4 insider trades, 8-K & Form D.

## Zero-Friction Access: Remote MCP, `x402` Base USDC & Done-For-You Automation

Pick the integration layer that fits your workflow — from zero-auth agent previews to production quant pipelines:

- **Glama-Verified Healthy Zero-Auth Remote MCP (`15` live tools, `v1.24.0`, `0` API keys):** Connect Claude Desktop, Claude Code, Cursor, VS Code, or Windsurf straight to **[`https://vimplement-tools.pages.dev/api/mcp`](https://vimplement-tools.pages.dev/api/mcp)** (Streamable HTTP) to call **`sec_form13f_holdings`** alongside 14 live SEC EDGAR, prediction-market, GovCon, regulatory, and e-commerce tools with zero signup. Generate ready-to-paste client configs at **[vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/)**.
- **`x402` Base Mainnet USDC Pay-Per-Call (`$0.005–$0.01/call`, zero signup):** Autonomous AI agents and quant scripts can call **[`/api/x402/sec-13f`](https://vimplement-tools.pages.dev/x402/)** directly for **`$0.01` USDC/call** (up to `100` live parsed Form 13F institutional holdings per call — zero accounts or API keys). Browse all 15 x402 routes at **[vimplement-tools.pages.dev/x402/](https://vimplement-tools.pages.dev/x402/)** or load the machine-readable **[OpenAPI 3.0.3 spec](https://vimplement-tools.pages.dev/api/x402/openapi.json)**.
- **Done-For-You 48-Hour n8n / MCP Automation Packages (`$499–$1,499`):** Want a production quarterly 13F hedge-fund & Form 4 whale-tracking pipeline wired into n8n, Slack, Telegram, Sheets, or your CRM with error alerting shipped async in 48 hours? View fixed-price packages at **[vimplement-tools.pages.dev/automation-packages/](https://vimplement-tools.pages.dev/automation-packages/)** (`$0` retainer, full workflow ownership), or request a lightweight **[`$299` async single-Actor SEC preset](https://vimplement-tools.pages.dev/dfy-setup/?preset=sec)**.

## What This Actor Extracts

Track **Berkshire Hathaway, Bridgewater Associates, Scion Asset Management, Citadel, Renaissance Technologies, Pershing Square, Appaloosa, Tiger Global, Coatue, Viking Global, Baupost, Point72, Millennium, Two Sigma, D.E. Shaw, Duquesne, BlackRock, Vanguard, ARK Invest** (45+ built-in funds), **any 10-digit SEC CIK**, or **any institutional manager name** via live SEC EDGAR full-text lookup.

- **Zero-Proxy Official SEC EDGAR Pipeline:** Fetches `data.sec.gov/submissions/CIK{cik10}.json`, resolves the latest complete `13F-HR` (or full `RESTATEMENT` `13F-HR/A`, skipping partial `NEW HOLDINGS` releases that omit the rest of the portfolio), locates the information table XML via `index.json`, and handles both namespaced (`ns1:`, default `xmlns`) and plain XML cleanly.
- **Exact USD Valuation & Consolidated Positions:** Respects SEC's exact-dollar 13F reporting format (zero 1000x scaling errors) and consolidates split subsidiary (`otherManager`) entries for the same `(cusip, sharesType, putCall)` so funds like Berkshire Hathaway report one accurate Apple position (`$75.9B`, `24.95%`) instead of 12 fragmented rows.
- **True Full-Portfolio Weights (`portfolioWeightPct`):** Always calculated against each manager's entire 13F portfolio **before** applying `issuerFilter`, `minPositionValueUsd`, `includePutCall`, or `maxHoldingsPerManager`.
- **45+ Built-In Top Funds + Live EDGAR Search + Raw CIKs:** Pass familiar names (`"Berkshire Hathaway"`, `"Michael Burry"`, `"Bill Ackman"`, `"ARK Invest"`), raw CIKs (`"0001067983"`), or any unlisted SEC 13F manager name resolved live via SEC EDGAR EFTS.
- **Flexible Analyst Filters:** Filter by minimum USD value (`minPositionValueUsd`), issuer name or CUSIP (`issuerFilter`), shares vs PUT/CALL options (`includePutCall`), sort order (`value_desc`, `shares_desc`, `issuer_asc`), and per-manager or global limits.

## Transparent Pay-Per-Event Pricing

- **Actor start (`apify-actor-start`):** `$0.00005` per run (per GB memory, min 1 event)
- **Per extracted holding (`holding`):** filtered-out positions are free, with automatic Apify tier discounts up to **40% off**

| Apify Plan Tier | Per Holding (`holding`) | Per 1,000 Holdings | Volume Discount |
| --- | --- | --- | --- |
| **FREE** | `$0.003` | **`$3.00`** | Standard |
| **BRONZE** | `$0.00255` | **`$2.55`** | 15% off |
| **SILVER** | `$0.0021` | **`$2.10`** | 30% off |
| **GOLD / PLATINUM / DIAMOND** | `$0.0018` | **`$1.80`** | **40% off** |

> **Cost example:** Extracting `1,000` parsed SEC Form 13F institutional holdings with exact USD values & portfolio weights costs **`$3.00`** on Free (or **`$1.80`** on Gold) + `$0.00005` start — vs `$49–$299/mo` on SEC-API.io or `$75–$300+/mo` on WhaleWisdom.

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

## Official Global MCP Registry, Remote MCP, `x402` & Automation Hubs

Connect this Actor alongside our **Glama-Verified Healthy Zero-Auth Remote MCP (`15` live tools)**, **`x402` Base Mainnet USDC endpoints**, and all **22 Live APIs** in seconds:

- **Glama-Verified Healthy Zero-Auth Remote MCP (`15` live tools, `0` API keys):** [`https://vimplement-tools.pages.dev/api/mcp`](https://vimplement-tools.pages.dev/api/mcp) (`sec_form13f_holdings` + 14 live tools) & [Interactive MCP Config Generator](https://vimplement-tools.pages.dev/mcp-server/) — 1-click copy configs for Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, and n8n.
- **`x402` Base Mainnet USDC Pay-Per-Call (`$0.005–$0.01/call`):** [vimplement-tools.pages.dev/x402/](https://vimplement-tools.pages.dev/x402/) (`$0.01/call` at `/api/x402/sec-13f`, zero API keys) & [OpenAPI 3.0.3 Spec (`/api/x402/openapi.json`)](https://vimplement-tools.pages.dev/api/x402/openapi.json).
- **Official Global MCP Registry (`v1.24.0`):** [`io.github.bergvictor/vimplement-mcp-toolkit`](https://registry.modelcontextprotocol.io/v0/servers?search=vimplement) — live listing in the official Model Context Protocol Registry.
- **22 Free MIT n8n Workflows:** [vimplement-tools.pages.dev/n8n-templates/](https://vimplement-tools.pages.dev/n8n-templates/) — 1-click copy or download ready-to-import JSON templates (also on [GitHub](https://github.com/bergvictor/vimplement-mcp-toolkit)).
- **Standalone MIT SEC EDGAR MCP Server:** [github.com/bergvictor/sec-edgar-mcp-server](https://github.com/bergvictor/sec-edgar-mcp-server) — open-source zero-key `stdio` MCP server in the Official Global MCP Registry (`io.github.bergvictor/sec-edgar-mcp-server`).
- **Technical Guide & Comparison:** [SEC Form 4 & 13F Insider Whale Tracker Guide](https://vimplement-tools.pages.dev/guides/sec-form-4-13f-insider-whale-tracker/) · [SEC EDGAR API Alternative](https://vimplement-tools.pages.dev/sec-edgar-api-alternative/) — track quarterly 13F institutional positions alongside real-time Form 4 C-Suite buys.
- **22 Free Live Browser Tools:** [vimplement-tools.pages.dev](https://vimplement-tools.pages.dev) — instant no-signup lookups including our [SEC Form 13F Hedge Fund Holdings Lookup](https://vimplement-tools.pages.dev/sec-13f-holdings/).
- **Done-For-You 48h Async Automation Packages (`$499–$1,499`):** [Fixed-price n8n, MCP, Slack & CRM builds](https://vimplement-tools.pages.dev/automation-packages/) — delivered async in 48 hours to 4 days with full ownership (`$0` retainer), plus optional [`$299` async single-Actor SEC setup](https://vimplement-tools.pages.dev/dfy-setup/?preset=sec).

---

### More Fast Zero-Proxy APIs by Victor (`vimplement` — 22 Live APIs)
- **[SEC Form 4 Insider Buying & Selling API](https://apify.com/vimplement/sec-form-4-insider-trading-api)** (`$3.50/1k`) — Real-time CEO/CFO buys & sells, USD values & 10b5-1 flags
- **[SEC Form 8-K Material Events & Cyber Breaches API](https://apify.com/vimplement/sec-form-8k-material-events-api)** (`$3/1k`) — Real-time Item 1.05 cyber breaches, CEO departures & M&A deals
- **[SEC Form D Startup Funding Leads API](https://apify.com/vimplement/sec-form-d-startup-funding-leads-api)** (`$4/1k`) — Private USD rounds, CEOs & direct phones
- **[Kalshi & Polymarket Prediction Markets API](https://apify.com/vimplement/kalshi-polymarket-prediction-markets-api)** (`$2.50/1k`) — Live YES/NO odds, spreads & volume
- **[USASpending.gov Federal Contract Awards API](https://apify.com/vimplement/usaspending-federal-contract-awards-api)** (`$3/1k`) — Prime winners, USD awards & recompete dates
- **[SAM.gov US Federal Contracts API](https://apify.com/vimplement/sam-gov-federal-contracts-api)** (`$3/1k`) — Open US RFPs & `.gov`/`.mil` officer emails
- **[US Federal Register Rules & Executive Orders API](https://apify.com/vimplement/federal-register-rules-executive-orders-api)** (`$2.50/1k`) — Executive Orders, Final Rules & comment deadlines
- **[Browse all 22 Zero-Proxy Apify APIs](https://apify.com/vimplement)** — SEC EDGAR, prediction markets, GovCon, Federal Register, FDA, jobs & docs (`$1–$4/1k`)
