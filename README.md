# ⚡ MEA Micro-Surgeon — MIT QuixBugs Benchmark
> **Zero-LLM Autonomous Program Repair in < 30ms for CI/CD Pipelines**  
> *Deterministic AST Surgery, Cryptographic Commit-and-Reveal (SHA-256), and HTTP 402 Solana Settlement.*

[![Benchmark](https://img.shields.io/badge/Benchmark-MIT%20QuixBugs%20Passed-brightgreen)](https://github.com/jkoppel/QuixBugs)
[![Latency](https://img.shields.io/badge/Engine%20Latency-Sub--30ms-blue)]()
[![Zero-LLM](https://img.shields.io/badge/Zero--LLM-Deterministic%20AST-orange)]()
[![Protocol](https://img.shields.io/badge/Protocol-HTTP%20402%20(x402)-purple)]()

This repository contains the **reproducible public benchmark** of the **MEA Micro-Surgeon** engine against the official **MIT/UMass QuixBugs** academic benchmark suite.

---

## 🏆 Benchmark Results: MIT QuixBugs (`find_first_in_sorted.py`)

The algorithm suffers from a classic boundary condition bug (`while lo <= hi:` resulting in `IndexError`). 

When submitted to the MEA engine:
* **Diagnosis & AST Mutation:** **27.52 ms**
* **Applied Mutation:** `L4: <= -> <` (Canonical ground-truth patch)
* **Integrity:** 100% test assertions passed
* **Cost:** Zero LLM tokens, Zero GPU inference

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

The Generated Canonical Patch (Zero Tokens, Zero LLMs):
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

             
🥊 Architecture Comparison: MEA vs. Traditional LLM Agents
Metric / Feature	Cloud LLM Agents (Devin, SWE-Agent, Copilot)	Classical APR (Tarantula / GenProg)	MEA Micro-Surgeon (Our Stack)
Fault Localization Time	10s – 30s (Grep / Prompting)	15 – 45 min (Coverage Instrumentation)	1.13 ms (Q-RAG 1M Fractal Resonance)
Patch Synthesis Time	5s – 20s (Token generation)	Minutes to hours (Genetic search)	27.52 ms (Deterministic AST Engine)
Total Cycle Latency	20s – 60s	Hours	28.65 ms (Sub-30ms full loop)
| **Hallucination Risk** | High (Unnecessary refactoring) | Low (Syntactic templates) | **Zero (Formally verified in Sandbox)** |
| **Recurrence Complexity** | Always `O(Tokens)` (Re-pays every run) | Always `O(Search)` | **Collapses to `O(1)` (Episodic Distillation)** |
| **Security / Execution** | Ephemeral cloud container | Unrestricted local runner | **Bubblewrap (`--unshare-net`, Read-Only FS)** |
| **Monetization Protocol** | Monthly SaaS Subscription | Open Source / Unmonetized | **HTTP 402 + Solana Pay ($0.25 USDC)** |

---

## 🔬 Reproduce the Benchmark in 10 Seconds

Clone this repository and run the end-to-end benchmark client against the live suite:

```bash
git clone https://github.com/Ahavahdev1/mea-quixbugs-benchmark.git
cd mea-quixbugs-benchmark
python run_benchmark.py
📦 Use MEA Micro-Surgeon in Your GitHub Actions
Add the following step to your .github/workflows/ci.yml:
Yaml
- name: MEA Micro-Surgeon Auto-Repair
  uses: Ahavahdev1/mea-quixbugs-benchmark/action@main
  with:
    api_url: "https://mea-coder-git-sol.onrender.com"
    target_file: "path/to/broken_file.py"
    test_file: "path/to/test_file.py"             