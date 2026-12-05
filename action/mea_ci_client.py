# -*- coding: utf-8 -*-
"""
MEA Micro-Surgeon CI Client (GitHub Action Runner)
Modos:
  python mea_ci_client.py diagnose <target_file> <test_file>
  python mea_ci_client.py unlock <job_id> <tx_signature> <expected_commitment>
  python mea_ci_client.py issue <issue_body_file>
"""
import ast
import difflib
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path


def call_json(url: str, payload: dict) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, {"raw": raw}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, {"error": raw}


def formatar_comentario_pr(proof: dict, target_file: str) -> str:
    pay = proof["payment_x402"]
    fence = chr(96) * 3
    return (
        f"### MEA Micro-Surgeon — Prova Zero-Leak de Auto-Reparo (Zero-LLM)\n\n"
        f"| Metrica | Resultado Verificado |\n"
        f"| :--- | :--- |\n"
        f"| **Arquivo Alvo** | `{target_file}` |\n"
        f"| **Testes apos Reparo** | `{proof['fit']}` PASSED em **{proof['ms']} ms** |\n"
        f"| **Classe da Mutacao** | `{proof['engine_type']}` (`{proof['repair_class']}`) |\n"
        f"| **Compromisso Criptografico (SHA-256)** | `{proof['commitment_sha256']}` |\n\n"
        f"#### Preview Mascarado (Zero-Leak):\n"
        f"{fence}diff\n{proof['masked_diff']}\n{fence}\n\n"
        f"---\n"
        f"#### Desbloquear Patch via Solana (x402 USDC)\n"
        f"* **Valor:** `{pay['amount_usdc']} {pay['currency']}` (taxa < $0.001, liquidacao < 1s)\n"
        f"* **Carteira Destino:** `{pay['recipient']}`\n"
        f"* **Link Solana Pay:** `{pay['solana_pay_url']}`\n"
        f"* **Job ID:** `{proof['job_id']}`\n\n"
        f"> Apos o pagamento, comente `/mea-unlock {proof['job_id']} <TX_SIGNATURE>` para aplicar o commit validado contra o SHA-256 acima!\n"
    )


def modo_diagnose(api_url: str, target_file: str, test_file: str):
    payload = {
        "repo": os.getenv("GITHUB_REPOSITORY", "local/demo"),
        "pr_number": int(os.getenv("PR_NUMBER", "1")),
        "target_file": target_file,
        "test_file": test_file,
        "target_code": Path(target_file).read_text(encoding="utf-8-sig"),
        "test_code": Path(test_file).read_text(encoding="utf-8-sig"),
    }
    code, body = call_json(f"{api_url}/api/v1/diagnose", payload)
    if code == 402:
        md = formatar_comentario_pr(body, target_file)
        print(md)
        Path("mea_pr_comment.md").write_text(md, encoding="utf-8")
        Path("mea_last_job.json").write_text(json.dumps(body, indent=2), encoding="utf-8")
    else:
        print(json.dumps(body, indent=2, ensure_ascii=False))


