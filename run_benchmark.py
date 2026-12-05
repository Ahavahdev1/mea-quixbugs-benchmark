# -*- coding: utf-8 -*-
"""
MEA Micro-Surgeon — MIT QuixBugs Public Benchmark Runner
Zero-LLM Autonomous Program Repair Verification Client
"""
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# Substitua abaixo pela URL real do seu servidor no Render (ou passe via argumento)
API_URL = sys.argv[1] if len(sys.argv) > 1 else os.getenv("MEA_API_URL", "https://mea-coder-git-sol.onrender.com").rstrip("/")
TX_SIG = sys.argv[2] if len(sys.argv) > 2 else os.getenv("MEA_TX_SIG", "")

def post_json(url: str, payload: dict) -> tuple[int, dict]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "MEA-QuixBugs-Benchmark/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))
    except Exception as e:
        raise RuntimeError(f"Connection failed to {url}: {e}")

print("=" * 72)
print("  MEA MICRO-SURGEON — MIT QUIXBUGS PUBLIC BENCHMARK")
print(f"  Target API: {API_URL}")
print("=" * 72)

quix_dir = Path("quixbugs_repo")
if not quix_dir.exists():
    print("\n[*] Cloning official MIT benchmark (jkoppel/QuixBugs)...")
    res = subprocess.run(["git", "clone", "--depth", "1", "https://github.com/jkoppel/QuixBugs.git", str(quix_dir)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Git clone failed: {res.stderr}")
    print("[+] Benchmark repository cloned!")

prog_path = quix_dir / "python_programs" / "find_first_in_sorted.py"
target_code = prog_path.read_text(encoding="utf-8")

test_code = (
    "from find_first_in_sorted import find_first_in_sorted\n"
    "assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2\n"
    "assert find_first_in_sorted([1, 2, 3, 4], 6) == -1\n"
    "assert find_first_in_sorted([2, 4, 6, 8, 10], 4) == 1\n"
    "assert find_first_in_sorted([1, 1, 1, 1], 1) == 0\n"
)

print("\n[*] 1. Sending broken algorithm (find_first_in_sorted.py) to MEA API...")
t0 = time.perf_counter()
st_diag, proof = post_json(f"{API_URL}/api/v1/diagnose", {
    "repo": "jkoppel/QuixBugs",
    "target_file": "find_first_in_sorted.py",
    "test_file": "test_find_first_in_sorted.py",
    "target_code": target_code,
    "test_code": test_code
})
roundtrip_ms = (time.perf_counter() - t0) * 1000

if st_diag != 402:
    print(f"[-] Unexpected response: HTTP {st_diag} -> {proof}")
    sys.exit(1)

print("[+] HTTP 402 Payment Required Received!")
print(f"    • Engine Synthesis & Sandbox Time: {proof.get('ms')} ms")
print(f"    • Total Network Roundtrip: {roundtrip_ms:.2f} ms")
print(f"    • Engine Mode: {proof.get('engine_type')} | Rule: {proof.get('repair_class')}")
print(f"    • Sandbox Tests Passing: {proof.get('fit')}")
print(f"    • SHA-256 Commitment: {proof.get('commitment_sha256')}")

print("\n--- MASKED DIFF (Zero-Leak Cryptographic Proof) ---")
print(proof.get("masked_diff"))
print(f"\n[*] Solana Pay URI:\n{proof.get('payment_x402', {}).get('solana_pay_url')}")

tx_to_try = TX_SIG or "SIMULATED_TX_PUBLIC_BENCHMARK_DEMO"
print(f"\n[*] 2. Requesting /reveal with tx: {tx_to_try}...")
st_rev, unlocked = post_json(f"{API_URL}/api/v1/reveal", {
    "job_id": proof["job_id"],
    "tx_signature": tx_to_try
})

if st_rev == 200:
    check_hash = hashlib.sha256((unlocked["diff"] + unlocked["salt"]).encode("utf-8")).hexdigest()
    assert check_hash == proof["commitment_sha256"], "FRAUD ALERT: Commitment hash mismatch!"
    print("[+] Cryptographic SHA-256 Verification: 100% AUTHENTIC!")
    print("\n--- CANONICAL PATCH REVEALED ---")
    print(unlocked["diff"])
    ns = {}
    exec(compile(unlocked["fixed_code"], "find_first_in_sorted.py", "exec"), ns)
    assert ns["find_first_in_sorted"]([3, 4, 5, 5, 5, 5, 6], 5) == 2
    assert ns["find_first_in_sorted"]([1, 2, 3, 4], 6) == -1
    print("[+] Local Execution Check: 100% TESTS PASSED!")
elif st_rev == 402:
    print(f"[+] Production Paywall Verified (HTTP 402 Fail-Closed): {unlocked.get('detail')}")
    print("    (To unlock the full diff on mainnet, settle 0.25 USDC via the Solana Pay URI above and pass the tx signature as 2nd arg.)")
else:
    print(f"[-] Unexpected reveal response: HTTP {st_rev} -> {unlocked}")

print("\n" + "=" * 72)
print(f"  BENCHMARK COMPLETED! ENGINE TIME: {proof.get('ms')} ms")
print("=" * 72)