# ⚡ MEA Micro-Surgeon — Autonomous Zero-LLM Program Repair
> **Sub-30ms Deterministic AST Surgery, Topological Fault Localization (Q-RAG 1M), Cryptographic Commit-and-Reveal (SHA-256), and HTTP 402 Solana Settlement.**

[![Benchmark](https://img.shields.io/badge/Benchmark-MIT%20QuixBugs%20Passed-brightgreen)](https://github.com/jkoppel/QuixBugs)
[![Total Cycle](https://img.shields.io/badge/Full%20Cycle-28.65%20ms-blue)]()
[![Fault Localization](https://img.shields.io/badge/Q--RAG%20Localization-1.13%20ms-orange)]()
[![Multi-Bug](https://img.shields.io/badge/Multi--Bug-Cascading%20AST__MULTI-blueviolet)]()
[![Zero-LLM](https://img.shields.io/badge/Zero--LLM-Deterministic%20AST-yellow)]()
[![Protocol](https://img.shields.io/badge/Protocol-HTTP%20402%20(x402)-purple)]()

**MEA Micro-Surgeon** is a **Zero-LLM** automated program repair (APR) engine for CI/CD pipelines and terminal workflows. Instead of sending source code to slow, probabilistic cloud LLMs, MEA operates directly on **Abstract Syntax Trees (AST)**, executes isolated sandbox verifications, and distills verified fixes into an episodic memory for **`O(1)`** recurrence reuse.

---

## 🧠 What Did MEA Actually Do in Our Benchmarks? (Real Execution Data)

We stress-tested the engine across three real-world scenarios:

### 1. Blind Fault Localization & Repair on MIT QuixBugs (`find_first_in_sorted.py`)
We cloned the official **MIT/UMass QuixBugs repository (50 open-source Python algorithms)** and fed MEA a raw CI traceback **without revealing the filename** (`unknown_module.py` throwing `IndexError`).

```text
===================================================================
1. Full Repo Ingestion (50 algorithms in Numba CSR): 432.73 ms
2. Blind Fault Localization (Q-RAG 1M Fractal Resonance): 1.13 ms -> Rank #1: find_first_in_sorted.py
3. Deterministic AST Surgery & Test Verification: 27.52 ms
-------------------------------------------------------------------
⚡ TOTAL OPERATIONAL CYCLE TIME: 28.65 ms!
===================================================================
```

**Canonical Patch Generated (1-character ground-truth fix, zero hallucinations):**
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

**Live Production Cloud Run (`https://mea-coder-git-sol.onrender.com`):**
```text
[*] 1. Sending broken algorithm (find_first_in_sorted.py) to MEA API...
[+] HTTP 402 Payment Required Received!
    • Engine Synthesis & Sandbox Time: 709.5 ms
    • Total Network Roundtrip: 1510.19 ms
    • Engine Mode: AST_V4 | Rule: L5: <= -> <
    • Sandbox Tests Passing: 1/1
    • SHA-256 Commitment: ba8ee91ca81dfdb20e307e828bf88129ce73c99951f8a653df444393ebfa6b89
```

---

### 2. Multi-File Dependency Resolution (`extra_files`)
Real projects rarely live in a single file. When `main.py` imported functions from `math_utils.py`, MEA loaded sibling dependencies in memory inside the isolated sandbox and healed the cross-module logic in **`6.3 ms` – `8.49 ms`** using distilled episodic patterns:

```text
[*] Status retornado: HTTP 402
[*] Resposta: PATCH_VERIFIED_AWAITING_PAYMENT | Classe de Reparo: distill | Tempo: 8.49 ms
```

---
#### Running on a Real Existing Project on Your Machine
`mea_heal.py` is a **100% standalone single-file CLI**. You don't need to move your project—you can run it on any real repository on your disk in two ways:

**Option A — Point directly to your project paths from here:**
```bash
python mea_heal.py /path/to/your_project/billing.py /path/to/your_project/test_billing.py --extra /path/to/your_project/tax_utils.py
```

**Option B — Copy `mea_heal.py` straight into your project folder:**
```bash
# Copy the single-file CLI into your real repo
cp mea_heal.py /path/to/your_project/
cd /path/to/your_project/

# Run it on your modules
python mea_heal.py billing.py test_billing.py --extra tax_utils.py
```

> **Supported Real-Project Scope (Cloud Sandbox v1.2.1):**
> * **Test format:** Standard Python `assert` statements or zero-argument `def test_*()` functions (e.g. `def test_discount(): assert ...`).
> * **Dependencies:** Python standard library (`math`, `re`, `json`, `datetime`, `collections`, etc.), `numpy`, `pydantic`, `fastapi`, `httpx`, plus local sibling `.py` modules passed via `--extra`.
> * **Isolation:** Tests should be pure unit tests (no live Postgres/Redis connections, as the sandbox cuts network access for security).
> * **Safety Guarantee:** `mea_heal.py` verifies the `SHA-256` hash locally and always creates a `.bak` backup before modifying your original file.

### 3. Cascading Multi-Bug Surgery (`AST_MULTI` Hill-Climbing)
We submitted an **81-line Python module containing 3 completely independent bugs** across three different functions (`>`, `-`, and `==`) broken by 4 unit test assertions. MEA automatically climbed the test-passing gradient (`0/4 -> 2/4 -> 3/4 -> 4/4`) in a single request:

```text
HTTP: 402 | Engine: AST_MULTI | Fit: 4/4 | Reparos: L81: == -> != + distill + distill
Preco USDC: 2.0 | Detalhes: {'tier': 'medium', 'total_lines': 81, 'extra_files': 0, 'surgical_repairs': 3, 'surgical_hunks': 1, 'base_usdc': 1.0, 'extra_bugs_usdc': 1.0}
```

---

## 🥊 Architecture Comparison: MEA vs. Traditional Approaches

| Metric / Feature | Cloud LLM Agents (Devin, SWE-Agent, Copilot) | Classical APR (Tarantula / GenProg) | **MEA Micro-Surgeon (Our Stack)** |
| :--- | :--- | :--- | :--- |
| **Fault Localization Time** | 10s – 30s (Grep / Prompting) | 15 – 45 min (Coverage Matrix) | **`1.13 ms` (Q-RAG 1M Fractal Resonance)** |
| **Patch Synthesis Time** | 5s – 20s (Token generation) | Minutes to hours (Genetic search) | **`6.3 ms – 27.52 ms` (Deterministic AST)** |
| **Total Cycle Latency** | 20s – 60s | Hours | **`28.65 ms` (Sub-30ms full loop)** |
| **Multi-Bug in 1 File** | Often rewrites working functions | Single-hunk limited | **`AST_MULTI` Cascading Hill-Climbing** |
| **Hallucination Risk** | High (Unwanted refactoring) | Low (Rigid templates) | **Zero (Formally verified in Sandbox)** |
| **Recurrence Complexity** | Always `O(Tokens)` (Re-pays every run) | Always `O(Search)` | **Collapses to `O(1)` (Episodic Distillation)** |
| **Security / Execution** | Ephemeral cloud container | Unrestricted local runner | **Bubblewrap (`--unshare-net`, Read-Only FS)** |
| **Monetization Protocol** | Monthly SaaS Subscription | Open Source / Unmonetized | **HTTP 402 + Solana Pay (Pay-Per-Cure)** |

---

## 🚀 Step-by-Step: How to Test & Use MEA on Your Own Machine

The client tools use **100% standard library Python** — **no `pip install`, no API keys, and no heavy dependencies required**.

### Prerequisites
* **Python 3.10+** installed (`python --version`)
* **Git** installed (`git --version`)

---

### Step 1: Clone This Repository
Open your terminal (PowerShell, CMD, Bash, or Zsh) and run:

```bash
git clone https://github.com/Ahavahdev1/mea-quixbugs-benchmark.git
cd mea-quixbugs-benchmark
```

---

### Step 2: Run the Live MIT QuixBugs Benchmark (Free Verification)
Run the automated benchmark script against our live production server on Render:

```bash
python run_benchmark.py
```

> **Note on Render Free Tier:** Our public demo API runs on Render's free tier, which sleeps after inactivity. If the server is sleeping, the very first request may take ~35–50 seconds to wake up; subsequent runs execute in **~1.5 seconds roundtrip**!

**What you will see:**
1. The script clones `jkoppel/QuixBugs` locally;
2. Sends the broken `find_first_in_sorted.py` algorithm to our cloud engine;
3. Receives **`HTTP 402 Payment Required`** with the `SHA-256` cryptographic commitment, masked diff preview, and Solana Pay URI;
4. Demonstrates the fail-closed paywall blocking unverified unlock attempts (`[+] Production Paywall Verified (HTTP 402 Fail-Closed)`).

---

### Step 3: Heal Your Own Broken Python Files from the Terminal (`mea_heal.py`)
Want to test MEA on your own code? Use the **`mea_heal.py`** interactive CLI!

#### Quick Test Example (Create a broken script to try it out):
1. Create a broken Python file `demo_bug.py`:
   ```python
   def can_enter(age: int) -> bool:
       if age > 18:
           return True
       return False
   ```
2. Create its failing test `test_demo_bug.py`:
   ```python
   from demo_bug import can_enter
   assert can_enter(18) is True
   assert can_enter(17) is False
   ```
3. Run MEA in your terminal:
   ```bash
   python mea_heal.py demo_bug.py test_demo_bug.py
   ```

#### Multi-File Usage (Modules with local imports):
If your target script imports other `.py` files in your project, pass them with `--extra`:
```bash
python mea_heal.py main.py test_main.py --extra math_utils.py validators.py
```

#### How the Unlock & Safe Patching Flow Works:
1. MEA runs your code + tests in an isolated sandbox and shows `Tests Passing: X/X`;
2. You inspect the **Masked Diff Preview** and exact **Price Breakdown** before paying anything;
3. Pay the quoted **USDC** amount on Solana Mainnet (via Phantom/Solflare URI or manual transfer using the exact `Memo: mea:<job_id>`);
4. Paste the Solana `tx_signature` directly in the terminal (or run later):
   ```bash
   python mea_heal.py --unlock <JOB_ID> <SOLANA_TX_SIGNATURE> demo_bug.py
   ```
5. `mea_heal.py` verifies `SHA-256(diff + salt) == commitment` locally, creates a safety backup (`demo_bug.py.bak`), and applies the canonical patch cleanly.

---

### Step 4: Automate Repairs Inside Your GitHub Actions (CI/CD)
Add MEA directly to your repository workflow in `.github/workflows/ci.yml`:

```yaml
- name: MEA Micro-Surgeon Auto-Repair
  uses: Ahavahdev1/mea-quixbugs-benchmark/action@main
  with:
    api_url: "https://mea-coder-git-sol.onrender.com"
    target_file: "path/to/broken_file.py"
    test_file: "path/to/test_file.py"
```

---

## 💳 Pay-Per-Cure Transparent Pricing (HTTP 402 Zero-Risk)

You **only pay if the MEA engine proves 100% of your unit tests pass** inside the isolated sandbox — and you see the exact price breakdown upfront before paying a single cent:

| Complexity Tier | Scope Criteria | Base Price | Extra Bug / Surgical Repair |
| :--- | :--- | :--- | :--- |
| **Micro-Fix** | <= 80 lines, single file | **`$0.25 USDC`** | `+$0.25` per extra bug cured |
| **Medium Module** | 81–300 lines or `--extra` (<= 2 files) | **`$1.00 USDC`** | `+$0.50` per extra bug cured |
| **Large Module** | 301–1,000 lines or 3+ `--extra` files | **`$2.50 USDC`** | `+$0.75` per extra bug cured |
| **Monolith** | > 1,000 lines | **`$5.00 USDC`** | `+$1.00` per extra bug cured |

---

## 🔒 Security & Zero-Trust Guarantees

* **Zero-Leak Commit-and-Reveal:** The server never reveals the patch before payment, and the client never trusts the server blindly — the `SHA-256` hash commitment ensures mathematical integrity between the masked preview and the unlocked patch.
* **Atomic Anti-Replay:** Every Solana `tx_signature` is locked atomically in an `SQLite WAL` vault (`BEGIN IMMEDIATE`) tied to a unique `mea:<job_id>` memo and block timestamp window.
* **Hostile Code Isolation:** All untrusted evaluations execute inside stripped subprocess workers (`Bubblewrap` with `--unshare-net`, read-only OS mounts, and kernel `RLIMIT_AS`/`RLIMIT_NPROC` caps in production Linux).
