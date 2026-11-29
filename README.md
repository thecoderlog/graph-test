# graph-test

Plain RAG against Foundry IQ's entity graph on the same documents, with an answer key.

Microsoft's Foundry blog (17 November 2026) says entity graph search "answered 93.5% of queries correctly versus 26.1% for RAG and used 64.3% fewer tokens." Its filings, questions and ontology aren't published, so I built my own test: the latest 10-K annual reports of eight tech companies (Microsoft, Alphabet, Amazon, Apple, Meta, Nvidia, AMD, Intel), 42 questions with a key, and three knowledge bases in Azure AI Search. Each answered every question three times, and I graded all 378 answers by hand.

Video: Is RAG Dead? I Tested Microsoft's Knowledge Graph Claim on Real Documents (The Coderlog, YouTube).

## What I got

| | plain RAG | entity graph | both in one knowledge base |
|---|---|---|---|
| lookups (6 questions x 3 runs) | 18/18 | 17/18 | 18/18 |
| hard questions (36 x 3, Microsoft's six classes) | 76.4% | 46.8% | 68.1% |
| input tokens per answer, every step | 12,213 | 19,229 | 23,800 |
| cost per 1,000 questions | $4.27 | $4.95 | $6.44 |
| build | 5 min, $0.016 | 35 min, $0.69 | both builds |

RAG beat the graph on five of the six hard classes and tied on the sixth (questions about what's missing, 44% each). The knowledge base with both got 67% on those. Seventeen times the graph search came back empty, and all seventeen graph answers said they couldn't find it, even though the instructions said to search the text when that happens. The graph also keeps one company under two names ("TSMC" and "Taiwan Semiconductor Manufacturing Company Limited"), and it lists companies outside the eight as if they were among them.

The answer model alone read 60% fewer tokens on the graph side, close to Microsoft's number. The model that writes the graph query read about 13,500 more per answer, so across every step the graph used 57% more. Details are in [COSTS.md](COSTS.md) and [results/GRADES.md](results/GRADES.md).

This is one run: eight filings, 42 questions with my keys, one region (West US 3), one ontology written once (21 entity types and 35 relationship types; Microsoft's tuned one has 49 and 134), a preview API (`2026-11-01-preview`) on one day, low retrieval effort, and gpt-5.6-luna for every model step. Your documents and questions will give different numbers, which is why the kit is here.

## Files

- `kg31.py` builds the knowledge sources and knowledge bases, asks the questions, and reads the bill from Azure Monitor. Python 3 standard library and the Azure CLI, nothing to install.
- `questions.json` has the 42 questions. Each one has its class, the key, the words a right answer must contain (`must`, a hint for grading only) and the quote from the filing that proves the key (`src`).
- `ontology-v2.json` is the ontology the graph was built with (JSON-LD, 21 classes, 35 object properties).
- `fetch_filings.py` downloads the eight filings listed in `docs/filings.csv` from SEC EDGAR, and `html2text.py` turns them into plain text.
- `results/` holds my run: `answers.jsonl` (every answer with its tokens per step), `raw/` (the full API response for each answer), `GRADES.md` (my grade for every answer, with totals), `SUMMARY.md` (the kit's own table), `build-v2.json`, `blocks.json`, `usage-v2.json`, `prep.json`, and two graph queries (`gql-v2-foundries.json`, `gql-v2-segments.json`).
- `COSTS.md` is the cost sheet.

## Run it yourself

You need an Azure subscription where the entity graph preview is available (West US 3 worked for me).

1. Create a resource group, an Azure AI Search service (Basic or higher, with a system-assigned managed identity and the semantic ranker on), and a StorageV2 account with blob soft delete on and versioning off (the entity graph needs that).
2. On a Foundry or Azure OpenAI resource, deploy `gpt-5.6-luna` and `text-embedding-3-small`. Give the Search service's identity "Storage Blob Data Reader" on the storage account and "Cognitive Services OpenAI User" on that resource.
3. Tell the kit your names:

```
export KG_RG=<resource group of the Search service and storage>
export KG_SEARCH=<search service name>
export KG_STORAGE=<storage account name>
export KG_AOAI_RG=<resource group of the Foundry / Azure OpenAI resource>
export KG_AOAI_NAME=<Foundry / Azure OpenAI resource name>
```

`KG_CHAT` and `KG_EMB` change the deployment names if yours differ.

4. Get the filings, then run it (about 1.5 to 2 hours, most of it the graph build and the 378 answers). Everything it writes goes to `out/`:

```
SEC_UA="Your Name you@example.com" python3 fetch_filings.py
python3 kg31.py prep && python3 kg31.py setup && python3 kg31.py ask 3 && python3 kg31.py report
```

`prep` adds a line like `[Source: Apple Inc. 10-K for fiscal year ended September 26, 2026]` about every 1,000 characters, so every chunk names its company. In my first round without it, the graph named companies just "the Company". `ask` leaves a 65 second gap between blocks so Azure Monitor can bill each one separately, and it stops itself if its own spend estimate passes $12. About 15 minutes after it finishes, `python3 kg31.py usage` reads the billed tokens from Azure Monitor.

5. Grade the answers yourself against the key. `report` gives a word-match hint per answer, which is not a grade.
6. Delete what you made. `python3 kg31.py teardown v2` removes the knowledge bases and sources. The Search service itself bills by the hour until you delete it (`az search service delete`).

To try your own documents, put eight text files in `docs/text/` (the kit expects eight; change the check and the `COMPANY` names in `kg31.py` for another set), write your own `questions.json`, and adjust the ontology to what your documents talk about.

## Before you rebuild

Ask both your ten hardest questions, grade the answers against a key, and divide everything you spent by the number of right answers. If you use the graph, check what it says when the graph search comes back empty, and whether one company sits on your graph under two names.

## Sources

- Microsoft, "Knowledge graphs in Foundry IQ: improve evidence recall with fewer tokens": https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/knowledge-graphs-in-foundry-iq-improve-evidence-recall-with-fewer-tokens/4573663
- Microsoft Learn, create and query an entity graph: https://learn.microsoft.com/en-us/azure/search/agentic-knowledge-source-how-to-entity-graph
- SEC EDGAR full text search: https://www.sec.gov/edgar/search/

MIT licence. The filings are public documents from the SEC.
