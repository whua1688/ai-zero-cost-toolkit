# LLM Gauntlet 🦈

A small, **reproducible, machine-graded** benchmark for local LLMs.
Marketing is cheap; running code is not. *Show me the code, not the press release.*

Every task is objective and auto-scored — no human vibes, no multiple choice:

- **Math** — checked against the exact number.
- **Knowledge + discipline** — checked for facts **and** length limits **and** no repetition loops.
- **Code** — **executed** against hidden tests in a sandbox. **`SyntaxError` = 0. Cheating (`.split()` / `re` / `eval`) = 0.**

## Why this exists

"Distilled from \<frontier model\>", "beats GPT‑4", "rivals Claude" — claims are free.
This gauntlet ignores the marketing and just *runs* the model. Fork it, run it, reproduce it.

## Safety: untrusted code is sandboxed

A benchmark that runs whatever a model emits **must** sandbox it. Execution here uses the
**SharkAgent sandbox** approach (`sharkagent_sandbox.py`): static AST screening (blocks
`os` / `subprocess` / `open` / `eval` / dunder access), an **isolated subprocess** (`python -I -S`),
and a **hard timeout**. So `os.system("rm -rf …")` and infinite loops are stopped before they run.

> This is the open, lightweight tier. The production [SharkAgent](#) build adds OS‑level
> dual‑isolation (job objects, low‑integrity tokens, network‑egress control).

## Quickstart

```bash
# 1) install Ollama (https://ollama.com) and pull a model
ollama pull qwen2.5-coder:7b

# 2) run — no third-party dependencies, Python 3.9+
python benchmark.py qwen2.5-coder:7b --runs 3

# compare several models, anonymized (names only printed to your console):
python benchmark.py modelA modelB modelC --runs 3 --anon
```

## What it scores

| Category | Tasks | A task passes when… |
|---|---|---|
| `math` | 5 GSM8K‑style word problems | the exact number is given (`ANSWER: N`) |
| `knowledge` | 5 neutral topics (TCP handshake, photosynthesis, binary search, hash tables, TLS) | key facts present **and** ≤ 300 words **and** no repetition loop |
| `code` | 3 constrained problems (semver compare / expression eval / run‑length encode) | runs in the sandbox and passes **all** hidden tests, with **no banned constructs** |

Each task is run `--runs N` times and averaged, at a fixed low temperature, so results are stable and reproducible.

## Results

Run it yourself — that's the whole point. Below is a sample run, **anonymized on purpose**:
this isn't about shaming any author, it's about the *method*. Pull any model and reproduce.

**Sample run** — three local 7–8B models, `--runs 1`, low temperature, anonymized:

| Model | math | knowledge | code | **overall** |
|---|---:|---:|---:|---:|
| Model A | 100 | 100 | 57 | 85.7 |
| Model B | 100 | 100 | 76 | 92.1 |
| Model C | 100 | 100 | 33 | 77.8 |

Read it the right way:

- **Math & knowledge are saturated** — every modern 7–8B aces them. **Code is where models separate.**
- **`--runs 1` is noisy, on purpose:** Model A's `semver_compare` hit an *infinite loop* in this single run (0%) yet passes 6/6 in other runs. That swing is precisely why you should use **`--runs 3+`** and never trust a one-shot score — including this one.

> In our testing, one 9B model heavily marketed as *"distilled from Claude"* scored **0% on the
> code category** — it emitted code that died with a `SyntaxError`, dead on arrival — while smaller,
> faster 7B models passed cleanly. We don't name it; pull a few "distilled‑from‑a‑frontier‑model"
> 9Bs and let the numbers talk. 🦈

## Reproduce / extend

- Add tasks: edit the `MATH`, `KNOW`, `CODE` lists in `benchmark.py` (each is a plain dict).
- Code tasks are graded by execution, so adding a task = adding `tests` (input → expected).
- Everything is deterministic-ish (low temp, N‑run averaging) and self‑contained.

## License

MIT — see [LICENSE](LICENSE).

---

### 中文

**跑分不废话,代码见真章。** 一个小巧、可复现、**机器判卷**的本地大模型基准:数学对数字、知识查事实+字数纪律+不复读、代码**直接在沙箱里跑**隐藏用例 —— **语法错 = 0 分,偷用 `.split()`/`re`/`eval` = 0 分**。不靠主观感受,谁都能 fork 复跑。被测模型**默认匿名**(不点名、不结怨,用数据说话)。运行不可信代码走 **SharkAgent 沙箱**(AST 筛查 + 隔离子进程 + 超时)。
