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
