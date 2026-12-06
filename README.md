# ⚡ MEA Micro-Surgeon — Autonomous Zero-LLM Program Repair

[![API Status](https://img.shields.io/badge/Production%20API-v1.4.0%20(Live)-success)](https://mea-coder-git-sol.onrender.com/health)
[![Core](https://img.shields.io/badge/Core-Zero--LLM%20%7C%20Deterministic%20AST-orange)]()
[![Latency](https://img.shields.io/badge/Synthesis%20Latency-%3C20ms-blue)]()
[![Payments](https://img.shields.io/badge/Settlement-Pix%20(Mercado%20Pago)%20%7C%20Solana%20USDC-14F195?logo=solana)]()
[![Free Trial](https://img.shields.io/badge/Free%20Trial-3%20Cures%20(mea%20trial)-blueviolet)]()

> **The first deterministic, sub-20ms program repair engine for CLI workflows and CI/CD pipelines with cryptographic Zero-Leak Proof (SHA-256 Commit-and-Reveal), dual settlement (Pix EMV & Solana USDC), and automated AST multi-file resolution.**

Instead of sending your proprietary code to slow, probabilistic cloud LLMs (which take 30s–2 minutes, cost dollars per run, and hallucinate broken logic), MEA operates directly on **Abstract Syntax Trees (AST)**, verifies cures in an **isolated sandbox in <20 ms**, and distills verified patterns into an episodic memory for **O(1) recurrence reuse**.

---

## 🎁 Quickstart: 3 Free Credits in 10 Seconds (Try Without Paying)

You don't need a credit card, crypto wallet, or Pix to test MEA on your machine. Every developer gets **3 free surgical cures** on onboarding.

### 1. Install the official CLI
```bash
pip install git+https://github.com/Ahavahdev1/Mea_Coder_git_sol.git

2. Configure the production endpoint & claim your 3 free credits

# Point to the official production cluster
mea config --api-url https://mea-coder-git-sol.onrender.com

# Claim your 3 free welcome cures (binds an API key to your local machine)
mea trial

# Check your balance (shows 3 MEA credits)
mea balance

3. Repair any Python module with failing tests

mea fix path/to/broken_module.py path/to/test_module.py

MEA runs your local pytest to verify the failure.
Resolves sibling dependencies automatically via local AST analysis (extra_files).
Synthesizes and proves the patch in the cloud sandbox (<20 ms).
Debits 1 credit automatically and applies the cryptographically verified patch!
Creates a safety .mea.bak and re-runs pytest locally to confirm the fix.

---

### 👉 PARTE 2 de 4: Manual Completo da CLI (`mea --help`)
*(Cole logo abaixo da Parte 1)*

```markdown
---

## 💻 Complete CLI Reference & Command Manual (`mea --help`)

The CLI binary `mea` exposes subcommands for repairing, billing, balance verification, and CI orchestration.

### Root Help Output
```text
$ mea --help
usage: mea [-h] {fix,trial,topup,balance,login,config} ...

MEA Micro-Surgeon CLI (Zero-LLM Auto-Repair)

positional arguments:
  {fix,trial,topup,balance,login,config}
    fix                 Diagnostica, usa creditos/trial/Pix/Solana e aplica patch validado
    trial               Ativa 3 creditos gratuitos de boas-vindas (sem Pix/cartao)
    topup               Compra pacote de creditos via Pix ou Solana USDC
    balance             Consulta saldo atual em creditos MEA
    login               Salva uma MEA_API_KEY localmente em ~/.mea/config.json
    config              Configura URL padrao da API MEA

options:
  -h, --help            show this help message and exit

Command: mea fix
Diagnoses a broken Python target against its test suite, proves the fix in an isolated cloud sandbox, settles payment (via credits, trial, Pix, or Solana Pay), verifies cryptographic commitments, and patches the file in place.

$ mea fix --help
usage: mea fix [-h] [--pay {auto,credits,trial,pix,solana}] [--yes]
               [--no-backup] [--no-pytest] [--api-url API_URL]
               [--api-key API_KEY]
               target_file test_file

positional arguments:
  target_file           Caminho do arquivo Python com bug
  test_file             Caminho do arquivo de testes unitarios correspondente

options:
  --pay {auto,credits,trial,pix,solana}
                        Estrategia de desbloqueio (default: auto)
  --yes, -y             Aplica o patch sem pedir confirmacao interativa [S/n]
  --no-backup           Nao gera copia preventiva target_file.mea.bak antes de gravar
  --no-pytest           Pula a execucao local de pre e pos-validacao com pytest
  --api-url API_URL     Sobrescreve a URL da API MEA para esta execucao
  --api-key API_KEY     Sobrescreve a MEA_API_KEY para esta execucao

Real Terminal Execution Examples:

# 1. Standard Interactive Fix (Prompts [0/1/2/3] for payment if no credits active):
mea fix src/billing.py tests/test_billing.py

# 2. Fully Automated (Debits credits, skips prompt, skips backup):
mea fix src/billing.py tests/test_billing.py --pay credits --yes --no-backup

# 3. Explicit Pix on-demand fix (forces Pix QR Code in terminal):
mea fix src/billing.py tests/test_billing.py --pay pix

# 4. Explicit Solana on-demand fix:
mea fix src/billing.py tests/test_billing.py --pay solana

Command: mea trial
Claims 3 free welcome credits without entering any payment info. Binds an API key to your local ~/.mea/config.json.

$ mea trial --help
usage: mea trial [-h] [--api-url API_URL]

Command: mea topup
Purchases prepaid credit packs to eliminate per-fix friction. Renders a scannable ASCII QR Code in the terminal and polls the backend until payment confirmation is detected.

$ mea topup --help
usage: mea topup [-h] [--pack {starter,pro,team}] [--pay {pix,solana}]
                 [--api-url API_URL] [--api-key API_KEY]

options:
  --pack {starter,pro,team}
                        starter: 30 creditos (R$ 15,00 / $2.73)
                        pro:     100 creditos (R$ 45,00 / $8.18) [Save 10%]
                        team:    320 creditos (R$ 120,00 / $21.82) [Save 25%]
  --pay {pix,solana}    Metodo de pagamento (pix = Mercado Pago Orders API | solana = Solana Pay USDC)
  --api-url API_URL     Sobrescreve a URL da API MEA
  --api-key API_KEY     Chave existente para recarga (default: le do config local)

Command: mea balance, mea login & mea config

# Check credit balance and micro-repair capacity
mea balance

# Persist an existing API key onto a new workstation or CI runner:
mea login mea_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Set default API target (cloud production or private self-hosted cluster):
mea config --api-url https://mea-coder-git-sol.onrender.com

Configuration Precedence Hierarchy
When executing commands, mea resolves parameters in this order:
Explicit CLI Flags (e.g. --api-url http://..., --api-key mea_live_...)
Environment Variables (MEA_API_URL, MEA_API_KEY)
Local Config File (~/.mea/config.json)
Hardcoded Fallbacks (http://127.0.0.1:8010)


---

## 🧠 Real Benchmark Execution: MIT QuixBugs

We stress-tested MEA on the official MIT/UMass QuixBugs benchmark (50 open-source Python algorithms) and fed it raw CI failure tracebacks:

### Blind Fault Localization & Single-Hunk Repair (`find_first_in_sorted.py`)
```text
===================================================================
1. Full Repo Ingestion (50 algorithms in Numba CSR):  432.73 ms
2. Blind Fault Localization (Q-RAG 1M Resonance):       1.13 ms -> Rank #1: find_first_in_sorted.py
3. Deterministic AST Surgery & Sandbox Verification:   27.52 ms
-------------------------------------------------------------------
⚡ TOTAL OPERATIONAL CYCLE TIME:                        28.65 ms!
===================================================================
Canonical Patch Generated (ground-truth 1-character boundary fix, zero hallucinations):
Diff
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
Cascading Multi-Bug Surgery (AST_MULTI Gradient Descent)
In an 81-line module with 3 independent bugs (>, -, and ==) failing 4 assertions, MEA climbed the passing gradient in a single operational cycle:
Text
HTTP: 402 | Engine: AST_MULTI | Fit: 4/4 PASSED | Repairs: L81: == -> != + distill + distill

## 🥊 Architecture Comparison

| Metric / Capability | Cloud LLM Agents (Devin, Copilot, SWE-Agent) | Classical APR (GenProg / Tarantula) | MEA Micro-Surgeon (v1.4.0) |
| :--- | :--- | :--- | :--- |
| **Fault Localization** | 10s – 45s (Grep / Prompting) | 15 – 45 min (Coverage Matrix) | **1.13 ms** (Q-RAG 1M Resonance) |
| **Patch Synthesis Time** | 5s – 30s (Token streaming) | Minutes to hours (Genetic search) | **5.5 ms – 27 ms** (Deterministic AST) |
| **Total Cycle Latency** | 20s – 60s | Hours | **< 30 ms** (Sub-second roundtrip) |
| **Hallucination Risk** | High (Unwanted refactoring/breaking APIs) | Low (Template-locked) | **Zero** (Formally proven in Sandbox) |
| **Multi-File Context** | High token ingestion cost | Unsupported / Single file | **Automatic AST Tree Discovery** |
| **Recurrence Complexity** | Always `O(Tokens)` (Re-pays every run) | Always `O(Search)` | **Collapses to `O(1)`** (Episodic Distillation) |
| **Sandbox Security** | Ephemeral cloud container | Unrestricted local runner | **Bubblewrap (`--unshare-net`) + settrace** |
| **Monetization Protocol** | Monthly SaaS ($20–$500/mo) | Unmonetized / Academic | **HTTP 402 + Pix / Solana Pay** |