def modo_unlock(api_url: str, job_id: str, tx_signature: str, expected_commitment: str = ""):
    code, body = call_json(f"{api_url}/api/v1/reveal", {
        "job_id": job_id,
        "tx_signature": tx_signature,
    })
    if code != 200:
        print(f"[-] Falha ao desbloquear ({code}): {body}")
        sys.exit(1)

    calc_hash = hashlib.sha256((body["diff"] + body["salt"]).encode("utf-8")).hexdigest()
    alvo_hash = expected_commitment or body["commitment_sha256"]
    if calc_hash != alvo_hash:
        print(f"[-] ALERTA DE INTEGRIDADE: SHA-256 divergente! Esperado={alvo_hash}, Obtido={calc_hash}")
        sys.exit(1)

    repo_root = Path.cwd().resolve()
    target_path = (repo_root / body["target_file"]).resolve()
    if not target_path.is_relative_to(repo_root):
        print(f"[-] ALERTA DE SEGURANCA: caminho invalido fora do repositorio: {body['target_file']}")
        sys.exit(1)

    if target_path.exists():
        orig_lines = target_path.read_text(encoding="utf-8-sig").splitlines()
        fixed_lines = body["fixed_code"].splitlines()
        expected_hunks = list(difflib.unified_diff(orig_lines, fixed_lines, lineterm=""))[2:]
        received_hunks = body["diff"].splitlines()[2:]
        if expected_hunks != received_hunks:
            print("[-] ALERTA DE INTEGRIDADE: fixed_code nao corresponde ao diff assinado pelo SHA-256!")
            sys.exit(1)

    target_path.write_text(body["fixed_code"], encoding="utf-8")

    fence = chr(96) * 3
    unlock_md = (
        f"### MEA Micro-Surgeon — Patch Desbloqueado (SHA-256 Verificado)\n\n"
        f"* **Job ID:** `{body['job_id']}`\n"
        f"* **Arquivo:** `{body['target_file']}`\n"
        f"* **Comprovante:** `{body.get('payment_proof', 'OK')}`\n\n"
        f"#### Codigo Corrigido:\n"
        f"{fence}python\n{body['fixed_code']}\n{fence}\n\n"
        f"#### Diff Validado:\n"
        f"{fence}diff\n{body['diff']}\n{fence}\n"
    )
    Path("mea_unlock_comment.md").write_text(unlock_md, encoding="utf-8")
    print(f"[+] Commit-and-Reveal SHA-256 autentico! Arquivo `{body['target_file']}` atualizado com o patch!")


def _extrair_defs_e_asserts_ast(codigo: str) -> tuple[str, str]:
    tree = ast.parse(codigo)
    linhas = codigo.splitlines()
    def_parts, assert_parts = [], []
    for node in tree.body:
        seg = "\n".join(linhas[node.lineno - 1 : node.end_lineno])
        if isinstance(node, ast.Assert):
            assert_parts.append(seg)
        elif isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            assert_parts.append(f"{seg}\n{node.name}()")
        else:
            def_parts.append(seg)
    return "\n\n".join(def_parts), "\n".join(assert_parts)


def modo_issue(api_url: str, issue_body_file: str):
    texto = Path(issue_body_file).read_text(encoding="utf-8-sig")
    fence = chr(96) * 3
    blocos = re.findall(rf"{fence}(?:python|py)?\s*\n(.*?){fence}", texto, re.DOTALL | re.IGNORECASE)
    if not blocos:
        print("[*] Nenhum bloco de codigo Python encontrado na Issue. Use /ler ou mencione o arquivo alvo.")
        return

    codigo = blocos[0].strip()
    if "assert " not in codigo:
        print("[*] Bloco encontrado na Issue sem assertions executaveis. Encaminhar para analise AST / Blast Radius.")
        return

    try:
        defs, asserts = _extrair_defs_e_asserts_ast(codigo)
    except SyntaxError as e:
        print(f"[*] Erro de sintaxe no snippet da Issue: {e}")
        return

    payload = {
        "repo": os.getenv("GITHUB_REPOSITORY", "local/demo"),
        "pr_number": int(os.getenv("ISSUE_NUMBER", "1")),
        "target_file": "issue_snippet.py",
        "test_file": "issue_asserts.py",
        "target_code": defs,
        "test_code": asserts,
    }
    code, body = call_json(f"{api_url}/api/v1/diagnose", payload)
    if code == 402:
        md = formatar_comentario_pr(body, "issue_snippet.py")
        print(md)
        Path("mea_issue_comment.md").write_text(md, encoding="utf-8")
    else:
        print(json.dumps(body, indent=2, ensure_ascii=False))


def main():
    api_url = os.getenv("MEA_API_URL", "http://127.0.0.1:8010")
    if len(sys.argv) < 2:
        print("Uso: mea_ci_client.py <diagnose|unlock|issue> ...")
        sys.exit(1)

    cmd = sys.argv[1].lower()
    if cmd == "diagnose":
        modo_diagnose(api_url, sys.argv[2], sys.argv[3])
    elif cmd == "unlock":
        exp = sys.argv[4] if len(sys.argv) > 4 else ""
        modo_unlock(api_url, sys.argv[2], sys.argv[3], exp)
    elif cmd == "issue":
        modo_issue(api_url, sys.argv[2])
    else:
        modo_diagnose(api_url, sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()