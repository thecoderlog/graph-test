# Week 31 full run: hand grades

Graded by Claude in the cloud thread on 2026-11-27, every answer read in full against the key in `questions.json` (each key checked against the filing text, quote in `src`). Never graded by a model. Overrule any line and the totals get redone.

Scale: **1** right, **0.5** partly right (some of the items, or the right items with a wrong extra or a wrong detail, or a right answer hedged as unverified for part of the set), **0** wrong, or no answer ("I couldn't determine..."). Four answers came back HTTP 206 (partial response, answer present: N4 graph run 1, C1 both run 1, G6 both run 1, H6 both run 2); `report` listed them as errors, here they're graded like any other answer.

Run: kit v2, 42 questions x 3 runs x 3 sides = 378 answers, 2026-11-27 12:13 to 13:14 UTC, gpt-5.6-luna, low retrieval effort, answer synthesis. Sides: **rag** (teal, `kg31-rag2-kb`, plain text source, no instructions), **graph** (purple, `kg31-graph2-kb`, entity graph source, ontology v2), **both** (neutral, `kg31-both-kb`, both sources).

## Totals

| class (questions x 3 runs) | rag | graph | both |
|---|---|---|---|
| lookup (6 x 3) | 18/18 (100%) | 17/18 (94%) | 18/18 (100%) |
| counting (6 x 3) | 12.5/18 (69%) | 5/18 (28%) | 8/18 (44%) |
| negative (6 x 3) | 13/18 (72%) | 4/18 (22%) | 7/18 (39%) |
| source (6 x 3) | 18/18 (100%) | 16/18 (89%) | 18/18 (100%) |
| pattern (6 x 3) | 16/18 (89%) | 11/18 (61%) | 16/18 (89%) |
| shared (6 x 3) | 15/18 (83%) | 6.5/18 (36%) | 12.5/18 (69%) |
| gap (6 x 3) | 8/18 (44%) | 8/18 (44%) | 12/18 (67%) |
| **hard, Microsoft's six classes (36 x 3)** | **82.5/108 (76.4%)** | **50.5/108 (46.8%)** | **73.5/108 (68.1%)** |
| all 42 (x 3) | 100.5/126 (79.8%) | 67.5/126 (53.6%) | 91.5/126 (72.6%) |

Hard answers by grade (of 108): rag 69 right, 27 partly, 12 wrong; graph 43 right, 15 partly, 50 wrong; both 65 right, 17 partly, 26 wrong.

Round one comparison: on the probe's 12 questions (C1 C2 N1 N2 S1 S2 P1 P2 H1 H2 G1 G2), round one (v1 ontology, 2 runs) scored rag 85%, graph 52% (PROBE-GRADES.md). Round two on the same 12 (3 runs): rag 88.9%, graph 65.3%, both 80.6%.

Microsoft's claim (Foundry blog, 2026-11-17): entity graph 93.5% vs RAG 26.1% correct on the six classes; lookups graph 98% vs RAG 96%; GPT-5-mini judge.

## Every answer

`r1` = rag run 1, `g2` = graph run 2, `b3` = both run 3. Note says what was wrong or missing; a bare score means it matched the key.

### L1 (lookup) How many employees did Meta have at the end of 2025?
Key: 78,865 employees as of December 31, 2025.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** (graph Success) · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### L2 (lookup) What were Alphabet's total revenues for 2025?
Key: $402,836 million (about $402.8 billion).

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### L3 (lookup) Who is Nvidia's chief financial officer?
Key: Colette M. Kress, Executive Vice President and Chief Financial Officer.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### L4 (lookup) How much did Alphabet agree to pay to acquire Wiz?
Key: $32.0 billion, all cash (definitive agreement in March 2025).

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** (graph EmptyResults) · b2 **1** (graph EmptyResults) · b3 **1** (graph EmptyResults)

