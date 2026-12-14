import httpx

from src.parser import (
    build_filing_url,
    extract_13f_filings,
    filter_and_sort_holdings,
    is_restatement_amendment,
    parse_13f_infotable_xml,
    pick_efts_cik,
    resolve_known_manager,
    select_infotable_xml_candidates,
)

DEFAULT_NS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<informationTable xmlns="http://www.sec.gov/edgar/document/thirteenf/informationtable">
  <infoTable>
    <nameOfIssuer>APPLE INC</nameOfIssuer>
    <titleOfClass>COM</titleOfClass>
    <cusip>037833100</cusip>
    <value>50000000000</value>
    <shrsOrPrnAmt>
      <sshPrnamt>200000000</sshPrnamt>
      <sshPrnamtType>SH</sshPrnamtType>
    </shrsOrPrnAmt>
    <investmentDiscretion>DFND</investmentDiscretion>
    <otherManager>1</otherManager>
    <votingAuthority>
      <Sole>200000000</Sole>
      <Shared>0</Shared>
      <None>0</None>
    </votingAuthority>
  </infoTable>
  <infoTable>
    <nameOfIssuer>APPLE INC</nameOfIssuer>
    <titleOfClass>COM</titleOfClass>
    <cusip>037833100</cusip>
    <value>25000000000</value>
    <shrsOrPrnAmt>
      <sshPrnamt>100000000</sshPrnamt>
      <sshPrnamtType>SH</sshPrnamtType>
    </shrsOrPrnAmt>
    <investmentDiscretion>SOLE</investmentDiscretion>
    <otherManager>2</otherManager>
    <votingAuthority>
      <Sole>90000000</Sole>
      <Shared>5000000</Shared>
      <None>5000000</None>
    </votingAuthority>
  </infoTable>
  <infoTable>
    <nameOfIssuer>AMERICAN EXPRESS CO</nameOfIssuer>
    <titleOfClass>COM</titleOfClass>
    <cusip>025816109</cusip>
    <value>25000000000</value>
    <shrsOrPrnAmt>
      <sshPrnamt>150000000</sshPrnamt>
      <sshPrnamtType>SH</sshPrnamtType>
    </shrsOrPrnAmt>
    <investmentDiscretion>DFND</investmentDiscretion>
    <votingAuthority>
      <Sole>150000000</Sole>
      <Shared>0</Shared>
      <None>0</None>
    </votingAuthority>
  </infoTable>
</informationTable>
"""

PREFIXED_NS_XML = """<?xml version="1.0" encoding="utf-8"?>
<ns1:informationTable xmlns:ns1="http://www.sec.gov/edgar/document/thirteenf/informationtable">
  <ns1:infoTable>
    <ns1:nameOfIssuer>NVIDIA CORPORATION</ns1:nameOfIssuer>
    <ns1:titleOfClass>COM</ns1:titleOfClass>
    <ns1:cusip>67066G104</ns1:cusip>
    <ns1:value>186580000</ns1:value>
    <ns1:shrsOrPrnAmt>
      <ns1:sshPrnamt>1000000</ns1:sshPrnamt>
      <ns1:sshPrnamtType>SH</ns1:sshPrnamtType>
    </ns1:shrsOrPrnAmt>
    <ns1:putCall>Put</ns1:putCall>
    <ns1:investmentDiscretion>SOLE</ns1:investmentDiscretion>
    <ns1:votingAuthority>
      <ns1:Sole>1000000</ns1:Sole>
      <ns1:Shared>0</ns1:Shared>
      <ns1:None>0</ns1:None>
    </ns1:votingAuthority>
  </ns1:infoTable>
  <ns1:infoTable>
    <ns1:nameOfIssuer>PFIZER INC</ns1:nameOfIssuer>
    <ns1:titleOfClass>COM</ns1:titleOfClass>
    <ns1:cusip>717081103</ns1:cusip>
    <ns1:value>152880000</ns1:value>
    <ns1:shrsOrPrnAmt>
      <ns1:sshPrnamt>6000000</ns1:sshPrnamt>
      <ns1:sshPrnamtType>SH</ns1:sshPrnamtType>
    </ns1:shrsOrPrnAmt>
    <ns1:putCall>Call</ns1:putCall>
    <ns1:investmentDiscretion>SOLE</ns1:investmentDiscretion>
    <ns1:votingAuthority>
      <ns1:Sole>6000000</ns1:Sole>
      <ns1:Shared>0</ns1:Shared>
      <ns1:None>0</ns1:None>
    </ns1:votingAuthority>
  </ns1:infoTable>
  <ns1:infoTable>
    <ns1:nameOfIssuer>MOLINA HEALTHCARE INC</ns1:nameOfIssuer>
    <ns1:titleOfClass>COM</ns1:titleOfClass>
    <ns1:cusip>60855R100</ns1:cusip>
    <ns1:value>23920000</ns1:value>
    <ns1:shrsOrPrnAmt>
      <ns1:sshPrnamt>125000</ns1:sshPrnamt>
      <ns1:sshPrnamtType>SH</ns1:sshPrnamtType>
    </ns1:shrsOrPrnAmt>
    <ns1:investmentDiscretion>SOLE</ns1:investmentDiscretion>
    <ns1:votingAuthority>
      <ns1:Sole>125000</ns1:Sole>
      <ns1:Shared>0</ns1:Shared>
      <ns1:None>0</ns1:None>
    </ns1:votingAuthority>
  </ns1:infoTable>
