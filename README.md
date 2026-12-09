# MEA Micro-Surgeon — Deterministic AST Program Repair & Synthesis (v1.8.0)

[![Engine](https://img.shields.io/badge/Engine-Deterministic%20AST--First-blue.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)
[![Core Latency](https://img.shields.io/badge/Core%20AST-%3C%2025ms%20(CPU)-green.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)
[![Payments](https://img.shields.io/badge/Settlement-Pix%20EMV%20%2B%20Solana%20USDC-8A2BE2.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)
[![Architecture](https://img.shields.io/badge/Architecture-Hybrid%20AST%20%2B%20LLM-orange.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)

**MEA** is a cascaded, hybrid (AST-first + optional LLM fallback) program repair and synthesis engine designed for CLI workflows and CI/CD pipelines. It combines static Abstract Syntax Tree (AST) analysis, isolated sandbox test verification (`pytest.raises` and `asyncio` ready), and O(1) cached AST rewrite pattern distillation.

Instead of relying purely on slow, probabilistic cloud LLMs for every routine fix, MEA prioritizes fast, deterministic AST transformations (sub-25ms in core AST/distilled CPU passes) and uses local or BYOK cloud LLM fallbacks only when structural pattern matching hits a combinatorial plateau.

---

## Architecture & Cascaded Tiers

MEA executes repairs through a strict multi-tier fallback pipeline:

1. **Tier 0 (O(1) Cached & Distilled Rules):** Checks verified AST rewrite patterns and previously solved solutions (with AST class/function renaming). If a compatible pattern matches, it applies the fix in **<15 ms (core CPU)** — and still runs differential ambiguity probing against competing `AST_V4` alternatives.
2. **Tier 1 (AST Scaffolding & Type-Safe Idiomatic Rewriters):** Derives interface contracts (`NotImplementedError` stubs, including `__init__` args/kwargs) from unit tests to seed Tier 3 or cached matches, and applies safe idiomatic AST fixes: mutable default elimination with automatic `| None` type annotation updates, `.get()`/`setdefault()` for `KeyError`, `list(...)` safe loop mutation, and `async def` support.
3. **Tier 2 (Combinatorial AST Surgery & Bounded 2-Opt):** Executes prioritized structural mutations (`AST_V4`, including `0 <-> 1` in `Assign` and `0`-boundary comparison checks, prioritizing clean operators over `not`), cascading Hill-Climbing (`AST_MULTI`), and a time-bounded 2-opt plateau solver (`<= 2.5s` / tick-capped infinite-loop protection).
4. **Tier 3 (Supervised LLM Fallback):** When novel business logic requires generative reasoning, MEA invokes a local (`Ollama`) or BYOK cloud model, seeded with Tier 1 AST scaffolding when targeting stubs, injecting runtime trace context (`sys.settrace`) and enforcing monotonic anti-regression guards.

---

## Key Engineering Guarantees

* **Monotonic Anti-Regression Guard:** No candidate patch is accepted if it breaks tests that were previously passing. The test suite acts as an immutable oracle.
* **Surgical Style & Type Preservation:** Mutates strictly the target AST node lines, preserving inline `# comments`, docstrings, quotes, and blank lines byte-for-byte — while automatically updating mutable-default type hints (`list[str]` -> `list[str] | None`) so `mypy` and `pyright` stay green.
* **Active Differential Specification Probing:** Even when `DISTILLED` resolves in O(1), MEA evaluates competing `AST_V4` candidates and probes boundary inputs (catching both value mismatches and exception-vs-return divergences), warning you with a copy-pasteable `assert` whenever your test suite is under-specified.
* **Cryptographic Commitment (HTTP 402):** Employs a SHA-256 Commit-and-Reveal protocol (`C = SHA-256(diff || salt)`) to mask the patch prior to settlement and verify integrity client-side before touching disk.
* **Isolated Sandbox Execution (`pytest.raises` & `asyncio` Ready):** Candidate code runs inside sandboxed worker subprocesses (`bwrap` on supported Linux hosts; `native_subprocess` with `sys.addaudithook`, 300k-tick infinite-loop cutoff, and ephemeral loopback `socketpair`-only allowance for `asyncio` while blocking all external and local-service network calls).

---

## Quickstart: Try Locally

Prerequisites: Python 3.11+ and `git` installed (Windows, macOS, and Linux).

### 1. Install CLI and pytest
```bash
pip install pytest
pip install git+https://github.com/Ahavahdev1/mea-quixbugs-benchmark.git
```

### 2. Configure endpoint & claim trial credits
```bash
# Point to the official production cluster
mea config --api-url https://mea-coder-git-sol.onrender.com

# Claim 3 free welcome credits (binds an API key to ~/.mea/config.json)
mea trial

# Check balance
mea balance
```

### 3. Fix a broken module
```bash
mea fix path/to/broken_module.py path/to/test_module.py
```

MEA automatically:
1. Runs local `pytest` to confirm the failure.
2. Discovers local imported sibling dependencies (`extra_files`) via AST.
3. Diagnoses and verifies the patch in the isolated sandbox.
4. Settles with credits (without consuming `/diagnose` rate-limit quota on reveal), Pix, or Solana USDC.
5. Verifies the SHA-256 commitment, saves a `.mea.bak` backup, applies the surgical diff, and re-runs local `pytest`.

---

## Complete CLI Reference & Command Manual (`mea --help`)

```text
$ mea --help
usage: mea [-h] {fix,trial,topup,balance,login,config} ...

positional arguments:
  {fix,trial,topup,balance,login,config}
    fix                 Diagnostica, paga/usa saldo e aplica patch validado localmente
    trial               Ativa 3 creditos gratuitos de boas-vindas
    topup               Compra pacote de creditos via Pix ou Solana USDC
    balance             Consulta saldo atual da sua MEA_API_KEY
    login               Salva uma MEA_API_KEY localmente em ~/.mea/config.json
    config              Configura URL da API e provedor LLM opcional (BYOK)
```

### Real Terminal Execution Examples
```bash
# 0. Local Ollama Fallback (AST-only on API -> local localhost:11434 if needed)
mea fix src/billing.py tests/test_billing.py --llm-provider ollama

# 1. Bring Your Own Key (BYOK) - Ephemeral Cloud Run (never persisted to disk/DB)
mea fix src/billing.py tests/test_billing.py --llm-provider groq --llm-key gsk_...

# 2. Automated Prepaid Fix (Zero Prompting)
mea fix src/billing.py tests/test_billing.py --pay credits --yes --no-backup

# 3. On-Demand Pix QR Code
mea fix src/billing.py tests/test_billing.py --pay pix

# 4. On-Demand Solana USDC
mea fix src/billing.py tests/test_billing.py --pay solana
```

---

## Real Benchmark Execution: MIT QuixBugs

We benchmarked MEA on the official MIT/UMass QuixBugs suite (40 Python algorithms):

```text
Blind Fault Localization & Single-Hunk Repair (find_first_in_sorted.py)
===================================================================
1. Full Repo Ingestion (40 algorithms in Numba CSR):  432.73 ms
2. Blind Fault Localization (Q-RAG structural index):     1.13 ms
3. Deterministic AST Surgery & Sandbox Verification:   27.52 ms
-------------------------------------------------------------------
TOTAL OPERATIONAL CYCLE TIME:                          28.65 ms
===================================================================
```

> *Note:* Sub-30ms timings above reflect core CPU AST/cache passes. Full remote HTTP runs on Render also include network RTT, cold `import pytest` overhead (~0.5s–2s), and bounded multi-bug 2-opt search (`<= 2.5s`).

---

## Architectural Comparison

| Metric / Capability | Cloud LLM Agents | Classical APR | MEA Micro-Surgeon (v1.8.0) |
|---|---|---|---|
| **Fault Localization** | 10s – 45s (Grep) | 15 – 45 min | **1.13 ms** (Q-RAG structural index + `sys.settrace`) |
| **Patch Synthesis** | 5s – 30s (LLM) | Minutes/Hours | **3 ms – 27 ms** (Core AST / Cache) · **<= 2.5s** (Bounded 2-Opt) |
| **Synthesis Strategy** | Probabilistic | Genetic Search | **AST Contract Scaffolding** (`__init__` args/kwargs) + Supervised LLM |
| **Style & Type Safety** | Strips comments / breaks types | Messy Diffs | **Surgical AST Line-Matching** + Auto `\| None` Type Hints |
| **Specification Probing** | Accepts weak test suites | Unsupported | **Differential Boundary Probe** (value & exception-vs-return) |
| **Sandbox Runtime** | Full container / slow | Slow / custom | **`pytest.raises` + `asyncio` Ready** (300k-tick cap & audit hook) |
| **Recurrence Handling** | `O(Tokens)` | `O(Search)` | **`O(1)` Cached AST Rewrite Rules** |

---

## GitHub Actions Setup (CI/CD Auto-Repair)

Add automated repair to your Pull Requests in `.github/workflows/mea-repair.yml`:

```yaml
name: MEA Auto-Repair
on: [pull_request]

jobs:
  test-and-repair:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Run Tests
        id: test_step
        continue-on-error: true
        run: pytest -q
      - name: Run MEA Micro-Surgeon
        if: steps.test_step.outcome == 'failure'
        uses: Ahavahdev1/mea-quixbugs-benchmark/action@main
        with:
          api_url: "https://mea-coder-git-sol.onrender.com"
          target_file: "app/main.py"
          test_file: "tests/test_main.py"
        env:
          MEA_API_KEY: ${{ secrets.MEA_API_KEY }}
          MEA_AUTO_UNLOCK: "1"
```

---

## Transparent Pricing & Credit Packs

### Pay-Per-Cure (HTTP 402 On-Demand)
You only pay when MEA proves **100% test pass** in the isolated sandbox (`1 credit = $0.25 USDC`):

| Tier | AST Scope Criteria | Base Price (USDC) | Extra Bug / Hunk | Pix (Ref. R$ 5,50 / min R$ 1,50) | Credits Cost |
|---|---|---|---|---|---|
| **Micro** | `<= 80` total lines (up to 2 `extra_files`) | **$0.25** | +$0.25 (+1 cr) | **R$ 1,50** | **1 credit** (+1/extra) |
| **Medium** | `81 – 300` total lines (up to 2 `extra_files`) | **$1.00** | +$0.50 (+2 cr) | **R$ 5,50** | **4 credits** (+2/extra) |
| **Large** | `301 – 1,000` total lines | **$2.50** | +$0.75 (+3 cr) | **R$ 13,75** | **10 credits** (+3/extra) |
| **Monolith** | `> 1,000` total lines | **$5.00** | +$1.00 (+4 cr) | **R$ 27,50** | **20 credits** (+4/extra) |

### Prepaid Credit Packs (`mea topup`)
Save up to **75%** compared to on-demand Micro-Fix pricing via Pix or Solana USDC:

| Pack | Credits Included | Repair Balance Value | You Pay (Pix) | You Pay (Solana USDC) | Effective Rate |
|---|---|---|---|---|---|
| **Starter** (`--pack starter`) | **30 credits** | $7.50 USDC | **R$ 15,00** | **$2.73 USDC** | R$ 0,50 / credit |
| **Pro** (`--pack pro`) | **100 credits** | $25.00 USDC | **R$ 45,00** | **$8.18 USDC** | R$ 0,45 / credit (*Save 10%*) |
| **Team** (`--pack team`) | **320 credits** | $80.00 USDC | **R$ 120,00** | **$21.82 USDC** | R$ 0,375 / credit (*Save 25%*) |

---

## Security & IP

* **Commit-and-Reveal Protocol (HTTP 402):** The engine returns commitment `C = SHA-256(diff || salt)` with masked diff lines prior to payment. The plain diff and salt are revealed only after settlement, and the CLI verifies the SHA-256 commitment locally before writing to disk.
* **Dual-Rail Anti-Replay Vault:** Solana `tx_signature` and Mercado Pago Pix `order_id` settlements are enforced with atomic uniqueness constraints in `used_txs` (`ON CONFLICT DO NOTHING RETURNING` in PostgreSQL / `BEGIN IMMEDIATE` in SQLite WAL).
* **Hardened Worker Isolation:** Untrusted code executes inside isolated subprocesses (`bwrap --unshare-all --unshare-net` on supported Linux hosts; `native_subprocess` with `sys.addaudithook` path/process/socket guards, 300k-tick infinite-loop cutoff, and ephemeral `127.0.0.1` `socketpair`-only allowance for `asyncio`).
* **Ephemeral BYOK & Fair-Use Protection:** Dynamic `--llm-key` credentials live strictly in memory during the request and are never persisted to disk or database. `/diagnose` is guarded by a sliding-window rate limiter (`6 req/min` on production) and a `4`-slot concurrency semaphore with `HTTP 429 Retry-After` feedback, while `/reveal-with-credits` does not consume diagnosis quota.
* **License:** CLI & Benchmark Tools are Open Source (**MIT**) | **MEA Core Synthesis Engine:** Proprietary Architecture © 2026 Bruno Loureiro Desidera. All rights reserved.
