# MEA Micro-Surgeon — AST-First Autonomous Program Repair & Synthesis (v1.8.0)

[![Engine](https://img.shields.io/badge/Engine-Deterministic%20AST--First-blue.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)
[![Latency](https://img.shields.io/badge/Latency-%3C%2020ms-green.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)
[![Payments](https://img.shields.io/badge/Settlement-Pix%20EMV%20%2B%20Solana%20USDC-8A2BE2.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)
[![Zero-LLM O(1)](https://img.shields.io/badge/Synthesis-Zero--LLM%20O(1)%20Engrams-orange.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)
[![Ambiguity Probing](https://img.shields.io/badge/Specification-Differential%20Probing-red.svg)](https://github.com/Ahavahdev1/mea-quixbugs-benchmark)

The first deterministic, sub-20ms program repair & synthesis engine for CLI workflows and CI/CD pipelines with cryptographic Zero-Leak Proof (SHA-256 Commit-and-Reveal), dual settlement (Pix & Solana USDC), idiomatic AST refactoring, and automated multi-file resolution.

Instead of sending your proprietary code to slow, probabilistic cloud LLMs (which take 30s–2 minutes, cost dollars per run, and hallucinate broken logic), MEA operates directly on Abstract Syntax Trees (AST), verifies cures in an isolated sandbox in <20 ms, and distills verified patterns into an episodic memory for O(1) recurrence reuse.

---

## ✨ What MEA Does Now (v1.8.0 Capabilities)

Beyond micro-surgical operator repair (`AST_V4`) and idiomatic rewrites (`AST_IDIOMATIC`), MEA v1.8.0 introduces **Runtime Spying**, **Surgical Style Preservation**, **Autonomous Synthesis**, and **Differential Ambiguity Probing**:

### 1. Contract-Driven Autonomous Synthesis & O(1) Distillation
* **Zero-LLM AST Scaffolding:** Given failing unit tests, MEA inspects test ASTs to discover expected classes, methods, and attributes (`self.count = 0`), synthesizing clean interface contracts automatically.
* **Episodic O(1) Distillation:** Once a pattern is validated in sandbox, subsequent solutions (even with renamed classes like `ConnectionManager` instead of `ResourceManager`) resolve **100% Zero-LLM in < 15 ms**.

### 2. Deep Runtime "Spy" Context
* Frame-level tracing (`sys.settrace`) captures exact failing line numbers (`Line <n> # <-- FAILED HERE`) and serializes internal instance state (`vars(obj)`), completely eliminating hallucinated context.

### 3. Surgical Style Preservation (Zero-Diff Pollution)
* Formal AST invariant matching: modifies **only** the exact faulty lines. Inline `# comments`, docstrings, quotes (`"` vs `'`), and blank lines remain 100% intact.

### 4. Active Specification Probing
* When multiple candidate patches pass a weak test suite, MEA triggers differential boundary probing and warns the developer with a copy-pasteable assertion:
```python
# MEA Specification Audit Alert:
assert aprovar(18) == <EXPECTED_VALUE>
```

### 5. Idiomatic AST Rewriters (AST_IDIOMATIC) & Cascading 2-Opt (AST_MULTI)
* **Mutable Defaults Elimination:** Replaces `def f(x=[])` or `async def f(cache={})` with `None` guard clauses.
* **KeyError Prevention:** Rewrites `d[k] += v` to `d.get(k, 0) + v` and `.append()` to `d.setdefault(k, []).append()`.
* **Safe Loop Mutation:** Automatically wraps mutated iterables in `list(d)` to prevent `RuntimeError: dictionary changed size during iteration`.
* **2-Opt Plateau Solver:** Resolves coupled bugs trapped in a 0/N fitness plateau deterministically without neural models.

```diff
--- original.py
+++ fixed.py
@@ -10,7 +10,7 @@
 
     def acquire(self) -> str:
         with self._lock:
-            if self.count > 2:  # BUG PROPOSITAL: deveria ser >= 2
+            if self.count >= 2:  # BUG PROPOSITAL: deveria ser >= 2
                 raise RuntimeError("Limite atingido")
             rid = f"resource_{self._next_id}"
             self._next_id += 1
```

---

## 🎁 Quickstart: 3 Free Credits in 10 Seconds (Try Without Paying)

You don't need a credit card, crypto wallet, or Pix to test MEA on your machine. Every developer gets 3 free surgical cures on onboarding.

Prerequisites: Python 3.11+ and git installed. (Works on Windows, macOS, and Linux).

### 1. Install CLI and pytest
```bash
pip install pytest
pip install git+https://github.com/Ahavahdev1/mea-quixbugs-benchmark.git
```

### 2. Configure the production endpoint & claim your 3 free credits
```bash
# Point to the official production cluster
mea config --api-url https://mea-coder-git-sol.onrender.com

# Claim your 3 free welcome cures (binds an API key to your local machine)
mea trial

# Check your available balance and capacity
mea balance
```

### 3. Repair any Python module with failing tests
```bash
mea fix path/to/broken_module.py path/to/test_module.py
```
* MEA runs your local pytest to verify the failure.
* Resolves sibling dependencies automatically via local AST analysis (`extra_files`).
* Synthesizes and proves the patch in the cloud sandbox (<20 ms on single-hunk / distilled fixes).
* Debits credits automatically and applies the cryptographically verified patch.
* Creates a safety `.mea.bak` and re-runs pytest locally to confirm the fix.

---

## 💻 Complete CLI Reference & Command Manual (mea --help)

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
    config              Configura URL padrao da API MEA
```

### Real Terminal Execution Examples
```bash
# 0. Sovereign 100% Local (Local Ollama)
mea fix src/billing.py tests/test_billing.py --llm-provider ollama

# 1. Bring Your Own Key (BYOK) - Ephemeral Cloud Run
mea fix src/billing.py tests/test_billing.py --llm-provider groq --llm-key gsk_...

# 2. Standard Interactive Fix (Prompts for payment if no credits active)
mea fix src/billing.py tests/test_billing.py

# 3. Fully Automated (Debits credits, skips prompt, skips backup)
mea fix src/billing.py tests/test_billing.py --pay credits --yes --no-backup

# 4. Explicit Pix on-demand fix (forces Pix QR Code in terminal)
mea fix src/billing.py tests/test_billing.py --pay pix

# 5. Explicit Solana on-demand fix
mea fix src/billing.py tests/test_billing.py --pay solana
```
---

## 🧠 Real Benchmark Execution: MIT QuixBugs

We stress-tested MEA on the official MIT/UMass QuixBugs benchmark (50 open-source Python algorithms):

```text
Blind Fault Localization & Single-Hunk Repair (find_first_in_sorted.py)
===================================================================
1. Full Repo Ingestion (50 algorithms in Numba CSR):  432.73 ms
2. Blind Fault Localization (Q-RAG 1M Resonance):       1.13 ms -> Rank #1: find_first_in_sorted.py
3. Deterministic AST Surgery & Sandbox Verification:   27.52 ms
-------------------------------------------------------------------
⚡ TOTAL OPERATIONAL CYCLE TIME:                        28.65 ms!
===================================================================
```

---

## 🥊 Architectural Comparison

| Metric / Capability | Cloud LLM Agents (Devin, Copilot, SWE-Agent) | Classical APR (GenProg / Tarantula) | MEA Micro-Surgeon (v1.8.0) |
|---|---|---|---|
| **Fault Localization** | 10s – 45s (Grep / Prompting) | 15 – 45 min (Coverage Matrix) | **1.13 ms** (Q-RAG 1M Resonance) |
| **Patch Synthesis Time** | 5s – 30s (Token streaming) | Minutes to hours (Genetic search) | **3 ms – 27 ms** (Deterministic AST / Distilled) |
| **Total Cycle Latency** | 20s – 60s | Hours | **< 30 ms** (Single-bug / Distilled) |
| **Autonomous Synthesis** | Unconstrained hallucination risk | Unsupported | **Contract-Driven AST Scaffolding + Sandbox Verification** |
| **Style & Comment Preservation** | Rewrites whole file, strips comments | Messy diffs | **Surgical AST line-matching (Preserves `# comments` & quotes)** |
| **Specification Probing** | Blindly accepts weak test suites | Unsupported | **Differential Boundary Sonda (`suggested_assert`)** |
| **Idiomatic & Async Repairs** | Probabilistic (risk of API drift) | Unsupported | Mutable defaults, `.get()`, `.setdefault()`, safe loop mutation, closures, `async def` |
| **Plateau & Multi-Bug** | Re-prompts tokens | Slow genetic crossover | **Hill-Climbing Cascade + 2-Opt Pairwise Search** |
| **Recurrence Complexity** | Always O(Tokens) (re-pays every run) | Always O(Search) | **Collapses to O(1)** (Episodic Memory Engrams) |
| **Monetization Protocol** | Monthly SaaS ($20–$500/mo) | Unmonetized / Academic | **HTTP 402 + Pix / Solana Pay On-Demand** |

---

## 🤖 GitHub Actions Setup (CI/CD Auto-Repair)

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

## 💳 Transparent Pricing & Credit Packs

### Pay-Per-Cure (HTTP 402 On-Demand)
*You only pay if MEA proves 100% test pass in the isolated sandbox (1 credit = $0.25 USDC):*

| Tier | Scope Criteria | Price (USDC) | Pix (Ref. Câmbio) | Credits Cost |
|---|---|---|---|---|
| **Micro-Fix** | <= 80 lines, single file | `$0.25` | R$ 1,50 | 1 crédito |
| **Multi-Bug / Medium** | Combined AST_MULTI cascade or 81–300 lines | `$0.50` – `$1.00` | R$ 2,75 – R$ 5,50 | 2 – 4 créditos |
| **Large Module** | 301–1,000 lines | `$2.50` | R$ 13,75 | 10 créditos |
| **Monolith** | > 1,000 lines | `$5.00` | R$ 27,50 | 20 créditos |

### Prepaid Credit Packs (mea topup)
Save up to 75% compared to on-demand pricing by loading prepaid credit packs via Pix or Solana USDC:

| Pack | Credits Included | Repair Balance Value | You Pay (Pix) | You Pay (Solana USDC) | Effective Rate |
|---|---|---|---|---|---|
| **Starter** (`--pack starter`) | 30 créditos | `$7.50` USDC | R$ 15,00 | `$2.73` USDC | R$ 0,50 / crédito (~66% off) |
| **Pro** (`--pack pro`) | 100 créditos | `$25.00` USDC | R$ 45,00 | `$8.18` USDC | R$ 0,45 / crédito (Save 10% vs Starter) |
| **Team** (`--pack team`) | 320 créditos | `$80.00` USDC | R$ 120,00 | `$21.82` USDC | R$ 0,375 / crédito (Save 25% vs Starter) |

---

## 🔒 Security & Cryptographic Zero-Trust Guarantees

* **Commit-and-Reveal Protocol:** The engine returns commitment C = SHA-256(diff || salt) under HTTP 402. The patch is only revealed after settlement, and the client locally recomputes the hash before writing to disk.
* **Dual-Rail Anti-Replay Vault:** Both Solana `tx_signature` transactions and Mercado Pago Pix orders are recorded with atomic uniqueness constraints in PostgreSQL / SQLite WAL (`BEGIN IMMEDIATE`), ensuring zero duplicate claims.
* **Hardened Isolation Worker:** Untrusted user code executes in stripped subprocesses wrapped with Bubblewrap (`--unshare-all`, `--unshare-net`, read-only mounts, RAM/CPU cgroups).
* **Fair Use & Stability Defense:** Guarded by a sliding window rate limiter (6 req/min per account/IP) and an internal concurrency semaphore limiting parallel AST surgeries to 4 concurrent slots with clean HTTP 429 Retry-After feedback.

---

## 📄 License & Intellectual Property

* **CLI & Benchmark Tools:** Open Source (MIT)
* **MEA Sovereign Synthesis Engine & Q-RAG Core:** Proprietary & Sovereign Architecture © 2026 Bruno Loureiro Desidera. All rights reserved.