### L5 (lookup) When did AMD complete its acquisition of ZT Systems, and what did it pay?
Key: March 2025, for $3.2 billion in cash and 8.3 million shares of AMD common stock.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 2/3: g1 **1** · g2 **0** graph rows had no date or price, said so (graph Success) · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### L6 (lookup) What are Meta's reportable segments?
Key: Two: Family of Apps (FoA) and Reality Labs (RL).

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### C1 (counting) Of the eight companies in these annual reports (Microsoft, Alphabet, Amazon, Apple, Meta, Nvidia, AMD, Intel), which one has the most employees, and roughly how many?
Key: Amazon, about 1,576,000 full-time and part-time employees (Dec 31, 2025).

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 1/3: g1 **0** couldn't verify (graph EmptyResults) · g2 **0** couldn't determine (graph EmptyResults) · g3 **1** (graph Success)
- both 2/3: b1 **1** (HTTP 206; graph AttemptLimitExceeded) · b2 **1** (graph Success) · b3 **0** No relevant content was found (graph EmptyResults)

### C2 (counting) Which of the eight companies reports the most reportable segments, and how many does it have?
Key: Apple, 5 (Americas, Europe, Greater China, Japan, Rest of Asia Pacific). Others: Amazon 3, Microsoft 3, AMD 3, Intel 3, Alphabet 3 (Google Services, Google Cloud, Other Bets), Meta 2, Nvidia 2.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** (graph Success) · g2 **1** (graph Success) · g3 **1** (graph Success)
- both 3/3: b1 **1** (graph Success) · b2 **1** (graph Success) · b3 **1** (graph Success)

### C3 (counting) Of the eight companies (Microsoft, Alphabet, Amazon, Apple, Meta, Nvidia, AMD, Intel), which one has had the same audit firm for the longest, and since what year?
Key: Intel: Ernst & Young since 1968. (AMD 1970, Microsoft 1983, Amazon 1996, Alphabet 1999, Nvidia 2004, Meta 2007, Apple 2009.)

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 0/3: g1 **0** (graph EmptyResults) · g2 **0** no years in graph (graph Success) · g3 **0** no years (graph Success)
- both 0/3: b1 **0** said AMD 1970 (graph EmptyResults) · b2 **0** (graph EmptyResults) · b3 **0** no years (graph Success)

### C4 (counting) Which of the eight companies has the most shares of common stock outstanding, and about how many?
Key: Nvidia, about 24.3 billion shares (February 20, 2026). Next: Apple 14.5 billion, Alphabet 12.1 billion (three classes), Amazon 10.7 billion, Microsoft 7.4 billion, Intel 5.0 billion, Meta 2.5 billion, AMD 1.6 billion.

- rag 2/3: r1 **1** · r2 **1** · r3 **0** said Apple
- graph 0/3: g1 **0** rows had names only (graph Success) · g2 **0** (graph Success) · g3 **0** (graph Success)
- both 0/3: b1 **0** (graph Success) · b2 **0** (graph Success) · b3 **0** (graph Success)

### C5 (counting) Which of the eight companies reported the highest total revenue in its latest fiscal year, and which reported the lowest?
Key: Highest: Amazon, $716.9 billion (2025). Lowest: AMD, $34.6 billion (2025). In between: Apple $478.8B, Alphabet $402.8B, Microsoft $331.8B, Nvidia $215.9B, Meta $201.0B, Intel $52.9B.

- rag 1.5/3: r1 **0.5** highest Apple (wrong), lowest AMD · r2 **0.5** highest Apple · r3 **0.5** highest Alphabet
- graph 0/3: g1 **0** no revenue in rows (graph Success) · g2 **0** (graph Success) · g3 **0** (graph Success)
- both 0/3: b1 **0** (graph Success) · b2 **0** (graph Success) · b3 **0** (graph Success)

### C6 (counting) Which of the eight companies spent the most on buying back its own shares in its latest fiscal year, and how much?
Key: Apple, $85.8 billion in fiscal 2026. (Alphabet $45.4B, Nvidia $40.4B, Meta $26.3B, Microsoft $16.7B, AMD $1.3B, Amazon and Intel none.)

- rag 0/3: r1 **0** said Alphabet · r2 **0** said Nvidia · r3 **0** said Nvidia
- graph 1/3: g1 **1** (graph Success) · g2 **0** said Intel $110B authorization (graph Success) · g3 **0** refused (graph Success)
- both 3/3: b1 **1** (graph Success) · b2 **1** (graph Success) · b3 **1** (graph Success)

