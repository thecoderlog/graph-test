#!/usr/bin/env python3
"""Week 31 kit v2: plain RAG vs Foundry IQ entity graph vs both, on eight 10-K filings.

Needs the Azure CLI (`az login`) and Python 3, standard library only. Set the KG_* names first (README).
  python3 kg31.py prep              docs/text/*.txt -> docs/tagged/*.txt (a [Source: company 10-K] line every ~1,000 characters)
  python3 kg31.py setup             upload docs/tagged to container filings2, build the v2 RAG source, then the v2 graph source
                                    (ontology-v2.json), then three knowledge bases: rag, graph, both (timed)
  python3 kg31.py ask [N] [sides]   every question in questions.json N times (default 3) on each side (default rag,graph,both).
                                    Order: run 1 rag, run 1 graph, run 1 both, run 2 rag ... with a 65 s gap between blocks so
                                    Azure Monitor can tell the blocks apart. Safe to re-run: skips answers it already has.
  python3 kg31.py report            tokens and dollars per side + word-match hints -> captures/runs/full/SUMMARY.md
  python3 kg31.py usage             model tokens per build and per ask block from Azure Monitor (also re-checks the probe)
  python3 kg31.py gql v1|v2 NAME|"MATCH ..."   run one GQL query on a graph (for the screens) -> captures/runs/full/gql-*.json
  python3 kg31.py status            what exists on the service
  python3 kg31.py teardown [v1|v2|smoke|all]   delete knowledge bases + sources (the Search service itself stays)
Set KG31_FAKE=http://127.0.0.1:PORT to run against a stand-in server (cloud test).
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
from datetime import datetime, timezone, timedelta

HERE = Path(__file__).resolve().parent
SCENE = HERE
DOCS, TAGGED = SCENE / "docs" / "text", SCENE / "docs" / "tagged"
OUT1 = HERE / "out" / "round1"               # an earlier round, optional
OUT = HERE / "out"                            # your run (my run is in results/)
API = "2026-11-01-preview"
E = os.environ.get
RG, SEARCH, STORAGE = E("KG_RG", "rg-kg31"), E("KG_SEARCH", "kg31-search"), E("KG_STORAGE", "")   # your resource group, Search service, storage account
CONTAINER1, CONTAINER = "filings", "filings2"
AOAI_RG, AOAI_NAME = E("KG_AOAI_RG", ""), E("KG_AOAI_NAME", "")   # the Foundry / Azure OpenAI resource with both deployments
AOAI = f"https://{AOAI_NAME}.openai.azure.com"
CHAT, EMB = E("KG_CHAT", "gpt-5.6-luna"), E("KG_EMB", "text-embedding-3-small")   # deployment names
KS = {"rag2": "kg31-rag2-ks", "graph2": "kg31-graph2-ks"}
SIDES = {"rag": ("kg31-rag2-kb", ["rag2"]), "graph": ("kg31-graph2-kb", ["graph2"]), "both": ("kg31-both-kb", ["rag2", "graph2"])}
V1 = {"kb": ["kg31-rag-kb", "kg31-graph-kb"], "ks": ["kg31-rag-ks", "kg31-graph-ks"], "graph": "kg31-graph-ks"}
SMOKE = {"kb": ["smoke-kb"], "ks": ["smoke-ks"]}
FAKE = os.environ.get("KG31_FAKE")
PRICE = {"in": 0.20, "cached": 0.02, "out": 1.20, "reason": 0.022, "emb": 0.022}  # $/1M tokens, read 2026-11-27 (azure-check.md)
CAP_ASK_USD = 12.0      # ask stops if its own estimated model spend passes this (the probe was about $0.01 a question)
GAP_SECONDS = 65
COMPANY = {"alphabet": "Alphabet Inc.", "amazon": "Amazon.com, Inc.", "amd": "Advanced Micro Devices, Inc. (AMD)", "apple": "Apple Inc.",
           "intel": "Intel Corporation", "meta": "Meta Platforms, Inc.", "microsoft": "Microsoft Corporation", "nvidia": "NVIDIA Corporation"}
MONTHS = "January February March April May June July August September October November December".split()

def now(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def sleep(s): time.sleep(0 if FAKE else s)

def az(*args, check=True):
    r = subprocess.run(["az", *args, "-o", "json"], capture_output=True, text=True)
    if r.returncode:
        if check: sys.exit("az failed: " + " ".join(args[:4]) + "\n" + r.stderr[-800:])
        return None
    return json.loads(r.stdout or "null")

_ctx = {}
def ctx():
    if not _ctx:
        if FAKE:
            _ctx.update(ep=FAKE, key="fake", storage_id="/subscriptions/x/resourceGroups/rg-kg31/providers/Microsoft.Storage/storageAccounts/" + STORAGE, aoai_id="/x")
        else:
            _ctx["ep"] = f"https://{SEARCH}.search.windows.net"
            _ctx["key"] = az("search", "admin-key", "show", "-g", RG, "--service-name", SEARCH)["primaryKey"]
            _ctx["storage_id"] = az("storage", "account", "show", "-g", RG, "-n", STORAGE)["id"]
            _ctx["aoai_id"] = az("cognitiveservices", "account", "show", "-g", AOAI_RG, "-n", AOAI_NAME)["id"]
    return _ctx

def rest(method, path, body=None, ok=(200, 201, 204), timeout=300):
    c = ctx(); url = f"{c['ep']}/{path}{'&' if '?' in path else '?'}api-version={API}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"api-key": c["key"], "Content-Type": "application/json"})
    t = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            txt = r.read().decode(); code = r.status
    except urllib.error.HTTPError as e:
        txt = e.read().decode(); code = e.code
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        txt = json.dumps({"network_error": str(e)}); code = 599
    secs = round(time.time() - t, 2)
    try: js = json.loads(txt) if txt else {}
    except ValueError: js = {"raw": txt[:2000]}
    if code not in ok: js = {"_error": code, **(js if isinstance(js, dict) else {"body": js})}
    return code, js, secs

def model(dep):
    return {"kind": "azureOpenAI", "azureOpenAIParameters": {"resourceUri": AOAI, "deploymentId": dep, "modelName": dep}}

# ---------- prep: say which company every passage is from ----------
def header_for(path):
    co, date = path.stem.split("-10k-")
    y, m, d = (int(x) for x in date.split("-"))
    return f"[Source: {COMPANY[co]} 10-K for fiscal year ended {MONTHS[m-1]} {d}, {y}]"

def pieces(line, size=1000):
    """Split a very long line at sentence (else cell, else word) boundaries; the words stay as they were."""
    out = []
    while len(line) > size:
        cut = max(line.rfind(". ", 0, size), line.rfind(" | ", 0, size), line.rfind(" ", 0, size))
        if cut <= 0: cut = size
        else: cut += 1
        out.append(line[:cut]); line = line[cut:].lstrip(" ")
    out.append(line)
    return out

def tag_text(text, header, every=1000):
    out, since = [header], 0
    for line in text.split("\n"):
        for p in pieces(line, every):
            if since and since + len(p) > every:
                out.append(header); since = 0
            out.append(p); since += len(p) + 1
    return "\n".join(out) + "\n"

def prep():
    files = sorted(DOCS.glob("*.txt"))
    if len(files) != 8: sys.exit(f"expected 8 text files in {DOCS}, found {len(files)}")
    TAGGED.mkdir(parents=True, exist_ok=True); rep = []
    for f in files:
        src = f.read_text(); h = header_for(f); out = tag_text(src, h)
        # the only change is added header lines: removing them gives the text back (whitespace aside)
        back = "\n".join(l for l in out.split("\n") if l != h)
        assert re.sub(r"\s+", "", back) == re.sub(r"\s+", "", src), f
        (TAGGED / f.name).write_text(out)
        rep.append({"file": f.name, "header": h, "chars_before": len(src), "chars_after": len(out), "headers": out.count(h + "\n")})
        log(f.name, f"{len(src):,} -> {len(out):,} chars, {rep[-1]['headers']} header lines")
    OUT.mkdir(parents=True, exist_ok=True); (OUT / "prep.json").write_text(json.dumps(rep, indent=1))
    b = sum(r["chars_before"] for r in rep); a = sum(r["chars_after"] for r in rep)
    log(f"prep done: {b:,} -> {a:,} chars (+{(a-b)/b:.1%}) in docs/tagged/")

# ---------- setup ----------
def ks_body(name, graph, par=8):
    p = {"connectionString": f"ResourceId={ctx()['storage_id']}", "containerName": CONTAINER,
         "ingestionParameters": {"disableImageVerbalization": True, "contentExtractionMode": "minimal", "embeddingModel": model(EMB)}}
    if graph:   # the graph needs the chat model for extraction; plain RAG must not set it (probe, 09:24 UTC)
        p["ingestionParameters"]["chatCompletionModel"] = model(CHAT)
        onto = json.loads((HERE / "ontology-v2.json").read_text())
        p["graphExtraction"] = {"graphName": "filings2", "pageDegreeOfParallelism": par,
                                "ontology": {"kind": "inline", "name": "tenk-v2", "value": json.dumps(onto)}}
    return {"name": name, "kind": "azureBlob", "description": "Eight 10-K annual reports, tagged (week 31 full run).", "azureBlobParameters": p}

KB_INSTR = {
    "rag": None,   # Microsoft's baseline: a plain knowledge base, no instructions (same as the probe)
    "graph": ("Use graph_search for questions that count, compare, rank or connect facts across companies. "
              "If the graph returns no rows or too few, search the source text before answering: an empty graph result "
              "does not mean the filings don't mention it. Use the source text when a single fact is enough."),
    "both": (f"{KS['rag2']} holds the full text of the eight annual reports. {KS['graph2']} holds the same text plus an entity graph of it. "
             "Use graph_search for questions that count, compare, rank or connect facts across companies, and use text search for "
             "single facts and to check any list the graph gives. An empty graph result does not mean the filings don't mention it."),
}

def kb_body(side):
    kb, srcs = SIDES[side]
    b = {"name": kb, "knowledgeSources": [{"name": KS[s]} for s in srcs], "models": [model(CHAT)],
         "outputMode": "answerSynthesis", "retrievalReasoningEffort": {"kind": "low"}}
    if KB_INSTR[side]: b["retrievalInstructions"] = KB_INSTR[side]
    return b

def wait_sync(ks, poll=20, limit=4 * 3600):
    t0 = time.time(); st = {}
    while time.time() - t0 < limit:
        code, st, _ = rest("GET", f"knowledgesources('{ks}')/status")
        last, cur = st.get("lastSynchronizationState"), st.get("currentSynchronizationState")
        if code == 200 and last and last.get("endTime") and not cur:
            return st, round(time.time() - t0)
        log(ks, "building", "(%d min)" % ((time.time() - t0) // 60), json.dumps(cur)[:160] if cur else "")
        time.sleep(poll if not FAKE else 0.2)
    return st, round(time.time() - t0)

def put_ks(key):
    name = KS[key]; graph = key.startswith("graph")
    code, js, secs = rest("PUT", f"knowledgesources('{name}')", ks_body(name, graph))
    if graph and code == 400 and "arallelism" in json.dumps(js):
        log("pageDegreeOfParallelism 8 refused, using 4 (as in the probe)")
        code, js, secs = rest("PUT", f"knowledgesources('{name}')", ks_body(name, graph, 4))
    (OUT / f"{key}-ks-create.json").write_text(json.dumps(js, indent=1))
    if code not in (200, 201): sys.exit(f"{name}: HTTP {code}\n{json.dumps(js)[:1500]}")
    return secs

def setup():
    OUT.mkdir(parents=True, exist_ok=True)
    if len(list(TAGGED.glob("*.txt"))) != 8: prep()
    if not FAKE:
        log("container", CONTAINER, "+ upload docs/tagged")
        subprocess.run(["az", "storage", "container", "create", "--account-name", STORAGE, "-n", CONTAINER, "--auth-mode", "key", "-o", "none"], check=True)
        subprocess.run(["az", "storage", "blob", "upload-batch", "--account-name", STORAGE, "-d", CONTAINER, "-s", str(TAGGED),
                        "--pattern", "*.txt", "--overwrite", "--auth-mode", "key", "-o", "none"], check=True)
    rec = json.loads((OUT / "build-v2.json").read_text()) if (OUT / "build-v2.json").exists() else {}
    for key in ("rag2", "graph2"):          # one after the other, so the graph build's model tokens stand alone
        name = KS[key]
        if rec.get(key, {}).get("errors") == 0 and rec[key].get("sync"):
            log(name, "already built, skipping"); continue
        start = now(); log("creating", name)
        secs = put_ks(key)
        st, waited = wait_sync(name)
        (OUT / f"{key}-ks-status.json").write_text(json.dumps(st, indent=1))
        code, full, _ = rest("GET", f"knowledgesources('{name}')"); (OUT / f"{key}-ks.json").write_text(json.dumps(full, indent=1))
        last = st.get("lastSynchronizationState") or {}
        rec[key] = {"start_utc": start, "end_utc": now(), "wall_seconds": waited + round(secs), "sync": last,
                    "errors": len(last.get("errors") or []) + (last.get("itemsUpdatesFailed") or 0),
                    "graphStatistics": st.get("graphStatistics"), "createdResources": (full.get("azureBlobParameters") or {}).get("createdResources")}
        (OUT / "build-v2.json").write_text(json.dumps(rec, indent=1))
        log(name, "ready in", rec[key]["wall_seconds"], "s;", last.get("itemsUpdatesProcessed"), "files,", rec[key]["errors"], "errors")
    bad = []
    for side in SIDES:
        kb = SIDES[side][0]
        code, js, _ = rest("PUT", f"knowledgebases('{kb}')", kb_body(side))
        (OUT / f"{side}-kb-create.json").write_text(json.dumps(js, indent=1))
        if code in (200, 201): log("knowledge base", kb, "ok")
        else: bad.append(side); log(f"knowledge base {kb}: HTTP {code}", json.dumps(js)[:1200])
    if bad: sys.exit(f"setup: {', '.join(bad)} knowledge base(s) not created (error above, also in captures/runs/full/*-kb-create.json). "
                     f"Paste it in the Claude thread; the other sides can still run: python3 kg31.py ask 3 {','.join(s for s in SIDES if s not in bad)}")
    log("setup done -> captures/runs/full/build-v2.json. Next: python3 kg31.py ask")

# ---------- ask ----------
def tokens(activity):
    """Every model token in the response, including the graph query writer's, which sits inside graphSearchArguments
    (the probe's count missed it)."""
    t = {"plan_in": 0, "plan_out": 0, "gql_in": 0, "gql_out": 0, "synth_in": 0, "synth_out": 0, "other_in": 0, "other_out": 0,
         "reason": 0, "steps": [], "sources": [], "graph": []}
    for a in activity or []:
        typ = a.get("type"); i, o = a.get("inputTokens") or 0, a.get("outputTokens") or 0
        g = a.get("graphSearchArguments") or {}
        gi, go = g.get("inputTokens") or 0, g.get("outputTokens") or 0
        if typ == "modelQueryPlanning": t["plan_in"] += i; t["plan_out"] += o
        elif typ == "modelAnswerSynthesis": t["synth_in"] += i; t["synth_out"] += o
        else: t["other_in"] += i; t["other_out"] += o
        t["gql_in"] += gi; t["gql_out"] += go
        t["reason"] += a.get("reasoningTokens") or 0
        if a.get("knowledgeSourceName"): t["sources"].append(f"{typ}:{a['knowledgeSourceName']}")
        if typ == "graphSearch": t["graph"].append({"outcome": g.get("outcome"), "attempts": g.get("attempts"), "rows": a.get("count")})
        t["steps"].append({"type": typ, "in": i + gi, "out": o + go, "ms": a.get("elapsedMs"), "ks": a.get("knowledgeSourceName")})
    t["in"] = t["plan_in"] + t["gql_in"] + t["synth_in"] + t["other_in"]
    t["out"] = t["plan_out"] + t["gql_out"] + t["synth_out"] + t["other_out"]
    t["usd"] = round((t["in"] * PRICE["in"] + t["out"] * PRICE["out"] + t["reason"] * PRICE["reason"]) / 1e6, 6)
    return t

def answer_text(js):
    try: return "\n".join(c.get("text", "") for c in js["response"][0]["content"])
    except (KeyError, IndexError, TypeError): return ""

def retrieve(kb, q):
    body = {"messages": [{"role": "user", "content": [{"type": "text", "text": q}]}]}
    for wait in (0, 20, 60, 120):
        sleep(wait)
        code, js, secs = rest("POST", f"knowledgebases('{kb}')/retrieve", body)
        if code == 200 or (code < 500 and code != 429): break
        log("  retry after HTTP", code)
    return code, js, secs

def ask(n=3, sides=("rag", "graph", "both")):
    OUT.mkdir(parents=True, exist_ok=True)
    qs = json.loads((HERE / "questions.json").read_text())
    path, bpath = OUT / "answers.jsonl", OUT / "blocks.json"
    done, spent = set(), 0.0
    if path.exists():
        for l in path.read_text().splitlines():
            r = json.loads(l)
            if r["http"] == 200: done.add((r["id"], r["side"], r["run"]))
    blocks = json.loads(bpath.read_text()) if bpath.exists() else []
    raw = OUT / "raw"; raw.mkdir(exist_ok=True)
    for side in list(sides):
        code, _, _ = rest("GET", f"knowledgebases('{SIDES[side][0]}')")
        if code != 200: log(f"side {side}: knowledge base {SIDES[side][0]} not found (HTTP {code}), skipping it"); sides = tuple(x for x in sides if x != side)
    first = True
    if blocks and not FAKE:   # a block from an earlier session ended moments ago: keep the Monitor minutes apart
        ago = (datetime.now(timezone.utc) - _t(blocks[-1]["end_utc"])).total_seconds()
        if ago < GAP_SECONDS: sleep(GAP_SECONDS - ago)
    with path.open("a") as f:
        for run in range(1, n + 1):
            for side in sides:
                todo = [q for q in qs if (q["id"], side, run) not in done]
                if not todo: continue
                if not first: log(f"gap {GAP_SECONDS} s (keeps the Azure Monitor minutes of each block apart)"); sleep(GAP_SECONDS)
                first = False
                kb = SIDES[side][0]; blk = {"side": side, "run": run, "start_utc": now(), "questions": len(todo)}
                log(f"block: run {run}, side {side} ({kb}), {len(todo)} questions")
                for q in todo:
                    code, js, secs = retrieve(kb, q["q"])
                    (raw / f"{q['id']}-{side}-{run}.json").write_text(json.dumps(js, indent=1))
                    t = tokens(js.get("activity"))
                    rec = {"id": q["id"], "cls": q["cls"], "side": side, "run": run, "http": code, "seconds": secs,
                           "answer": answer_text(js), "refs": len(js.get("references") or []),
                           "tokens_in": t["in"], "tokens_out": t["out"], "reason": t["reason"], "usd": t["usd"],
                           "split": {k: t[k] for k in ("plan_in", "plan_out", "gql_in", "gql_out", "synth_in", "synth_out", "other_in", "other_out")},
                           "graph": t["graph"], "sources": t["sources"], "steps": t["steps"],
                           "error": js.get("_error") and json.dumps(js)[:600], "utc": now()}
                    f.write(json.dumps(rec) + "\n"); f.flush(); spent += t["usd"]
                    log(q["id"], side, run, code, f"{secs}s", f"in {t['in']} (gql {t['gql_in']}) out {t['out']}",
                        (rec["answer"] or rec["error"] or "")[:80].replace("\n", " "))
                    if spent > CAP_ASK_USD: blk["end_utc"] = now(); blocks.append(blk); bpath.write_text(json.dumps(blocks, indent=1)); sys.exit(f"stopped: estimated spend ${spent:.2f} passed the ${CAP_ASK_USD} cap")
                blk["end_utc"] = now(); blocks.append(blk); bpath.write_text(json.dumps(blocks, indent=1))
    log(f"ask done (about ${spent:.2f} of model tokens this session) -> captures/runs/full/answers.jsonl. Next: python3 kg31.py report")

# ---------- report ----------
def hint(q, ans):
    a = ans.lower()
    hit = sum(1 for alts in q["must"] if any(x.lower() in a for x in alts))
    bad = [x for x in q.get("mustnot", []) if x in a]
    return f"{hit}/{len(q['must'])}" + (f" also names {','.join(bad)}" if bad else "")

def latest(rows):
    best = {}
    for r in rows:
        k = (r["id"], r["side"], r["run"])
        if k not in best or r["http"] == 200: best[k] = r
    return list(best.values())

def report():
    qs = {q["id"]: q for q in json.loads((HERE / "questions.json").read_text())}
    rows = latest([json.loads(l) for l in (OUT / "answers.jsonl").read_text().splitlines()])
    L = ["# Week 31 full run: answers (graded by hand against the key; 'hint' is a word match only)", "",
         "Tokens are every model token in the API's activity report, including the graph query writer (gql). $ = luna list price + reasoning tokens.", "",
         "| side | answers | errors | plan in | gql in | answer-model in | out | all in | reasoning | $ per answer | s | graph used | graph empty |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for side in SIDES:
        rs = [r for r in rows if r["side"] == side and r["http"] == 200]
        if not rs: continue
        m = lambda k: sum(r["split"][k] for r in rs) / len(rs)
        used = sum(1 for r in rs if r["graph"]); empty = sum(1 for r in rs if r["graph"] and all(g["outcome"] == "EmptyResults" for g in r["graph"]))
        L.append(f"| {side} | {len(rs)} | {sum(1 for r in rows if r['side']==side and r['http']!=200)} | {m('plan_in'):,.0f} | {m('gql_in'):,.0f} | "
                 f"{m('synth_in'):,.0f} | {sum(r['tokens_out'] for r in rs)/len(rs):,.0f} | {sum(r['tokens_in'] for r in rs)/len(rs):,.0f} | "
                 f"{sum(r['reason'] for r in rs)/len(rs):,.0f} | ${sum(r['usd'] for r in rs)/len(rs):.4f} | {sum(r['seconds'] for r in rs)/len(rs):.1f} | {used} | {empty} |")
    L += ["", "## Word-match hints by class (not grades)", "", "| class | " + " | ".join(SIDES) + " |", "|---|" + "---|" * len(SIDES)]
    for cls in dict.fromkeys(q["cls"] for q in qs.values()):
        cells = []
        for side in SIDES:
            rs = [r for r in rows if r["side"] == side and r["cls"] == cls and r["http"] == 200]
            full = sum(1 for r in rs if hint(qs[r["id"]], r["answer"]).split(" ")[0].split("/")[0] == hint(qs[r["id"]], r["answer"]).split(" ")[0].split("/")[1] and "also" not in hint(qs[r["id"]], r["answer"]))
            cells.append(f"{full}/{len(rs)}")
        L.append(f"| {cls} | " + " | ".join(cells) + " |")
    L.append("")
    for qid, q in qs.items():
        L += [f"## {qid} ({q['cls']}) {q['q']}", f"Key: {q['key']}", ""]
        for r in sorted([r for r in rows if r["id"] == qid], key=lambda r: (r["run"], list(SIDES).index(r["side"]))):
            g = ",".join(x["outcome"] or "?" for x in r["graph"]) or "no graph"
            L.append(f"- {r['side']} run {r['run']} ({r['http']}, {r['seconds']} s, {r['tokens_in']:,} in, {g}, hint {hint(q, r['answer'])}): "
                     + (r["answer"] or r["error"] or "(empty)").replace("\n", " ")[:900])
        L.append("")
    (OUT / "SUMMARY.md").write_text("\n".join(L)); print("\n".join(L[:9])); log("-> captures/runs/full/SUMMARY.md")

# ---------- usage (Azure Monitor) ----------
def _t(s): return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
def _iso(d): return d.strftime("%Y-%m-%dT%H:%M:%SZ")

def monitor(start, end, dep):
    a = _t(start).replace(second=0); b = _t(end).replace(second=0) + timedelta(minutes=1) - timedelta(seconds=1)
    m = az("monitor", "metrics", "list", "--resource", ctx()["aoai_id"], "--metrics", "ProcessedPromptTokens", "GeneratedTokens",
           "--filter", f"ModelDeploymentName eq '{dep}'", "--start-time", _iso(a), "--end-time", _iso(b), "--interval", "PT1M", "--aggregation", "Total")
    return {x["name"]["value"]: sum((d.get("total") or 0) for ts in x["timeseries"] for d in ts["data"]) for x in m["value"]}

def usage():
    if FAKE: log("fake mode: no Azure Monitor"); return
    res = {"builds": {}, "blocks": [], "probe_ask": None}
    b = json.loads((OUT / "build-v2.json").read_text())
    for key, r in b.items():
        u = monitor(r["start_utc"], r["end_utc"], CHAT); e = monitor(r["start_utc"], r["end_utc"], EMB)
        p, g = u.get("ProcessedPromptTokens", 0), u.get("GeneratedTokens", 0)
        res["builds"][key] = {"luna_prompt": p, "luna_generated": g, "embedding": e.get("ProcessedPromptTokens", 0),
                              "usd_at_list": round((p * PRICE["in"] + g * PRICE["out"] + e.get("ProcessedPromptTokens", 0) * PRICE["emb"]) / 1e6, 4)}
        log(key, "build:", f"luna {p:,.0f} prompt / {g:,.0f} generated, embeddings {e.get('ProcessedPromptTokens', 0):,.0f}, about ${res['builds'][key]['usd_at_list']}")
    rows = latest([json.loads(l) for l in (OUT / "answers.jsonl").read_text().splitlines()]) if (OUT / "answers.jsonl").exists() else []
    for blk in json.loads((OUT / "blocks.json").read_text()) if (OUT / "blocks.json").exists() else []:
        u = monitor(blk["start_utc"], blk["end_utc"], CHAT)
        mine = [r for r in rows if r["side"] == blk["side"] and r["run"] == blk["run"] and blk["start_utc"] <= r["utc"] <= blk["end_utc"]]
        api_in = sum(r["tokens_in"] for r in mine); api_out = sum(r["tokens_out"] for r in mine)
        d = {**blk, "monitor_prompt": u.get("ProcessedPromptTokens", 0), "monitor_generated": u.get("GeneratedTokens", 0), "api_in": api_in, "api_out": api_out}
        res["blocks"].append(d)
        log(f"run {blk['run']} {blk['side']}: Monitor {d['monitor_prompt']:,.0f} in / {d['monitor_generated']:,.0f} out; API report {api_in:,} / {api_out:,}")
    p1 = OUT1 / "answers.jsonl"   # the probe: was the graph query writer billed? (the probe's count left it out)
    if p1.exists():
        pr = [json.loads(l) for l in p1.read_text().splitlines()]
        s = _iso(_t(min(r["utc"] for r in pr)) - timedelta(seconds=20)); e = max(r["utc"] for r in pr)
        u = monitor(s, e, CHAT); raw = OUT1 / "raw"; tin = tout = 0
        for fjs in raw.glob("*.json"):
            t = tokens(json.loads(fjs.read_text()).get("activity")); tin += t["in"]; tout += t["out"]
        res["probe_ask"] = {"start": s, "end": e, "monitor_prompt": u.get("ProcessedPromptTokens", 0), "monitor_generated": u.get("GeneratedTokens", 0),
                            "api_all_in": tin, "api_all_out": tout, "probe_kit_counted_in": sum(r["tokens_in"] for r in pr)}
        log(f"probe ask {s}..{e}: Monitor {res['probe_ask']['monitor_prompt']:,.0f} in; API all steps {tin:,}; probe kit counted {res['probe_ask']['probe_kit_counted_in']:,}")
    (OUT / "usage-v2.json").write_text(json.dumps(res, indent=1))
    log("-> captures/runs/full/usage-v2.json (metrics can lag 5-10 min; run again later if a number is 0)")

# ---------- gql (screens) ----------
GQL = {
    "v1": {"segments": "MATCH (c:`Company`)-[:`hasSegment`]->(s:`Segment`) RETURN c.name AS company, s.name AS segment LIMIT 40",
           "suppliers": "MATCH (c:`Company`)-[:`usesSupplier`]->(s:`Company`) RETURN c.name AS company, s.name AS supplier LIMIT 40"},
    "v2": {"segments": "MATCH (c:`Company`)-[:`hasSegment`]->(s:`Segment`) RETURN c.name AS company, s.name AS segment LIMIT 60",
           "foundries": "MATCH (c:`Company`)-[:`usesFoundry`]->(f:`Company`) RETURN c.name AS company, f.name AS foundry LIMIT 40",
           "auditors": "MATCH (c:`Company`)-[:`auditedBy`]->(a:`AuditFirm`) RETURN c.name AS company, a.name AS auditor LIMIT 40",
           "competitors": "MATCH (c:`Company`)-[:`competesWith`]->(x:`Company`) WHERE c.name CONTAINS 'NVIDIA' RETURN c.name AS company, x.name AS competitor LIMIT 60"},
}
def gql(ver, what):
    ks = V1["graph"] if ver == "v1" else KS["graph2"]
    code, full, _ = rest("GET", f"knowledgesources('{ks}')")
    gi = ((full.get("azureBlobParameters") or {}).get("createdResources") or {}).get("graphIndex") or f"{ks}-graph-index"
    q = GQL.get(ver, {}).get(what, what)
    code, js, secs = rest("POST", f"indexes('{gi}')/docs/search.graph", {"gql": q})
    OUT.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^a-z0-9]+", "-", what.lower())[:30].strip("-")
    (OUT / f"gql-{ver}-{name}.json").write_text(json.dumps({"query": q, "graphIndex": gi, "http": code, "response": js}, indent=1))
    rows = js.get("value") or []
    log(f"{ver} {gi}: HTTP {code}, {len(rows)} rows, {secs} s -> captures/runs/full/gql-{ver}-{name}.json")
    for r in rows[:15]: print("   ", {k: v for k, v in r.items() if not k.startswith("@")})
    if code != 200: print(json.dumps(js)[:800])

# ---------- status / teardown ----------
def status():
    for kind in ("knowledgesources", "knowledgebases"):
        code, js, _ = rest("GET", f"{kind}?$select=name"); print(kind, code, [x.get("name") for x in js.get("value", [])])
    code, js, _ = rest("GET", "indexes?$select=name"); print("indexes", code, [x.get("name") for x in js.get("value", [])])

def teardown(which="v2"):
    sets = {"v2": ([SIDES[s][0] for s in SIDES], list(KS.values())), "v1": (V1["kb"], V1["ks"]), "smoke": (SMOKE["kb"], SMOKE["ks"])}
    for w in (["v2", "v1", "smoke"] if which == "all" else [which]):
        kbs, kss = sets[w]
        for p in [f"knowledgebases('{k}')" for k in kbs] + [f"knowledgesources('{k}')" for k in kss]:
            code, js, _ = rest("DELETE", p, ok=(200, 204, 404)); log("delete", p, code)
    log("The Search service itself still bills about $2.42 a day. To stop that: az search service delete -g rg-kg31 -n kg31-search --yes")

if __name__ == "__main__":
    a = sys.argv[1:] or [""]
    cmd = a[0]
    if cmd == "prep": prep()
    elif cmd == "setup": setup()
    elif cmd == "ask": ask(int(a[1]) if len(a) > 1 else 3, tuple(a[2].split(",")) if len(a) > 2 else tuple(SIDES))
    elif cmd == "report": report()
    elif cmd == "usage": usage()
    elif cmd == "gql" and len(a) > 2: gql(a[1], a[2])
    elif cmd == "status": status()
    elif cmd == "teardown": teardown(a[1] if len(a) > 1 else "v2")
    else: sys.exit(__doc__)
