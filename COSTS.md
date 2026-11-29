# Cost sheet

List prices in West US 3 on 27 November 2026: gpt-5.6-luna $0.20 per million input tokens ($0.02 cached) and $1.20 per million output tokens, text-embedding-3-small $0.022 per million, agentic retrieval reasoning tokens $0.022 per million, Azure AI Search Basic $0.101 an hour.

## Building the knowledge sources

| | wall time | model tokens (Azure Monitor) | cost at list price |
|---|---|---|---|
| plain RAG index | 5 min | 711,488 embedding | $0.016 |
| entity graph | 35 min | gpt-5.6-luna 1,254,007 in and 352,954 out, 748,502 embedding | $0.69 |

The graph cost 44 times as much to build and took 7 times as long, for eight filings (3.29 million characters after tagging). That works out to about $0.21 of build tokens per million characters at this model's price. The graph build's figure comes from Azure Monitor windows, which trail the requests by about a minute, so it may be off by up to about 3%.

## Answering (per answer, all 126 answers per side)

| | RAG | graph | both |
|---|---|---|---|
| query planning, input tokens | 1,185 | 1,334 | 1,443 |
| graph query writer, input tokens | 0 | 13,535 | 14,778 |
| answer model, input tokens | 11,028 | 4,360 | 7,578 |
| every step, input tokens | 12,213 | 19,229 | 23,800 |
| output tokens | 357 | 686 | 794 |
| agentic reasoning tokens | 63,409 | 12,973 | 33,172 |
| cost per answer | $0.00427 | $0.00495 | $0.00644 |
| cost per 1,000 questions | $4.27 | $4.95 | $6.44 |
| right answers (of 126) | 100.5 | 67.5 | 91.5 |
| cost per 1,000 right answers (all 42 questions) | $5.35 | $9.24 | $8.87 |
| seconds per answer | 6.3 | 8.5 | 9.5 |

Token counts are the API's own activity report, every step included. The graph query writer reports its tokens one level down, in `graphSearchArguments.inputTokens`, and it's easy to miss: my first count left it out. Azure Monitor's per-minute bins for the model deployment trail the requests by about a minute. Shifted by one minute, Monitor's billed prompt tokens equal the API's every-step count, so the API count is what gets billed. The Monitor figures in `results/usage-v2.json` use end-exclusive windows and come out lower for that reason.

## When does the graph pay for its build?

The graph build cost $0.675 more than the plain index.

- Counting only the answer model's input, the graph saves 6,668 tokens an answer, about $0.00133, so it pays back after about 506 questions.
- Counting every step, each graph answer costs $0.00069 more than a RAG answer, so it never pays back.

## Not in these numbers

The Search service bills by the hour from creation until you delete it ($2.42 a day on Basic), whichever side you use. Semantic ranker queries were on the free plan (first 1,000 a month). Microsoft lists an "Agentic Retrieval Planning" meter at $0.10 per million tokens, which may apply on top of your own model deployment.
