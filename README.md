# MEA Micro-Surgeon — AST-First Autonomous Program Repair (v1.7.0)

![Status](https://img.shields.io/badge/API-Live%20on%20Render-brightgreen)
![Latency](https://img.shields.io/badge/Core%20Latency-%3C20ms-blue)
![Payments](https://img.shields.io/badge/Settlement-HTTP%20402%20%7C%20Pix%20%7C%20Solana%20USDC-purple)
![Free Trial](https://img.shields.io/badge/Free%20Trial-3%20Cures-orange)

The first deterministic, sub-20ms program repair engine for CLI workflows and CI/CD pipelines with cryptographic Zero-Leak Proof (SHA-256 Commit-and-Reveal), dual settlement (Pix EMV & Solana USDC), idiomatic AST refactoring, and automated multi-file resolution.

Instead of sending your proprietary code to slow, probabilistic cloud LLMs (which take 30s–2 minutes, cost dollars per run, and hallucinate broken logic), **MEA** operates directly on Abstract Syntax Trees (AST), verifies cures in an isolated sandbox in `<20 ms`, and distills verified patterns into an episodic memory for **O(1)** recurrence reuse.

---

## ✨ What MEA Does Now (v1.7.0 Capabilities)

Beyond micro-surgical operator and boundary repairs (`AST_V4`), MEA now acts as a deterministic **Idiomatic AST Refactoring & Multi-Bug Engine** across both synchronous (`def`) and asynchronous (`async def`) Python codebases:

### 1. Idiomatic AST Rewriters (`AST_IDIOMATIC`)
* **Mutable Default Argument Elimination (`def` & `async def`):** Detects dangerous mutable defaults (`[]`, `{}`, `{"x"}`, `list()`, `dict()`, `set()`) across positional-only (`/`), standard, and keyword-only (`*`) parameters as well as class methods (`self`). Replaces defaults with `None` + safe `if arg is None:` guard clauses while **preserving docstrings**.
* **Dictionary `KeyError` Prevention:**
  * Rewrites unsafe counters `d[k] += v` / `-= v` into `d[k] = d.get(k, 0) + v`.
  * Rewrites `d[k].append(x)` / `d[k].add(x)` into `d.setdefault(k, []).append(x)` / `set()`.
* **Safe Mutation During Iteration:** Detects `del d[k]`, `.pop()`, `.remove()`, or `.clear()` inside `for` loops over dicts/lists and wraps the iterator cleanly (`for k in list(d):`), preventing `RuntimeError: dictionary changed size during iteration`.
* **Loop Closure Late-Binding Fix:** Captures loop variables eagerly (`lambda x, i=i: ...`) inside list/set/dict comprehensions and imperative `for` loops.

### 2. Cascading Multi-Bug & 2-Opt Plateau Breaking (`AST_MULTI`)
* **Hill-Climbing Cascade:** Chains up to 5 sequential repairs across `AST_IDIOMATIC`, `DISTILLED` O(1) memory, and `AST_V4` structural operators in a single run.
* **2-Opt Plateau Solver:** When 2 coupled bugs produce a `0/N` fitness plateau with no single-mutation gradient, MEA executes a bounded pairwise 2-opt search over top structural candidates to break the plateau deterministically without calling an LLM.
* **Full `async def` Support:** Both `AST_V4` structural operators and `AST_IDIOMATIC` rewriters natively inspect and repair `AsyncFunctionDef` nodes.

```diff
--- original.py
+++ fixed.py
@@ -1,4 +1,6 @@
-async def processar_async(chave, valor, cache={}):
-    cache[chave] += valor - 1
+async def processar_async(chave, valor, cache=None):
+    if cache is None:
+        cache = {}
+    cache[chave] = cache.get(chave, 0) + (valor + 1)
     return dict(cache)
```

---

## 🎁 Quickstart: 3 Free Credits in 10 Seconds (Try Without Paying)

You don't need a credit card, crypto wallet, or Pix to test MEA on your machine. Every developer gets **3 free surgical cures** on onboarding.

**Prerequisites:** Python `3.11+` and `git` installed. (Works on Windows, macOS, and Linux).

### 1. Install the official CLI and `pytest`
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

# Check your available balance and micro-repair capacity
mea balance
```

### 3. Repair any Python module with failing tests
```bash
mea fix path/to/broken_module.py path/to/test_module.py
```

1. MEA runs your local `pytest` to verify the failure.
2. Resolves sibling dependencies automatically via local AST analysis (`extra_files`).
3. Synthesizes and proves the patch in the cloud sandbox (`<20 ms` on single-hunk / distilled fixes).
4. Debits credits automatically and applies the cryptographically verified patch.
5. Creates a safety `.mea.bak` and re-runs `pytest` locally to confirm the fix.

---

## 💻 Complete CLI Reference & Command Manual (`mea --help`)

The CLI binary `mea` exposes subcommands for repairing, billing, balance verification, and CI orchestration.

### Root Help Output
```text
$ mea --help
usage: mea [-h] {fix,trial,topup,balance,login,config} ...

MEA Micro-Surgeon CLI (AST-First & Sovereign Fallback)

positional arguments:
  {fix,trial,topup,balance,login,config}
    fix                 Diagnostica, paga/usa saldo e aplica patch validado localmente
    trial               Ativa 3 creditos gratuitos de boas-vindas
    topup               Compra pacote de creditos via Pix ou Solana USDC
    balance             Consulta saldo atual da sua MEA_API_KEY
    login               Salva uma MEA_API_KEY localmente em ~/.mea/config.json
    config              Configura URL padrao da API MEA

options:
  -h, --help            show this help message and exit
```

### Command: `mea fix`
Diagnoses a broken Python target against its test suite, proves the fix in an isolated cloud sandbox, settles payment (via credits, trial, Pix, or Solana Pay), verifies cryptographic commitments, and patches the file in place.

```text
$ mea fix --help
usage: mea fix [-h] [--pay {auto,credits,trial,pix,solana}] [--yes]
               [--no-backup] [--no-pytest] [--api-url API_URL]
               [--api-key API_KEY]
               [--llm-provider {ollama,gemini,groq,deepseek,ast}] target_file test_file

positional arguments:
  target_file           Caminho do arquivo Python com bug
  test_file             Caminho do arquivo de testes unitarios correspondente

options:
  --pay {auto,credits,trial,pix,solana}
                        Estrategia de desbloqueio (default: auto)
  --yes, -y             Aplica sem pedir confirmacao interativa
  --no-backup           Nao cria arquivo .mea.bak antes de gravar
  --no-pytest           Pula checagem local com pytest
  --api-url API_URL     Sobrescreve a URL da API MEA para esta execucao
  --api-key API_KEY     Sobrescreve a MEA_API_KEY para esta execucao
```

#### Real Terminal Execution Examples
```bash
# 0. Sovereign 100% Local (Local Ollama)
mea fix src/billing.py tests/test_billing.py --llm-provider ollama

# 1. Standard Interactive Fix (Prompts for payment if no credits active)
mea fix src/billing.py tests/test_billing.py

# 2. Fully Automated (Debits credits, skips prompt, skips backup)
mea fix src/billing.py tests/test_billing.py --pay credits --yes --no-backup

# 3. Explicit Pix on-demand fix (forces Pix QR Code in terminal)
mea fix src/billing.py tests/test_billing.py --pay pix

# 4. Explicit Solana on-demand fix
mea fix src/billing.py tests/test_billing.py --pay solana
```

### Command: `mea trial`
Claims 3 free welcome credits without entering any payment info. Binds an API key to your local `~/.mea/config.json`. Anti-sybil protection enforces a 1-claim limit per client IP.

```text
$ mea trial --help
usage: mea trial [-h] [--api-url API_URL]

$ mea trial
[+] 3 creditos gratuitos ativados!
[+] Sua MEA_API_KEY gratuita foi salva em `~/.mea/config.json`:
    mea_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Command: `mea topup`
Purchases prepaid credit packs to eliminate per-fix friction. Renders a scannable ASCII QR Code in the terminal and polls the backend until payment confirmation is detected.

```text
$ mea topup --help
usage: mea topup [-h] [--pack {starter,pro,team}] [--pay {pix,solana}]
                 [--api-url API_URL] [--api-key API_KEY]

options:
  -h, --help            show this help message and exit
  --pack {starter,pro,team}
  --pay {pix,solana}
  --api-url API_URL
  --api-key API_KEY
```

```bash
# Generates a Pix QR Code for the 30-credit Starter Pack
mea topup --pack starter --pay pix

# Generates a Solana Pay QR Code for the 100-credit Pro Pack
mea topup --pack pro --pay solana
```

### Command: `mea balance`, `mea login` & `mea config`
```bash
# Check credit balance and micro-repair capacity
mea balance

# Persist an existing API key onto a new workstation or CI runner
mea login mea_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Set default API target (cloud production or private self-hosted cluster)
mea config --api-url https://mea-coder-git-sol.onrender.com
```

### Configuration Precedence Hierarchy
When executing commands, `mea` resolves parameters in this order:
1. **Explicit CLI Flags** (e.g., `--api-url http://...`, `--api-key mea_live_...`)
2. **Environment Variables** (`MEA_API_URL`, `MEA_API_KEY`)
3. **Local Config File** (`~/.mea/config.json`)
4. **Hardcoded Fallbacks** (`http://127.0.0.1:8010`)

---

## 🧠 Real Benchmark Execution: MIT QuixBugs

We stress-tested MEA on the official **MIT/UMass QuixBugs** benchmark (50 open-source Python algorithms) and fed it raw CI failure tracebacks:

### Blind Fault Localization & Single-Hunk Repair (`find_first_in_sorted.py`)
```text
===================================================================
1. Full Repo Ingestion (50 algorithms in Numba CSR):  432.73 ms
2. Blind Fault Localization (Q-RAG 1M Resonance):       1.13 ms -> Rank #1: find_first_in_sorted.py
3. Deterministic AST Surgery & Sandbox Verification:   27.52 ms
-------------------------------------------------------------------
⚡ TOTAL OPERATIONAL CYCLE TIME:                        28.65 ms!
===================================================================
```

Canonical patch generated (ground-truth 1-character boundary fix, zero hallucinations):

```diff
--- find_first_in_sorted.py
+++ find_first_in_sorted_fixed.py
@@ -1,7 +1,7 @@
 def find_first_in_sorted(arr, x):
     lo = 0
     hi = len(arr)
-    while lo <= hi:
+    while lo < hi:
         mid = (lo + hi) // 2
         if x == arr[mid] and (mid == 0 or x != arr[mid - 1]):
             return mid
```

### Cascading Multi-Bug Surgery (`AST_MULTI` & 2-Opt)
* **3-Bug Structural Cascade:** In an 81-line module with 3 independent bugs (`>`, `-`, and `==`) failing 4 assertions, MEA climbed the passing gradient in a single operational cycle (`HTTP: 402 | Engine: AST_MULTI | Fit: 4/4 PASSED`).
* **Mixed Idiomatic + Operator + `async def`:** Resolves combined mutable defaults, `dict.get()` / `.setdefault()`, safe loop iteration, and operator boundaries across `def`, `async def`, and class methods.

---

## 🥊 Architecture Comparison

| Metric / Capability | Cloud LLM Agents (Devin, Copilot, SWE-Agent) | Classical APR (GenProg / Tarantula) | MEA Micro-Surgeon (v1.7.0) |
| :--- | :--- | :--- | :--- |
| **Fault Localization** | 10s – 45s (Grep / Prompting) | 15 – 45 min (Coverage Matrix) | **1.13 ms** (Q-RAG 1M Resonance) |
| **Patch Synthesis Time** | 5s – 30s (Token streaming) | Minutes to hours (Genetic search) | **3 ms – 27 ms** (Deterministic AST / Distilled) |
| **Total Cycle Latency** | 20s – 60s | Hours | **< 30 ms** (Single-bug / Distilled) |
| **Idiomatic & Async Repairs** | Probabilistic (risk of drift) | Unsupported | **Mutable defaults, `.get`/`.setdefault`, safe iteration, closures, `async def`** |
| **Plateau & Multi-Bug** | Re-prompts tokens | Slow genetic crossover | **Hill-Climbing Cascade + 2-Opt Pairwise Search** |
| **Hallucination Risk** | High (unwanted refactoring / breaking APIs) | Low (template-locked) | **Zero** (formally verified in Sandbox) |
| **Multi-File Context** | High token ingestion cost | Unsupported / Single file | **Automatic AST Tree Discovery** |
| **Recurrence Complexity** | Always O(Tokens) (re-pays every run) | Always O(Search) | **Collapses to O(1)** (Episodic Distillation) |
| **Sandbox Security** | Ephemeral cloud container | Unrestricted local runner | **Bubblewrap (`--unshare-net`) + `settrace`** |
| **Monetization Protocol** | Monthly SaaS ($20–$500/mo) | Unmonetized / Academic | **HTTP 402 + Pix / Solana Pay** |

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

You only pay if MEA proves **100% test pass** in the isolated sandbox (`1 credit = $0.25 USDC`):

| Tier | Scope Criteria | Price (USDC) | Pix (Ref. Câmbio) | Credits Cost |
| :--- | :--- | :--- | :--- | :--- |
| **Micro-Fix** | <= 80 lines, single file (single cure) | $0.25 | R$ 1,50 | 1 crédito |
| **Multi-Bug / Medium** | Combined `AST_MULTI` cascade or 81–300 lines | $0.50 – $1.00 | R$ 2,75 – R$ 5,50 | 2 – 4 créditos |
| **Large Module** | 301–1,000 lines | $2.50 | R$ 13,75 | 10 créditos |
| **Monolith** | > 1,000 lines | $5.00 | R$ 27,50 | 20 créditos |

> **Note:** Combined multi-bug repairs (`AST_MULTI`, chaining idiomatic + structural surgeries in a single cycle) scale proportionally to the number of applied cures (e.g., 2 credits / R$ 2,75 for a dual-stage repair on a small module).

### Prepaid Credit Packs (`mea topup`)

Save up to **75%** compared to on-demand pricing by loading prepaid credit packs via **Pix** or **Solana USDC**:

| Pack | Credits Included | Repair Balance Value | You Pay (Pix) | You Pay (Solana USDC) | Effective Rate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Starter** (`--pack starter`) | **30 créditos** | $7.50 USDC | **R$ 15,00** | **$2.73 USDC** | R$ 0,50 / crédito (~66% off on-demand) |
| **Pro** (`--pack pro`) | **100 créditos** | $25.00 USDC | **R$ 45,00** | **$8.18 USDC** | R$ 0,45 / crédito (Save 10% vs Starter) |
| **Team** (`--pack team`) | **320 créditos** | $80.00 USDC | **R$ 120,00** | **$21.82 USDC** | R$ 0,375 / crédito (Save 25% vs Starter) |

---

## 🔒 Security & Cryptographic Zero-Trust Guarantees

* **Commit-and-Reveal Protocol:** The engine returns commitment `C = SHA-256(diff + salt)` under HTTP `402`. The patch is only revealed after settlement, and the client locally recomputes the hash before writing to disk.
* **Dual-Rail Anti-Replay Vault:** Both Solana `tx_signature` transactions and Mercado Pago Pix orders are recorded with atomic uniqueness constraints in PostgreSQL (Supabase) / SQLite WAL (`BEGIN IMMEDIATE`), ensuring zero duplicate claims.
* **Hardened Isolation Worker:** Untrusted user code executes in stripped subprocesses wrapped with Bubblewrap (`--unshare-all`, `--unshare-net`, read-only system mounts, RAM/CPU cgroups).
* **Fair Use & Stability Defense:** Guarded by a sliding window rate limiter (`6 req/min` per account/IP) and an internal concurrency semaphore limiting parallel AST surgeries to 4 concurrent slots with clean HTTP `429 Retry-After` feedback.

---

## 🔬 Reproduce the MIT QuixBugs Benchmark Locally

```bash
git clone https://github.com/Ahavahdev1/mea-quixbugs-benchmark.git
cd mea-quixbugs-benchmark
python run_benchmark.py
```

---

## 📄 License & Intellectual Property

* **CLI & Benchmark Tools:** Open Source (MIT)
* **MEA Sovereign Synthesis Engine & Q-RAG Core:** Proprietary & Patent-Pending.



