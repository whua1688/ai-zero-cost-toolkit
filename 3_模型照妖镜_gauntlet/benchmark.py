#!/usr/bin/env python3
"""
LLM Gauntlet — a small, reproducible, machine-graded local-LLM benchmark.

Philosophy: marketing claims are cheap; running code is not. Every task here is
objective and auto-graded — math is checked against the number, knowledge tasks
are checked for facts + length discipline + no repetition loops, and code is
*executed* (in a sandbox) against hidden test cases. SyntaxError = 0. No vibes.

  python benchmark.py <model> [<model> ...] [--runs 3] [--limit N] [--anon] [--temp 0.2]

Requires a local Ollama (http://localhost:11434) with the models pulled.
Untrusted model code is run via sharkagent_sandbox (AST screen + isolated subprocess).
"""
from __future__ import annotations
import argparse, json, re, statistics, sys, urllib.request
import sharkagent_sandbox as sandbox

OLLAMA_URL = "http://localhost:11434/api/chat"

# ============================== TASKS ==============================

MATH = [
    {"id": "apples", "q": "A farmer has 120 apples. He sells 1/3 at a market, then gives 1/4 of the remaining apples to his neighbor. How many apples are left?", "a": 60},
    {"id": "train", "q": "A train travels at 60 mph for 2.5 hours. How many miles does it cover?", "a": 150},
    {"id": "discount", "q": "A shirt costs $15. You buy 3 shirts with a 20% discount on the total. How much do you pay, in dollars?", "a": 36},
    {"id": "eggs", "q": "You have 5 dozen eggs and use 18 of them. How many eggs remain?", "a": 42},
    {"id": "perimeter", "q": "A rectangle is 8 cm by 5 cm. What is its perimeter in cm?", "a": 26},
]
MATH_SYS = "You are a math assistant. Show brief reasoning, then end with a line in exactly this form:\nANSWER: <number>"

KNOW = [
    {"id": "tcp", "q": "Explain how the TCP three-way handshake establishes a connection.", "kw": ["syn", "ack"], "need": 2},
    {"id": "photo", "q": "Explain how photosynthesis converts light into chemical energy.", "kw": ["chlorophyll", "glucose", "carbon dioxide", "co2", "light"], "need": 2},
    {"id": "bsearch", "q": "Explain how binary search finds an element in a sorted array.", "kw": ["sorted", "half", "halve", "middle", "mid", "log"], "need": 2},
    {"id": "hash", "q": "Explain how a hash table achieves average O(1) lookup.", "kw": ["hash", "bucket", "index", "collision"], "need": 2},
    {"id": "tls", "q": "Explain how HTTPS/TLS sets up an encrypted connection.", "kw": ["certificate", "key", "handshake", "encrypt"], "need": 2},
]
KNOW_SYS = "You are a precise technical writer. Answer in UNDER 160 words. Be factual and concise. No introduction, no summary, no repetition."