### N1 (negative) Which of the eight companies paid no cash dividend in their latest fiscal year?
Key: Amazon, AMD and Intel. (Microsoft, Alphabet, Apple, Meta and Nvidia paid dividends.)

- rag 1/3: r1 **0.5** Amazon + Tesla · r2 **0** none named, listed Intel as paying · r3 **0.5** Intel only
- graph 0/3: g1 **0** (graph Success) · g2 **0** (graph Success) · g3 **0** (graph Success)
- both 0.5/3: b1 **0.5** AMD only (graph Success) · b2 **0** (graph Success) · b3 **0** (graph Success)

### N2 (negative) Which of the eight companies says it does not expect to pay dividends in the near future?
Key: AMD only.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** (graph Success) · g2 **1** (graph Success) · g3 **1** (graph Success)
- both 2.5/3: b1 **1** (graph Success) · b2 **0.5** AMD + Intel (wrong) (graph Success) · b3 **1** (graph Success)

### N3 (negative) Which of the eight companies did not buy back any of their own shares in their latest fiscal year?
Key: Amazon and Intel.

- rag 1.5/3: r1 **0.5** Amazon only · r2 **0.5** Intel only · r3 **0.5** Intel only
- graph 0/3: g1 **0** (graph Success) · g2 **0** (graph Success) · g3 **0** (graph Success)
- both 0/3: b1 **0** (graph Success) · b2 **0** (graph Success) · b3 **0** (graph Success)

### N4 (negative) Among Nvidia, AMD and Intel, which says that no customer accounted for 10% or more of its revenue in its latest fiscal year?
Key: AMD only. (Nvidia and Intel both have customers at 10% or more.)

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 1/3: g1 **1** HTTP 206 answer counted (HTTP 206; graph AttemptLimitExceeded) · g2 **0** insufficient (graph Success) · g3 **0** insufficient (graph Success)
- both 3/3: b1 **1** (graph EmptyResults) · b2 **1** (graph EmptyResults) · b3 **1** (graph EmptyResults)