</ns1:informationTable>
"""

NO_NS_PRE2023_XML = """<?xml version="1.0"?>
<informationTable>
  <infoTable>
    <nameOfIssuer>MICROSOFT CORP</nameOfIssuer>
    <titleOfClass>COM</titleOfClass>
    <cusip>594918104</cusip>
    <value>250000</value>
    <shrsOrPrnAmt>
      <sshPrnamt>1000000</sshPrnamt>
      <sshPrnamtType>SH</sshPrnamtType>
    </shrsOrPrnAmt>
    <investmentDiscretion>SOLE</investmentDiscretion>
    <votingAuthority>
      <Sole>1000000</Sole>
      <Shared>0</Shared>
      <None>0</None>
    </votingAuthority>
  </infoTable>
</informationTable>
"""


def test_manager_resolution_and_efts_picker():
    assert resolve_known_manager("Berkshire Hathaway") == "0001067983"
    assert resolve_known_manager("Berkshire Hathaway Inc.") == "0001067983"
    assert resolve_known_manager("Bridgewater Associates, LP") == "0001350694"
    assert resolve_known_manager("Scion Asset Management") == "0001649339"
    assert resolve_known_manager("D.E. Shaw") == "0001009207"
    assert resolve_known_manager("Bill & Melinda Gates Foundation") == "0001166559"
    assert resolve_known_manager("ARK Invest") == "0001697748"
    assert resolve_known_manager("1067983") == "0001067983"
    assert resolve_known_manager("CIK0001067983") == "0001067983"
    # Word-boundary guard: unrelated firm containing 'ark' should NOT match ARK Invest
    assert resolve_known_manager("Landmark Capital LLC") is None

    hits = [
        {"_source": {"ciks": ["0000009999"], "display_names": ["Other Fund LLC"], "file_date": "2026-11-16"}},
        {"_source": {"ciks": ["0001541617"], "display_names": ["Altimeter Capital Management, LP"], "file_date": "2026-11-14"}},
    ]
    assert pick_efts_cik(hits, "Altimeter Capital") == "0001541617"


def test_default_namespace_aggregation_and_portfolio_weight():
    url = build_filing_url("0001067983", "0001193125-26-463399")
    rows, total = parse_13f_infotable_xml(
        DEFAULT_NS_XML,
        manager_name="BERKSHIRE HATHAWAY INC",
        manager_cik="0001067983",
        filing_date="2026-11-16",
        report_date="2026-09-30",
        accession_number="0001193125-26-463399",
        filing_url=url,
    )
    assert total == 100_000_000_000
    assert len(rows) == 2

    by_cusip = {r["cusip"]: r for r in rows}
    aapl = by_cusip["037833100"]
    assert aapl["valueUsd"] == 75_000_000_000
    assert aapl["sharesOrPrincipal"] == 300_000_000
    assert aapl["votingSole"] == 290_000_000
    assert aapl["votingShared"] == 5_000_000
    assert aapl["votingNone"] == 5_000_000
    assert aapl["investmentDiscretion"] == "DFND/SOLE"
    assert aapl["portfolioWeightPct"] == 75.0
    assert aapl["putCall"] is None

    axp = by_cusip["025816109"]
    assert axp["valueUsd"] == 25_000_000_000
    assert axp["portfolioWeightPct"] == 25.0


def test_prefixed_namespace_put_call_filtering_and_sorting():
    rows, total = parse_13f_infotable_xml(
        PREFIXED_NS_XML,
        manager_name="Scion Asset Management, LLC",
        manager_cik="0001649339",
        filing_date="2025-11-03",
        report_date="2025-09-30",
        accession_number="0001649339-25-000007",
        filing_url=build_filing_url("0001649339", "0001649339-25-000007"),
    )
    assert total == 363_380_000
    assert len(rows) == 3

    # Put/Call filtering preserves full-portfolio weight
    opts = filter_and_sort_holdings(rows, include_put_call="options_only", sort_by="value_desc")
    assert [r["putCall"] for r in opts] == ["PUT", "CALL"]
    assert opts[0]["issuerName"] == "NVIDIA CORPORATION"
    assert round(opts[0]["portfolioWeightPct"], 2) == 51.35

    shares = filter_and_sort_holdings(rows, include_put_call="shares_only")
    assert len(shares) == 1
    assert shares[0]["issuerName"] == "MOLINA HEALTHCARE INC"

    # Issuer & CUSIP substring filtering + minPositionValueUsd
    nvda = filter_and_sort_holdings(rows, issuer_filter="nvidia", min_position_value_usd=100_000_000)
    assert len(nvda) == 1 and nvda[0]["cusip"] == "67066G104"

    by_cusip = filter_and_sort_holdings(rows, issuer_filter="717081103")
    assert len(by_cusip) == 1 and by_cusip[0]["issuerName"] == "PFIZER INC"

    # Sorting modes
    by_shares = filter_and_sort_holdings(rows, sort_by="shares_desc")
    assert [r["issuerName"] for r in by_shares] == ["PFIZER INC", "NVIDIA CORPORATION", "MOLINA HEALTHCARE INC"]

    by_alpha = filter_and_sort_holdings(rows, sort_by="issuer_asc", max_holdings=2)
    assert [r["issuerName"] for r in by_alpha] == ["MOLINA HEALTHCARE INC", "NVIDIA CORPORATION"]


def test_non_namespaced_pre2023_thousands_and_filing_helpers():
    rows, total = parse_13f_infotable_xml(
        NO_NS_PRE2023_XML,
        manager_name="HISTORICAL FUND",
        manager_cik="12345",
        filing_date="2022-11-14",
        report_date="2022-09-30",
        accession_number="0000012345-22-000001",
        filing_url=build_filing_url("0000012345", "0000012345-22-000001"),
    )
    assert total == 250_000_000
    assert rows[0]["valueUsd"] == 250_000_000
    assert rows[0]["managerCik"] == "0000012345"

    assert is_restatement_amendment("<edgarSubmission><amendmentType>RESTATEMENT</amendmentType></edgarSubmission>") is True
    assert is_restatement_amendment("<edgarSubmission><amendmentType>NEW HOLDINGS</amendmentType></edgarSubmission>") is False

    xmls = select_infotable_xml_candidates(
        {
            "directory": {
                "item": [
                    {"name": "primary_doc.xml", "size": "5553"},
                    {"name": "60471.xml", "size": "44737"},
                    {"name": "small_meta.xml", "size": "1024"},
                    {"name": "readme.htm", "size": "99999"},
                ]
            }
        }
    )
    assert xmls == ["60471.xml", "small_meta.xml", "primary_doc.xml"]

    filings = extract_13f_filings(
        {
            "form": ["8-K", "13F-HR/A", "13F-HR"],
            "filingDate": ["2026-12-01", "2026-11-25", "2026-11-13"],
            "reportDate": ["2026-12-01", "2026-09-30", "2026-09-30"],
            "accessionNumber": ["0001-26-000003", "0001-26-000002", "0001-26-000001"],
        }
    )
    assert [f["form"] for f in filings] == ["13F-HR/A", "13F-HR"]


def test_live_sec_edgar_berkshire_hathaway_smoke():
    headers = {"User-Agent": "VImplement/1.0 (victor.berg@vimplement.com)"}
    cik10 = resolve_known_manager("Berkshire Hathaway")
    assert cik10 == "0001067983"

    with httpx.Client(headers=headers, timeout=25.0) as client:
        sub = client.get(f"https://data.sec.gov/submissions/CIK{cik10}.json")
        sub.raise_for_status()
        sub_json = sub.json()
        filings = extract_13f_filings(sub_json["filings"]["recent"])
        latest_hr = next(f for f in filings if f["form"] == "13F-HR")

        acc = latest_hr["accessionNumber"]
        acc_nodash = acc.replace("-", "")
        idx = client.get(f"https://www.sec.gov/Archives/edgar/data/{int(cik10)}/{acc_nodash}/index.json")
        idx.raise_for_status()
        xml_candidates = select_infotable_xml_candidates(idx.json())
        assert xml_candidates

        xml_resp = client.get(f"https://www.sec.gov/Archives/edgar/data/{int(cik10)}/{acc_nodash}/{xml_candidates[0]}")
        xml_resp.raise_for_status()

    rows, total_usd = parse_13f_infotable_xml(
        xml_resp.text,
        manager_name=sub_json["name"],
        manager_cik=cik10,
        filing_date=latest_hr["filingDate"],
        report_date=latest_hr["reportDate"],
        accession_number=acc,
        filing_url=build_filing_url(cik10, acc),
    )
    assert len(rows) >= 20
    # Berkshire Hathaway's 13F equity portfolio is > $200B (verifies exact USD, not 1000x off)
    assert 150_000_000_000 <= total_usd <= 1_000_000_000_000
    weight_sum = sum(r["portfolioWeightPct"] for r in rows)
    assert 99.5 <= weight_sum <= 100.5

    top = filter_and_sort_holdings(rows, sort_by="value_desc", max_holdings=5)
    issuers = " ".join(r["issuerName"].upper() for r in top)
    assert "APPLE" in issuers or "AMERICAN EXPRESS" in issuers
    assert top[0]["valueUsd"] > 10_000_000_000
    assert top[0]["filingUrl"].startswith("https://www.sec.gov/Archives/edgar/data/1067983/")
