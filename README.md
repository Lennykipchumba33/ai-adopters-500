# AI adopters — 494 companies running RAG / retrieval AI in production

A worldwide list of companies with a **public technical write-up** of a deployed retrieval-based AI system
(RAG, agentic RAG, vector/hybrid search, knowledge graphs, grounded agents).

- **494 companies**, de-duplicated, one row each
- **186 small companies** (roughly under 50 staff) — the outreach list
- HQ, size band, industry and a one-line description of what the AI system does, with a source link per company

## Files

| File | What it is |
|---|---|
| `AI-ADOPTERS-500.md` | Readable version, grouped by size band (small / mid / enterprise) |
| `ai-adopters-500.csv` | Same data, filterable: Company, HQ, Size band, Industry, Use case, Year(s), Write-ups, Source URL |

## Method

Source: the [ZenML LLMOps Database](https://huggingface.co/datasets/zenml/llmops-database) — 2,230 curated
production GenAI case studies covering 1,139 companies. Every entry was filtered to those whose techniques,
tags or summary name RAG or retrieval, then reduced to one row per company.

- `build.py` — filter, de-duplicate, name and band the companies (`zenml.parquet` -> `companies.json`)
- `report.py` — write the Markdown and CSV from `companies.json`
- `hq.json` — HQ per company (public best estimate)

Re-run with:

```bash
pip install pyarrow
python build.py && python report.py
```

## Caveats

- Inclusion means a public write-up exists, not that the company is good, hiring, or still running the system.
- Size bands and HQ are public estimates, not audited figures.
- Anonymous-client entries ("a large bank") and multi-company panels were excluded — they cannot be attributed
  to one company.

## The full list, not only RAG

The first pass kept only companies whose write-up mentions RAG or retrieval: **494**. That is a
subset of AI adoption, not the whole of it — an LLM copilot, a fine-tuned classifier or an agent
that never retrieves is still AI in production.

`build_all.py` keeps every company in the source database that has a documented production AI
system and tags what each one runs:

| File | What it is |
|---|---|
| `AI-ADOPTERS-ALL.md` | **1,013 companies**, banded by size, each tagged with the kinds of system it runs |
| `ai-adopters-all.csv` | the same rows for a spreadsheet, including `size_basis` |
| `companies-all.json` | the same rows with every source URL per company |
| `AI-ADOPTERS-500.md` / `ai-adopters-500.csv` | the original RAG-only list (494 companies, 186 small), unchanged |

| Stage | Companies |
|---|---:|
| Entries in the ZenML LLMOps Database | 2,230 |
| Unique companies after removing panels and unnamed clients | 1,029 |
| After merging the same firm listed under two slugs | **1,013** |
| of which document a RAG/retrieval system | 494 |
| of which document other AI (agents, copilots, classifiers, fine-tunes, voice, vision) | 519 |

Size bands are estimates and the CSV says which signal produced each one (`size_basis`): the
curated band for the original 186, otherwise startup language in the write-up or a single
documented deployment with no platform or scale language. Treat "Small" as a shortlist to verify,
not an audited headcount.

```bash
python build.py       # rebuild the RAG-only list (494)
python build_all.py   # rebuild the full list (1,013)
python report.py      # rewrite the RAG-only Markdown and CSV
```