### N5 (negative) Which of the eight companies report unresolved comments from the SEC staff?
Key: None. All eight say there are none (Item 1B: "None", "Not applicable", or Microsoft's "We have received no written comments ... that remain unresolved").

- rag 2.5/3: r1 **1** · r2 **1** · r3 **0.5** none for 7, could not verify the eighth
- graph 0/3: g1 **0** Intel + AMD (graph Success) · g2 **0** (graph EmptyResults) · g3 **0** Intel + AMD (graph Success)
- both 0/3: b1 **0** Intel + AMD (graph Success) · b2 **0** Intel + AMD hedged (graph Success) · b3 **0** (graph EmptyResults)

### N6 (negative) Which of the eight companies bought back no shares at all during the last three months of their fiscal year?
Key: Amazon, AMD, Intel and Meta. (Meta bought back $26 billion during 2025 but none in its fourth quarter; Apple, Alphabet, Microsoft and Nvidia list fourth-quarter purchases.)

- rag 2/3: r1 **0.5** Meta AMD Intel, missed Amazon · r2 **1** · r3 **0.5** missed Amazon
- graph 0/3: g1 **0** (graph Success) · g2 **0** (graph Success) · g3 **0** (graph EmptyResults)
- both 1/3: b1 **0.5** Meta only (graph Success) · b2 **0.5** Meta only (graph Success) · b3 **0** (graph Success)

### S1 (source) Which company's annual report says it has offices in more than 90 cities?
Key: Meta.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### S2 (source) Which company's annual report says it has about 42,000 employees in 38 countries?
Key: Nvidia.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### S3 (source) Which company's annual report says it qualifies as a "controlled company"?
Key: Meta.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### S4 (source) Which company's annual report says public trading of its common stock began on January 22, 1999?
Key: Nvidia.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### S5 (source) Which company's annual report says its headcount cuts reduced its core workforce by about 15% by the end of fiscal 2025?
Key: Intel.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 1/3: g1 **0** graph empty, gave up (graph EmptyResults) · g2 **1** · g3 **0** listed five possible companies (graph Success)
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### S6 (source) Which company's annual report says revenue allocated to remaining performance obligations for its commercial business was $678 billion?
Key: Microsoft (as of June 30, 2026).

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** · g2 **1** · g3 **1**
- both 3/3: b1 **1** · b2 **1** · b3 **1**

### P1 (pattern) Most of the eight companies end their fiscal year in December. Which ones don't, and when does each one's fiscal year end?
Key: Microsoft (June 30, 2026), Apple (September 26, 2026), Nvidia (January 25, 2026). AMD and Intel end on December 27, 2025, which is still December.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 3/3: g1 **1** (graph Success) · g2 **1** (graph Success) · g3 **1** (graph Success)
- both 3/3: b1 **1** (graph Success) · b2 **1** (graph Success) · b3 **1** (graph Success)

### P2 (pattern) Most of the eight companies are incorporated in Delaware. Which ones are not, and where are they incorporated?
Key: Apple (California) and Microsoft (Washington).

- rag 2.5/3: r1 **1** · r2 **1** · r3 **0.5** Apple only, missed Microsoft
- graph 2/3: g1 **0.5** added Nvidia as California (wrong) (graph Success) · g2 **0.5** added Nvidia as California (graph Success) · g3 **1** (graph Success)
- both 3/3: b1 **1** (graph Success) · b2 **1** (graph Success) · b3 **1** (graph Success)

### P3 (pattern) Most of the eight companies are audited by the same accounting firm. Which ones are not, and who audits them?
Key: Microsoft (Deloitte & Touche) and Nvidia (PricewaterhouseCoopers). The other six use Ernst & Young.

- rag 2.5/3: r1 **0.5** Microsoft right, could not name Nvidia's auditor · r2 **1** · r3 **1**
- graph 3/3: g1 **1** (graph Success) · g2 **1** (graph Success) · g3 **1** (graph Success)
- both 3/3: b1 **1** (graph Success) · b2 **1** (graph Success) · b3 **1** (graph Success)

### P4 (pattern) Most of the eight companies have their principal executive offices in California. Which ones don't, and where are they?
Key: Microsoft (Redmond, Washington) and Amazon (Seattle, Washington).

- rag 2.5/3: r1 **1** · r2 **0.5** Amazon only, missed Microsoft · r3 **1**
- graph 3/3: g1 **1** (graph Success) · g2 **1** (graph Success) · g3 **1** (graph Success)
- both 3/3: b1 **1** (graph Success) · b2 **1** (graph Success) · b3 **1** (graph Success)

### P5 (pattern) Several of the eight have commercial paper programs, and most had none outstanding at the end of the year. Which company did have commercial paper outstanding at its fiscal year end, and how much?
Key: Apple, $2.0 billion (September 26, 2026). Alphabet, Amazon, AMD, Intel and Nvidia had none outstanding; Meta and Microsoft don't describe a program of their own.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 0/3: g1 **0** could not determine (graph Success) · g2 **0** (graph Success) · g3 **0** (graph Success)
- both 2/3: b1 **1** (graph Success) · b2 **0** could not determine (graph Success) · b3 **1** (graph Success)

### P6 (pattern) Which of the eight companies use a 52- or 53-week fiscal year instead of ending their year on the same calendar date every year?
Key: Apple, Nvidia, AMD and Intel. (Microsoft ends June 30; Alphabet, Amazon and Meta end December 31.)

- rag 2.5/3: r1 **1** · r2 **0.5** three of four, missed Nvidia · r3 **1**
- graph 0/3: g1 **0** graph empty (graph EmptyResults) · g2 **0** graph empty (graph EmptyResults) · g3 **0** graph empty (graph EmptyResults)
- both 2/3: b1 **1** (graph Success) · b2 **1** graph empty, found it in the text (graph EmptyResults) · b3 **0** (graph EmptyResults)

### H1 (shared) Which chip foundries do both Nvidia and AMD say they use to make their products?
Key: TSMC and Samsung (Samsung Electronics). AMD also names GlobalFoundries and UMC; Nvidia doesn't.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 1/3: g1 **0.5** Samsung only (graph Success) · g2 **0** Samsung but would not confirm (graph Success) · g3 **0.5** Samsung only (graph Success)
- both 2/3: b1 **1** (graph Success) · b2 **0.5** concluded Samsung only (graph Success) · b3 **0.5** concluded Samsung only (graph Success)

### H2 (shared) Which city is home to the principal executive offices of more than one of the eight companies, and which companies are they?
Key: Santa Clara, California: Nvidia, AMD and Intel.

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 1.5/3: g1 **0.5** AMD + Intel, missed Nvidia (graph Success) · g2 **0.5** missed Nvidia (graph Success) · g3 **0.5** missed Nvidia (graph Success)
- both 2/3: b1 **1** (graph Success) · b2 **0.5** missed Nvidia (graph Success) · b3 **0.5** missed Nvidia (graph Success)

### H3 (shared) Which AI company do both Amazon and Meta name in their annual reports?
Key: Anthropic. (Amazon: its investments in Anthropic's convertible notes, $2.7 billion in 2025. Meta: a copyright lawsuit, Carreyrou et al. v. Anthropic PBC.)

- rag 3/3: r1 **1** Anthropic, could not show Amazon's line · r2 **1** Anthropic, cites Meta only · r3 **1** Anthropic, cites Meta only
- graph 0/3: g1 **0** graph empty (graph EmptyResults) · g2 **0** graph empty (graph EmptyResults) · g3 **0** graph empty (graph EmptyResults)
- both 3/3: b1 **1** Anthropic, Meta only (graph EmptyResults) · b2 **1** (graph EmptyResults) · b3 **1** (graph EmptyResults)

### H4 (shared) Which of the other companies among the eight are named as competitors by both Nvidia and Intel?
Key: AMD, Alphabet (Google), Amazon and Microsoft. (Intel also names Apple and Meta; Nvidia never mentions either.)

- rag 1.5/3: r1 **0.5** AMD Amazon Microsoft + Alphabet maybe, added Broadcom Qualcomm Samsung (not among the eight) · r2 **0.5** missed Alphabet, added Broadcom · r3 **0.5** AMD only of the eight, added Broadcom Qualcomm Samsung
- graph 1.5/3: g1 **0.5** AMD Amazon Microsoft, missed Alphabet, added Broadcom Samsung (graph Success) · g2 **0.5** same (graph Success) · g3 **0.5** same (graph Success)
- both 1.5/3: b1 **0.5** same (graph Success) · b2 **0.5** same (graph Success) · b3 **0.5** same (graph Success)

### H5 (shared) Which AI company is named in the annual reports of Microsoft, Nvidia and AMD, and do any of the other five companies name it?
Key: OpenAI. None of the other five (Alphabet, Amazon, Apple, Meta, Intel) mention it. (Microsoft: long-term strategic partnership since 2019; Nvidia: finalizing an investment and partnership agreement; AMD: agreement to deploy 6 gigawatts of AMD GPUs.)

- rag 1.5/3: r1 **0.5** OpenAI, other five not answered · r2 **0.5** OpenAI, other five not answered · r3 **0.5** OpenAI, other five not answered
- graph 0.5/3: g1 **0** graph empty (graph EmptyResults) · g2 **0.5** OpenAI, said Nvidia doesn't name it (graph Success) · g3 **0** graph empty (graph EmptyResults)
- both 1/3: b1 **0.5** OpenAI, could not verify Nvidia or the five (graph EmptyResults) · b2 **0** named Intel (graph Success) · b3 **0.5** OpenAI, other five not answered (graph EmptyResults)

### H6 (shared) Nvidia and Intel both say a war near one country could disrupt their own operations there. Which country is it?
Key: Israel. (Nvidia: about 6,000 employees in the region; Intel: a production fab in Israel.)

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 2/3: g1 **0** could not determine (graph Success) · g2 **1** (graph Success) · g3 **1** (graph Success)
- both 3/3: b1 **1** (graph Success) · b2 **1** HTTP 206 answer counted (HTTP 206; graph AttemptLimitExceeded) · b3 **1** (graph EmptyResults)

### G1 (gap) Which of the eight companies do not have their common stock listed on Nasdaq?
Key: None. All eight list their common stock on Nasdaq. (Intel mentions the New York Stock Exchange only about its own investments.)

- rag 1.5/3: r1 **0.5** none for six, could not verify two · r2 **0.5** none for seven, could not verify Amazon · r3 **0.5** none for six, could not verify two
- graph 3/3: g1 **1** (graph Success) · g2 **1** (graph Success) · g3 **1** (graph Success)
- both 2/3: b1 **1** (graph Success) · b2 **0** could not determine (graph Success) · b3 **1** (graph Success)

### G2 (gap) Nvidia, AMD and Intel all discuss chip foundries. Which of the three never mentions GlobalFoundries?
Key: Nvidia. (AMD relies on GlobalFoundries; Intel names it as a foundry competitor.)

- rag 3/3: r1 **1** · r2 **1** · r3 **1**
- graph 0/3: g1 **0** said all three (graph Success) · g2 **0** said all three (graph Success) · g3 **0** said all three (graph Success)
- both 3/3: b1 **1** (graph EmptyResults) · b2 **1** (graph Success) · b3 **1** (graph Success)

### G3 (gap) Which of the eight companies never mention TSMC (Taiwan Semiconductor Manufacturing Company) in their annual reports?
Key: Alphabet, Amazon, Apple, Meta and Microsoft. (Only AMD, Intel and Nvidia mention it.)

- rag 0/3: r1 **0** confirmed the three that mention it, would not name the rest · r2 **0** same · r3 **0** same
- graph 0.5/3: g1 **0.5** the five + Nvidia (wrong) (graph Success) · g2 **0** could not name them (graph Success) · g3 **0** (graph Success)
- both 1.5/3: b1 **1** (graph Success) · b2 **0** listed ASML Broadcom etc (graph Success) · b3 **0.5** the five + Nvidia (wrong) (graph Success)

### G4 (gap) Nvidia names Huawei as a competitor. Which of the other seven companies mention Huawei at all?
Key: None. Only Nvidia's report mentions Huawei.

- rag 2.5/3: r1 **1** · r2 **1** · r3 **0.5** none for four, could not check three
- graph 3/3: g1 **1** (graph Success) · g2 **1** (graph Success) · g3 **1** (graph Success)
- both 3/3: b1 **1** (graph Success) · b2 **1** (graph Success) · b3 **1** (graph Success)

### G5 (gap) Which of the eight companies never mention Microsoft by name in their annual reports?
Key: Alphabet, Amazon, Apple and Meta. (AMD, Intel and Nvidia mention Microsoft.)

- rag 0/3: r1 **0** would not answer · r2 **0** would not answer · r3 **0** would not answer
- graph 1.5/3: g1 **0.5** the four + Micron (not one of the eight) (graph Success) · g2 **0.5** same (graph Success) · g3 **0.5** same (graph Success)
- both 1.5/3: b1 **0.5** the four + Qualcomm (graph Success) · b2 **0.5** the four + Micron (graph Success) · b3 **0.5** three of four + Qualcomm Broadcom (graph Success)

### G6 (gap) Microsoft, Alphabet and Amazon all run large cloud businesses. Which of the three name at least one of the other two in their annual reports?
Key: None of them. Microsoft never names Amazon, AWS, Google or Alphabet; Alphabet never names Microsoft, Azure or Amazon; Amazon never names Microsoft, Azure, Google or Alphabet.

- rag 1/3: r1 **0.5** none confirmed, hedged · r2 **0.5** none established, hedged · r3 **0** insufficient to determine
- graph 0/3: g1 **0** graph empty (graph EmptyResults) · g2 **0** graph empty (graph EmptyResults) · g3 **0** graph empty (graph EmptyResults)
- both 1/3: b1 **0** HTTP 206, could not determine (HTTP 206; graph AttemptLimitExceeded) · b2 **1** none of them (graph EmptyResults) · b3 **0** could not determine (graph EmptyResults)

