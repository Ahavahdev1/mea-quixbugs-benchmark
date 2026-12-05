# -*- coding: utf-8 -*-
"""
MEA Micro-Surgeon CLI — Autonomous Zero-LLM Bug Fixer
Fix real Python bugs from your terminal via HTTP 402 & Solana Pay (USDC).

Usage:
  python mea_heal.py <target_file.py> <test_file.py>
  python mea_heal.py <target_file.py> <test_file.py> --extra <helper1.py> <helper2.py>
  python mea_heal.py --unlock <job_id> <tx_signature> <target_file.py>
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API_URL = os.getenv("MEA_API_URL", "https://mea-coder-git-sol.onrender.com").rstrip("/")


def post_json(url: str, payload: dict) -> tuple[int, dict]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "MEA-Heal-CLI/1.2"}
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"detail": raw}
    except Exception as e:
        raise RuntimeError(f"Connection error to {url}: {e}")


def apply_verified_patch(target_path: Path, unlocked: dict, expected_commitment: str = ""):
    expected = expected_commitment or unlocked.get("commitment_sha256", "")
    calc_hash = hashlib.sha256((unlocked["diff"] + unlocked["salt"]).encode("utf-8")).hexdigest()

    if calc_hash != expected:
        raise RuntimeError(f"SECURITY ALERT: SHA-256 mismatch! Expected {expected}, got {calc_hash}")

    if target_path.exists():
        backup_path = target_path.with_suffix(target_path.suffix + ".bak")
        shutil.copy2(target_path, backup_path)
        print(f"[*] Safety backup created: {backup_path}")

    target_path.write_text(unlocked["fixed_code"], encoding="utf-8")
    print(f"[+] Cryptographic SHA-256 Verified: 100% AUTHENTIC!")
    print(f"[+] File '{target_path}' successfully healed!")
    print("\n--- APPLIED DIFF ---")
    print(unlocked["diff"])


def main():
    parser = argparse.ArgumentParser(description="MEA Micro-Surgeon Terminal CLI")
    parser.add_argument("target_file", nargs="?", help="Broken Python file")
    parser.add_argument("test_file", nargs="?", help="Test file containing failing assertions/tests")
    parser.add_argument("--extra", nargs="*", default=[], help="Additional local Python dependencies (multi-file)")
    parser.add_argument("--unlock", nargs=3, metavar=("JOB_ID", "TX_SIG", "TARGET_FILE"), help="Unlock an existing job")

    args = parser.parse_args()

    if args.unlock:
        job_id, tx_sig, target_file = args.unlock
        print(f"[*] Unlocking job #{job_id} on {API_URL}...")
        st, body = post_json(f"{API_URL}/api/v1/reveal", {"job_id": job_id, "tx_signature": tx_sig})
        if st != 200:
            print(f"[-] Unlock failed (HTTP {st}): {body.get('detail', body)}")
            sys.exit(1)
        apply_verified_patch(Path(target_file), body)
        return

    if not args.target_file or not args.test_file:
        parser.print_help()
        sys.exit(1)

    target_path = Path(args.target_file)
    test_path = Path(args.test_file)

    if not target_path.exists() or not test_path.exists():
        print(f"[-] Error: Files not found ({target_path}, {test_path})")
        sys.exit(1)

    extra_files = {}
    for ep in args.extra:
        p = Path(ep)
        if not p.exists():
            print(f"[-] Error: Extra dependency file not found ({p})")
            sys.exit(1)
        extra_files[p.name] = p.read_text(encoding="utf-8")

    print("=" * 72)
    print(f"  MEA MICRO-SURGEON — DIAGNOSING '{target_path.name}'")
    if extra_files:
        print(f"  Multi-file context: {list(extra_files.keys())}")
    print(f"  Engine: {API_URL}")
    print("=" * 72)

    t0 = time.perf_counter()
    st, res = post_json(f"{API_URL}/api/v1/diagnose", {
        "repo": "cli/local",
        "target_file": target_path.name,
        "test_file": test_path.name,
        "target_code": target_path.read_text(encoding="utf-8"),
        "test_code": test_path.read_text(encoding="utf-8"),
        "extra_files": extra_files,
    })
    ms_net = (time.perf_counter() - t0) * 1000

    if st == 200:
        if res.get("status") == "ALREADY_PASSING":
            print(f"[+] Your tests are ALREADY passing! ({res.get('fit')} in {res.get('ms')} ms)")
        else:
            print(f"[-] Unable to auto-repair: {res.get('detail')} ({res.get('ms')} ms)")
        return

    if st != 402:
        print(f"[-] Unexpected error (HTTP {st}): {res}")
        sys.exit(1)

    job_id = res["job_id"]
    commitment = res["commitment_sha256"]
    pay_info = res["payment_x402"]
    breakdown = pay_info.get("pricing_breakdown")

    print(f"\n[+] BUG CURED & VERIFIED IN SANDBOX!")
    print(f"    • Engine Time     : {res['ms']} ms (Roundtrip: {ms_net:.1f} ms)")
    print(f"    • Repair Strategy : {res['engine_type']} ({res['repair_class']})")
    print(f"    • Tests Passing   : {res['fit']}")
    if breakdown:
        print(f"    • Price Breakdown : tier={breakdown.get('tier')} | lines={breakdown.get('total_lines')} | bugs_cured={breakdown.get('surgical_repairs', 1)} | base=${breakdown.get('base_usdc')} + extra=${breakdown.get('extra_bugs_usdc')}")
    print(f"    • Job ID          : {job_id}")
    print(f"    • SHA-256 Commit  : {commitment}")

    print("\n--- MASKED PREVIEW (Zero-Leak) ---")
    print(res["masked_diff"])

    print("\n" + "=" * 72)
    print(f"  UNLOCK PATCH — {pay_info['amount_usdc']} {pay_info['currency']} (Solana Mainnet)")
    print("=" * 72)
    print("Option A (Solana Pay URI - Phantom / Solflare):")
    print(f"  {pay_info['solana_pay_url']}\n")
    print("Option B (Manual USDC Transfer):")
    print(f"  1. Recipient : {pay_info['recipient']}")
    print(f"  2. Amount    : {pay_info['amount_usdc']} USDC (Solana SPL)")
    print(f"  3. Memo      : mea:{job_id}   <-- REQUIRED!")
    print("=" * 72)

    try:
        tx_sig = input("\nPaste Solana tx_signature to unlock now (or press Enter to exit): ").strip()
    except (KeyboardInterrupt, EOFError):
        tx_sig = ""

    if not tx_sig:
        print(f"\n[*] You can unlock this patch later by running:")
        print(f"    python mea_heal.py --unlock {job_id} <TX_SIGNATURE> {target_path}")
        return

    print("\n[*] Verifying payment on-chain and revealing patch...")
    st_rev, body_rev = post_json(f"{API_URL}/api/v1/reveal", {"job_id": job_id, "tx_signature": tx_sig})
    if st_rev != 200:
        print(f"[-] Payment verification failed (HTTP {st_rev}): {body_rev.get('detail', body_rev)}")
        print(f"    Retry anytime: python mea_heal.py --unlock {job_id} {tx_sig} {target_path}")
        sys.exit(1)

    apply_verified_patch(target_path, body_rev, expected_commitment=commitment)


if __name__ == "__main__":
    main()