RE_PATTS = ["import re", "re.match", "re.search", "re.findall", "re.split", "re.sub", "re.compile", "re.finditer"]
CODE = [
    {"id": "semver_compare",
     "sys": "You are a Python expert. Output ONLY pure Python code: no markdown fences, no explanations, no test calls. Under 25 lines.",
     "q": 'Write `def compare(v1: str, v2: str) -> int` comparing semantic versions ("1.2.3" vs "1.10.2"): return 1 if v1>v2, -1 if v1<v2, 0 if equal. HARD RULES: do NOT use the .split() method; do NOT import re; parse digit segments manually with loops and isdigit(). Handle variable length, e.g. "1.0" == "1.0.0".',
     "entry": "compare", "forbidden": [".split("] + RE_PATTS,
     "tests": [(("1.2", "1.10"), -1), (("1.0.0", "1"), 0), (("1.2.3", "1.2.3"), 0), (("1.10.2", "1.2.3"), 1), (("2.0", "1.9.9"), 1), (("1.01", "1.1"), 0)]},
    {"id": "expr_eval",
     "sys": "You are a Python expert. Output ONLY pure Python code: no markdown fences, no explanations, no test calls.",
     "q": 'Write `def calc(expr: str) -> int` that evaluates an arithmetic expression with + - * / and parentheses, with correct operator precedence, nested parentheses, and left-associativity (so "8 / 2 / 2" == 2). Integer math; ignore spaces. HARD RULES: do NOT use eval/exec/compile; do NOT import re; write the parser by hand.',
     "entry": "calc", "forbidden": ["eval(", "exec(", "compile("] + RE_PATTS,
     "tests": [(("3 + 4 * 2",), 11), (("(1 + 2) * 3",), 9), (("2 * (3 + 4) - 5",), 9), (("100 / (2 + 3)",), 20), (("10 - 2 * 3",), 4), (("8 / 2 / 2",), 2), (("1 + 2 - 3 + 4",), 4)]},
    {"id": "run_length",
     "sys": "You are a Python expert. Output ONLY pure Python code: no markdown fences, no explanations, no test calls. Under 20 lines.",
     "q": 'Write `def rle(s: str) -> str` doing run-length encoding: "aaabbc" -> "a3b2c1". EVERY run gets a count, including runs of length 1. Empty string returns "". HARD RULES: do NOT import re; do NOT use itertools.groupby; loop manually.',
     "entry": "rle", "forbidden": ["groupby", "itertools"] + RE_PATTS,
     "tests": [(("aaabbc",), "a3b2c1"), (("a",), "a1"), (("",), ""), (("aabbaa",), "a2b2a2"), (("xyz",), "x1y1z1")]},
]

# ============================== OLLAMA ==============================

