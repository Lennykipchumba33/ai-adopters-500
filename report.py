import csv, json
from collections import Counter, defaultdict

rows = json.load(open('companies.json'))
BAND = {'S': 'Small (<50 staff)', 'M': 'Mid (50–500 staff)',
        'L': 'Large (500–5,000 staff)', 'XL': 'Enterprise (5,000+ staff)'}

def clean_use(t):
    t = t.replace('  ', ' ').strip()
    if len(t) > 260:
        t = t[:257].rsplit(' ', 1)[0] + '…'
    return t

with open('ai-adopters-500.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['#', 'Company', 'HQ', 'Size band', 'Industry', 'RAG / retrieval use case (from source)',
                'Year(s) documented', 'Write-ups', 'Source URL'])
    for i, r in enumerate(rows, 1):
        w.writerow([i, r['company'], r['hq'], BAND[r['size']], r['industry'], clean_use(r['use']),
                    r['years'], r['n'], r['url']])

# ---- markdown ----
by_size = defaultdict(list)
for r in rows:
    by_size[r['size']].append(r)

md = []
md.append('# ~500 companies that put AI (RAG / retrieval / agents) into production\n')
md.append(f'**{len(rows)} companies, worldwide.** Every row is a company with a public, technical write-up of a '
          'deployed system — an engineering blog, conference talk or vendor case study — that uses retrieval '
          '(RAG, agentic RAG, vector/hybrid search, knowledge graphs) or LLM agents grounded in company data.\n')
md.append('Collected from the ZenML LLMOps Database (the largest curated set of production GenAI case studies: '
          '2,230 entries, 1,139 companies) on the date of this file, filtered to entries whose techniques or '
          'summary name RAG or retrieval, then de-duplicated to one row per company.\n')
md.append('**Size bands are estimates** from public headcount and funding information, not audited figures. '
          '"Small" means roughly under 50 people — startups, boutiques, regional firms, single-product SaaS. '
          'Big tech is kept in the list for completeness but marked Enterprise; filter it out if you want the '
          'small-company subset.\n')

md.append('## At a glance\n')
md.append('| Size band | Companies |')
md.append('|---|---:|')
for b in ('S', 'M', 'XL'):
    md.append(f'| {BAND[b]} | {len(by_size[b])} |')
md.append(f'| **Total** | **{len(rows)}** |\n')

md.append('| Industry | Companies |')
md.append('|---|---:|')
for k, v in Counter(r['industry'] for r in rows).most_common():
    md.append(f'| {k} | {v} |')
md.append('')

md.append('| HQ | Companies |')
md.append('|---|---:|')
for k, v in Counter(r['hq'] for r in rows).most_common(20):
    md.append(f'| {k} | {v} |')
md.append('')

for b, title in (('S', 'Small companies (<50 staff) — the outreach list'),
                 ('M', 'Mid-size companies (50–500 staff)'),
                 ('XL', 'Large enterprises (reference points, not prospects)')):
    md.append(f'## {title} — {len(by_size[b])}\n')
    md.append('| # | Company | HQ | Industry | What the AI system does | Source |')
    md.append('|---:|---|---|---|---|---|')
    for i, r in enumerate(by_size[b], 1):
        use = clean_use(r['use']).replace('|', '/')
        md.append(f'| {i} | **{r["company"]}** | {r["hq"]} | {r["industry"]} | {use} | [case study]({r["url"]}) |')
    md.append('')

md.append('## How to use this list\n')
md.append('- **For outreach:** the small-company table is the one to work. Each row links to the company\'s own '
          'write-up, which is the thing to read before you email them — it tells you their stack (vector DB, '
          'framework, eval tooling) and the problem they hit.\n')
md.append('- **For a portfolio:** the recurring pain in these write-ups is retrieval quality and evaluation, '
          'not model choice. That is what to show in a project.\n')
md.append('- **To keep it current:** the ZenML database adds entries weekly; the filter used here '
          '(techniques/extra tags or summary mention `rag` or `retrieval`) can be re-run in minutes.\n')
md.append('## Caveats\n')
md.append('- Inclusion means *a public write-up exists*, not that the company is good, hiring, or still running '
          'the system.\n')
md.append('- Size bands and HQ are my best public estimate; a few multi-country companies are assigned to the '
          'headquarters country of the parent.\n')
md.append('- Entries that describe an anonymous client ("a large bank") or a panel with several companies at '
          'once were excluded — they cannot be attributed to one company.\n')

open('AI-ADOPTERS-500.md', 'w', encoding='utf-8').write('\n'.join(md))
print('wrote', len(rows))
