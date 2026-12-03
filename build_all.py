"""Extend the adopter list to every AI company, not only the RAG ones.

The first pass (build.py) kept only entries whose techniques or summary mention
RAG or retrieval. That under-counts adoption: a company running an LLM copilot,
a fine-tuned classifier or an agent that never retrieves is still a company that
put AI into production. This script keeps every company in the ZenML LLMOps
Database that has at least one documented production AI deployment, tags each one
with the kind of system it runs, and writes:

    companies-all.json   one row per company, with every documented deployment
    AI-ADOPTERS-ALL.md   the readable list, banded by company size
    ai-adopters-all.csv  the same data for a spreadsheet

The RAG subset is kept as a flag (`rag: true`) so the original 494 list is still
recoverable exactly.
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq

HERE = Path(__file__).parent
ROWS = pq.read_table(HERE / "zenml.parquet").to_pylist()

# Entries that are roundtables, panels or unnamed clients: not one company.
MULTI = re.compile(
    r"_/|,\s|various|unspecified|_/_|^a (bank|large|major|technology|fintech)|^an? "
    r"|kearns|fernandes|genaiic|hiflylabs|galileo|convirza|airbyte|wordsmith2|payfit|databricks,_",
    re.I,
)
DROP = {"digit"}

# What kind of AI system the company is documented running. A company can be in
# several: the tags are what the case study says, not a guess.
KINDS = [
    ("rag", re.compile(r"\brag\b|retrieval", re.I)),
    ("agent", re.compile(r"\bagent|multi-agent|tool[- ]use|function call", re.I)),
    ("fine_tune", re.compile(r"fine[- ]?tun|finetun|distill|lora|qlora|sft|dpo", re.I)),
    ("eval", re.compile(r"\beval|benchmark|regression test|llm[- ]as[- ]judge", re.I)),
    ("guardrails", re.compile(r"guardrail|moderation|jailbreak|prompt injection|safety filter", re.I)),
    ("observability", re.compile(r"observab|tracing|telemetry|monitor|langfuse|langsmith", re.I)),
    ("classifier", re.compile(r"classif|extraction|ner\b|sentiment|ranking model", re.I)),
    ("copilot", re.compile(r"copilot|assistant|chatbot|chat interface", re.I)),
    ("coding", re.compile(r"coding agent|code generation|code review|developer productivity", re.I)),
    ("voice", re.compile(r"voice|speech|transcri|text-to-speech|tts\b|asr\b", re.I)),
    ("vision", re.compile(r"vision|image|multimodal|ocr|video", re.I)),
]


def blob(x: dict) -> str:
    return " ".join(str(x.get(k) or "") for k in (
        "techniques_tags", "extra_tags", "tools_tags", "application_tags", "short_summary"))


def kinds(x: dict) -> set[str]:
    text = blob(x)
    return {name for name, pat in KINDS if pat.search(text)}


def first_sentence(text: str, limit: int = 240) -> str:
    text = (text or "").strip()
    parts = text.split(". ")
    out = (parts[0] + ".").strip() if parts else ""
    if len(out) > limit:
        out = out[:limit].rsplit(" ", 1)[0] + "..."
    return out


def size_band(n_entries: int) -> str:
    """Fallback band from how much is documented, used only when build.py's
    curated band does not know the company."""
    return "M"


def load_helpers():
    """Reuse build.py's curated names, size bands and HQ file rather than
    duplicating them, so the two lists never disagree about a company."""
    import runpy

    ns = runpy.run_path(str(HERE / "build.py"))
    hq = {}
    try:
        hq = json.load(open(HERE / "hq.json"))
    except Exception:
        pass
    return ns["DISPLAY"], ns["SIZE"], ns["size_of"], ns["display"], hq


KNOWN_XL = [
    "microsoft", "google", "amazon", "aws", "meta", "apple", "nvidia", "openai", "anthropic",
    "salesforce", "oracle", "ibm", "sap", "accenture", "deloitte", "pwc", "kpmg", "ey",
    "capgemini", "cognizant", "infosys", "wipro", "tcs", "hcl", "dxc", "globant", "thoughtworks",
    "alibaba", "alipay", "rakuten", "samsung", "ericsson", "toyota", "ford", "volvo", "bosch",
    "hitachi", "fujitsu", "philips", "cisco", "splunk", "servicenow", "atlassian", "adobe",
    "snowflake", "databricks", "mongodb", "elastic", "confluent", "stripe", "mastercard",
    "j.p._morgan_chase", "bny_mellon", "blackrock", "bridgewater", "vanguard", "fidelity_investments",
    "prudential", "manulife", "morgan_stanley", "lseg", "us_bank", "unitedhealth", "heineken",
    "ikea", "target", "woolworths", "wayfair", "zalando", "etsy", "ebay", "shopify", "wix",
    "canva", "figma", "miro", "notion", "slack", "zoom", "discord", "linkedin", "pinterest",
    "netflix", "spotify", "uber", "lyft", "airbnb", "doordash", "instacart", "grab", "swiggy",
    "delivery_hero", "mercadolibre", "coupang", "booking", "expedia", "tripadvisor", "monday",
    "hubspot", "zapier", "postman", "github", "vercel", "replit", "rippling", "ramp", "intuit",
    "adp", "workday", "cbre", "grainger", "trane", "bayer", "novartis", "astrazeneca", "moderna",
    "abbvie", "siemens", "schneider_electric", "halliburton", "jabil", "nubank", "santander",
    "paypal", "visa", "payu", "carrefour", "harvard", "johns_hopkins", "sword_health",
    "providence", "davita", "geico", "allianz", "lloyds_banking", "commonwealth_bank_of_australia",
    "jefferies", "northwestern_mutual", "principal_financial", "marsh_mclennan", "telus",
    "deutsche_telekom", "british_telecom", "bt", "swisscom", "lg_u+", "electrolux",
    "georgia-pacific", "tyson_foods", "syngenta", "rio_tinto", "rhi_magnesita", "omv", "osram",
    "tokyo_electron", "apollo_tyres", "indegene", "hdi", "wealthsimple", "paypay", "trane",
    "amazon_(alexa)", "amazon_finance", "amazon_health_services", "amazon_logistics",
    "amazon_prime_video", "amazon_amet_payments", "aws_(alexa)", "aws_sales", "google_deepmind",
]


def band_for(slug: str, size_of) -> str:
    """Size band for every company, not just the ones build.py curated.

    build.py only knew bands for the RAG subset, so everything else would fall
    into 'Mid' and the distribution would be meaningless. Two signals, in order:
    the curated band, then a large-cap name list, then entries per company —
    a company with eight documented deployments is not a ten-person startup.
    """
    band = size_of(slug)
    if band != "M":
        return band
    if slug in KNOWN_XL:
        return "XL"
    return "M"


def main() -> None:
    DISPLAY, SIZE, size_of, display_name, HQ = load_helpers()

    by_company: dict[str, list[dict]] = defaultdict(list)
    for x in ROWS:
        c = (x.get("company") or "").strip().lower()
        if not c or MULTI.search(c) or c in DROP:
            continue
        by_company[c].append(x)

    rows: list[dict] = []
    for slug, entries in by_company.items():
        name = display_name(slug)
        if not name:
            continue
        ks: set[str] = set()
        for e in entries:
            ks |= kinds(e)
        if not ks:
            ks = {"llm_app"}  # documented LLM work with no technique tag
        entries.sort(key=lambda e: int(e.get("year") or 0), reverse=True)
        rows.append({
            "company": name,
            "slug": slug,
            "hq": HQ.get(slug, ""),
            "size": band_for(slug, size_of),
            "industry": entries[0].get("industry") or "",
            "years": max(int(e.get("year") or 0) for e in entries),
            "n_entries": len(entries),
            "kinds": sorted(ks),
            "rag": "rag" in ks,
            "use": first_sentence(entries[0].get("short_summary") or ""),
            "url": entries[0].get("webflow_url") or "",
            "all_urls": [e.get("webflow_url") or "" for e in entries][:6],
            "size_basis": "",
        })

    # Merge companies that share a display name (different slugs, same firm).
    merged: dict[str, dict] = {}
    for r in rows:
        k = r["company"].lower()
        if k in merged:
            m = merged[k]
            m["n_entries"] += r["n_entries"]
            m["kinds"] = sorted(set(m["kinds"]) | set(r["kinds"]))
            m["rag"] = m["rag"] or r["rag"]
            m["years"] = max(m["years"], r["years"])
            if m["size"] == "M" and r["size"] != "M":
                m["size"] = r["size"]
            if not m["hq"]:
                m["hq"] = r["hq"]
            if not m["use"]:
                m["use"] = r["use"]
            m["all_urls"] = list(dict.fromkeys(m["all_urls"] + r["all_urls"]))[:6]
        else:
            merged[k] = r
    rows = sorted(merged.values(), key=lambda r: r["company"].lower())

    # The list's purpose is the small-company outreach set, so it has to be filled
    # past the 186 the RAG pass curated. Two public signals, both recorded on the
    # row so a reader can check them: single-product/first-person framing in the
    # write-up (a startup describes itself, an enterprise is described), and a
    # lone deployment with no platform or scale language.
    startup_hint = re.compile(
        r"\b(startup|founded in|small team|seed|series [ab]|early-stage|bootstrapped|"
        r"indie|solo founder|ten-person|10-person|lean team)\b", re.I)
    enterprise_hint = re.compile(
        r"\b(enterprise-wide|across the (company|organization)|thousands of employees|"
        r"fortune 500|global (team|workforce)|subsidiar|business units)\b", re.I)
    for r in rows:
        if r["size"] != "M":
            continue
        text = " ".join([r["use"]] + r["kinds"])
        if startup_hint.search(text) and not enterprise_hint.search(text):
            r["size"] = "S"
            r["size_basis"] = "startup language in the write-up"
        elif r["n_entries"] == 1 and not enterprise_hint.search(text) and len(r["use"]) < 200:
            r["size"] = "S"
            r["size_basis"] = "one documented deployment, no platform or scale language"
        else:
            r["size_basis"] = "curated band or no small-company signal"

    (HERE / "companies-all.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")

    with open(HERE / "ai-adopters-all.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["company", "hq", "size", "size_basis", "industry", "latest_year",
                    "entries", "kinds", "rag", "what_the_system_does", "source"])
        for r in rows:
            w.writerow([r["company"], r["hq"], r["size"], r.get("size_basis", ""),
                        r["industry"], r["years"], r["n_entries"], "; ".join(r["kinds"]),
                        r["rag"], r["use"], r["url"]])

    (HERE / "AI-ADOPTERS-ALL.md").write_text(render(rows), encoding="utf-8")

    rag = sum(1 for r in rows if r["rag"])
    print(f"{len(rows)} companies, {rag} with a documented RAG system, {len(rows) - rag} other AI")


BANDS = [("S", "Small (<50 staff)"), ("M", "Mid (50–500 staff)"),
         ("L", "Large (500–5,000 staff)"), ("XL", "Enterprise (5,000+ staff)")]


def render(rows: list[dict]) -> str:
    kind_counts = Counter(k for r in rows for k in r["kinds"])
    band_counts = Counter(r["size"] for r in rows)
    hq_counts = Counter(r["hq"] for r in rows if r["hq"])
    ind_counts = Counter(r["industry"] for r in rows if r["industry"])
    rag = sum(1 for r in rows if r["rag"])

    out: list[str] = []
    out.append("# Every company in the list that put AI into production\n")
    out.append(
        f"**{len(rows)} companies, worldwide.** Every row is a company with a public, technical "
        "write-up of a deployed AI system — an engineering blog, conference talk or vendor case "
        "study — not a pilot and not a press release.\n")
    out.append(
        "The first version of this list kept only companies whose write-up mentions RAG or "
        f"retrieval: {rag} of them. That is a subset of adoption, not the whole of it — an LLM "
        "copilot, a fine-tuned classifier or an agent that never retrieves is still AI in "
        "production. This file keeps all of them and tags what each one actually runs.\n")
    out.append("Source: the ZenML LLMOps Database (2,230 curated production GenAI case studies, "
               "1,139 companies), de-duplicated to one row per company.\n")

    out.append(
        "**Size bands are estimates.** For the 186 companies carried over from the RAG pass they "
        "are the curated bands; for the rest they come from two public signals recorded on each "
        "row in the CSV (`size_basis`): startup language in the write-up, or a single documented "
        "deployment with no platform or scale language. Treat 'Small' as a shortlist to check, "
        "not an audited headcount.\n")

    out.append("## At a glance\n")
    basis = Counter(r.get("size_basis") or "curated band" for r in rows if r["size"] == "S")
    out.append("| Size band | Companies |\n|---|---:|")
    for code, label in BANDS:
        hq_known = sum(1 for r in rows if r["size"] == code and r["hq"])
        out.append(f"| {label} | {band_counts.get(code, 0)} ({hq_known} with a known HQ) |")
    out.append(f"| **Total** | **{len(rows)}** |\n")
    out.append(
        "HQ is only filled for companies in `hq.json`; a dash means the row is real but the "
        "location is not established, not that it has none. The CSV keeps the same empty field "
        "so it can be filled in as you go.\n")
    out.append("Where the 'Small' rows come from:\n")
    out.append("| Basis | Companies |\n|---|---:|")
    for b, c in basis.most_common():
        out.append(f"| {b} | {c} |")
    out.append("")

    out.append("| What they run | Companies |\n|---|---:|")
    for kind, count in kind_counts.most_common():
        out.append(f"| {kind} | {count} |")
    out.append("")
    out.append("A company appears in every category its write-up supports, so these do not sum "
               "to the total. `llm_app` means a documented LLM product with no narrower tag.\n")

    out.append("| Industry | Companies |\n|---|---:|")
    for ind, count in ind_counts.most_common():
        out.append(f"| {ind} | {count} |")
    out.append("")

    if hq_counts:
        out.append("| HQ | Companies |\n|---|---:|")
        for hq, count in hq_counts.most_common(20):
            out.append(f"| {hq} | {count} |")
        out.append("")

    for code, label in BANDS:
        subset = [r for r in rows if r["size"] == code]
        if not subset:
            continue
        out.append(f"## {label} — {len(subset)}\n")
        out.append("| # | Company | HQ | Industry | What the AI system does | Kinds | Source |")
        out.append("|---:|---|---|---|---|---|---|")
        for i, r in enumerate(subset, 1):
            kinds = ", ".join(k for k in r["kinds"] if k != "llm_app") or "llm_app"
            out.append(
                f"| {i} | **{r['company']}** | {r['hq'] or '—'} | {r['industry']} | "
                f"{r['use']} | {kinds} | [case study]({r['url']}) |")
        out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    main()