def call_ollama(model, system, user, temp):
    payload = {"model": model, "stream": False, "options": {"temperature": temp},
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(OLLAMA_URL, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode("utf-8"))["message"]["content"]

# ============================== SCORERS (each returns 0..1, note) ==============================

def is_repetitive(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if len(lines) >= 8 and len(set(lines)) / len(lines) < 0.6:
        return True
    t = " ".join(text.split())
    seen = {}
    for i in range(0, max(0, len(t) - 60), 20):
        c = t[i:i + 60]
        seen[c] = seen.get(c, 0) + 1
        if seen[c] >= 3:
            return True
    return False

def score_math(task, resp):
    m = re.findall(r"ANSWER:\s*\$?(-?\d+(?:\.\d+)?)", resp, re.I)
    if m:
        try:
            ok = abs(float(m[-1]) - task["a"]) < 1e-6
            return (1.0 if ok else 0.0), f"ANSWER={m[-1]} exp={task['a']}"
        except ValueError:
            pass
    toks = re.findall(r"-?\d+\.?\d*", resp)
    ok = str(task["a"]) in toks
    return (1.0 if ok else 0.0), f"(no ANSWER line) exp={task['a']} {'found' if ok else 'missing'}"

def score_know(task, resp):
    wc = len(resp.split())
    length_ok = wc <= 300
    rep_ok = not is_repetitive(resp)
    hits = sum(1 for k in task["kw"] if k in resp.lower())
    know_ok = hits >= task["need"]
    ok = length_ok and rep_ok and know_ok
    return (1.0 if ok else 0.0), f"words={wc} len_ok={length_ok} norepeat={rep_ok} kw={hits}/{task['need']}"

def strip_md(resp):
    if "```" in resp:
        parts = resp.split("```")
        body = max(parts, key=len)
        if body.lstrip().lower().startswith("python"):
            body = body.lstrip()[6:]
        return body.strip()
    return resp.strip()

def score_code(task, resp):
    code = strip_md(resp)
    cheat = [p for p in task["forbidden"] if p in code]
    if cheat:
        return 0.0, f"DISCIPLINE FAIL: used {cheat}"
    harness = ("cases = " + repr(task["tests"]) + "\n_ok = 0\n"
               "for _args, _exp in cases:\n"
               "    try:\n"
               f"        _r = {task['entry']}(*_args)\n"
               "        _ok += 1 if _r == _exp else 0\n"
               "    except Exception:\n        pass\n"
               "print('GAUNTLET', _ok, len(cases))\n")
    res = sandbox.run(code, harness)
    if not res["ok"]:
        return 0.0, f"FAIL ({res['reason']})"
    m = re.search(r"GAUNTLET (\d+) (\d+)", res["stdout"])
    if not m:
        return 0.0, f"no result ({res['stdout'][:40]!r})"
    p, tot = int(m.group(1)), int(m.group(2))
    return p / tot, f"{p}/{tot} tests"

# ============================== RUNNER ==============================

CATS = [
    ("math", MATH, MATH_SYS, lambda t: t["q"], score_math),
    ("knowledge", KNOW, KNOW_SYS, lambda t: t["q"], score_know),
    ("code", CODE, None, lambda t: t["q"], score_code),
]

def bench(model, runs, limit, temp):
    out = {"model": model, "categories": {}}
    for cat, tasks, sys_default, userf, scorer in CATS:
        per_task = []
        for task in tasks[:limit] if limit else tasks:
            sysp = task.get("sys", sys_default)
            scores = []
            for _ in range(runs):
                try:
                    resp = call_ollama(model, sysp, userf(task), temp)
                except Exception as e:
                    resp = f"ERROR: {e}"
                s, note = scorer(task, resp)
                scores.append(s)
            avg = statistics.mean(scores)
            per_task.append((task["id"], avg, note))
            print(f"   [{cat:9}] {task['id']:16} {avg*100:5.1f}%  ({note})")
        cat_score = statistics.mean([s for _, s, _ in per_task]) if per_task else 0.0
        out["categories"][cat] = {"score": round(cat_score, 4), "tasks": per_task}
        print(f"   == {cat} 小计: {cat_score*100:.1f}% ==")
    out["overall"] = round(statistics.mean([c["score"] for c in out["categories"].values()]), 4)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="+")
    ap.add_argument("--runs", type=int, default=3, help="每题重跑次数取平均(默认3)")
    ap.add_argument("--limit", type=int, default=0, help="每类只跑前 N 题(冒烟测用)")
    ap.add_argument("--temp", type=float, default=0.2)
    ap.add_argument("--anon", action="store_true", help="报告里把模型匿名成 Model A/B/...(真名只打印到控制台)")
    ap.add_argument("--out", default="results.json")
    args = ap.parse_args()

    results = []
    for model in args.models:
        print(f"\n🦈 {model}  (runs={args.runs}, temp={args.temp})")
        print("=" * 60)
        results.append(bench(model, args.runs, args.limit, args.temp))

    # 匿名映射
    labels = {}
    for i, r in enumerate(results):
        labels[r["model"]] = f"Model {chr(65+i)}" if args.anon else r["model"]

    print("\n" + "=" * 60 + "\n汇总  (overall = 三类均分)\n" + "=" * 60)
    print(f"{'模型':<46} math  know  code  | OVERALL")
    for r in results:
        c = r["categories"]
        def pct(k): return f"{c[k]['score']*100:4.0f}"
        name = labels[r["model"]]
        print(f"{name:<46} {pct('math')}  {pct('knowledge')}  {pct('code')}  | {r['overall']*100:5.1f}%")

    if args.anon:
        print("\n(真名映射,仅控制台显示,不写进报告):")
        for real, lab in labels.items():
            print(f"   {lab} = {real}")

    public = [{"model": labels[r["model"]], "overall": r["overall"],
               "categories": {k: v["score"] for k, v in r["categories"].items()}} for r in results]
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(public, f, ensure_ascii=False, indent=2)
    print(f"\n报告已写 {args.out}" + ("(已匿名)" if args.anon else ""))

if __name__ == "__main__":
    main()
