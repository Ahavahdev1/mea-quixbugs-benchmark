# -*- coding: utf-8 -*-
"""
MEA Micro-Surgeon CLI & CI Client
Compativel 100% com GitHub Actions (stdlib pura) e CLI local (`mea`).

Comandos CLI:
  mea fix <target_file> <test_file> [--pay auto|credits|pix|solana] [--yes] [--no-pytest]
  mea topup [--pack starter|pro|team] [--pay pix|solana]
  mea balance
  mea login <api_key>
  mea config [--api-url URL]

Comandos CI (preservados para action.yml):
  python mea_ci_client.py diagnose <target_file> <test_file>
  python mea_ci_client.py unlock <job_id> <tx_signature> [expected_commitment]
  python mea_ci_client.py issue <issue_body_file>
"""
import argparse
import ast
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CONFIG_PATH = Path.home() / ".mea" / "config.json"


def _load_config() -> dict:
    if CONFIG_PATH.exists():
        try:
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_config(cfg: dict):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    if os.name != "nt":
        try:
            os.chmod(CONFIG_PATH, 0o600)
        except Exception:
            pass


def _resolve_api_url(cli_url: str | None = None) -> str:
    if cli_url:
        return cli_url.rstrip("/")
    env_url = os.getenv("MEA_API_URL", "").strip()
    if env_url:
        return env_url.rstrip("/")
    cfg = _load_config()
    return (cfg.get("api_url") or "http://127.0.0.1:8010").rstrip("/")


def _resolve_api_key(cli_key: str | None = None) -> str:
    if cli_key:
        return cli_key.strip()
    env_key = os.getenv("MEA_API_KEY", "").strip()
    if env_key:
        return env_key
    cfg = _load_config()
    return (cfg.get("api_key") or "").strip()


def call_json(url: str, payload: dict | None = None, method: str = "POST", headers: dict | None = None) -> tuple[int, dict]:
    req_headers = {"Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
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


def coletar_extra_files(target_file: str, test_file: str, max_files: int = 12, max_bytes: int = 200_000) -> dict[str, str]:
    """Descobre modulos .py locais importados pelo alvo/testes via AST (Receita B)."""
    repo_root = Path.cwd().resolve()
    t_path = Path(target_file).resolve()
    tst_path = Path(test_file).resolve()
    ignorados = {t_path, tst_path}
    search_dirs = list(dict.fromkeys([t_path.parent, tst_path.parent, repo_root]))

    extra: dict[str, str] = {}
    fila = [t_path, tst_path]
    visitados: set[Path] = set()
    total_bytes = 0

    while fila and len(extra) < max_files:
        atual = fila.pop(0)
        if atual in visitados or not atual.exists():
            continue
        visitados.add(atual)
        try:
            tree = ast.parse(atual.read_text(encoding="utf-8-sig"))
        except Exception:
            continue

        nomes_mod: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    nomes_mod.append(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                nomes_mod.append(node.module)

        for mod in nomes_mod:
            rel_parts = mod.split(".")
            for base_d in search_dirs:
                cand = (base_d / Path(*rel_parts)).with_suffix(".py").resolve()
                if not cand.exists():
                    cand = (base_d / f"{rel_parts[-1]}.py").resolve()
                if (
                    cand.exists()
                    and cand.is_file()
                    and cand not in ignorados
                    and cand.is_relative_to(repo_root)
                ):
                    key_name = cand.name
                    if key_name not in extra:
                        conteudo = cand.read_text(encoding="utf-8-sig")
                        if total_bytes + len(conteudo.encode("utf-8")) <= max_bytes:
                            extra[key_name] = conteudo
                            total_bytes += len(conteudo.encode("utf-8"))
                            fila.append(cand)
                    break

    return extra


def _imprimir_qr_terminal(conteudo: str):
    """Imprime QR Code no terminal se `qrcode` estiver instalado, com fallback seguro para CI."""
    try:
        import qrcode
        qr = qrcode.QRCode(border=1)
        qr.add_data(conteudo)
        qr.make(fit=True)
        print("")
        qr.print_ascii(invert=True)
        print("")
    except Exception:
        print("\n[Dica] Instale com `pip install -e .` para exibir QR Code direto no terminal.\n")


def _validar_e_aplicar_unlock(body: dict, expected_commitment: str = "", backup: bool = False, interactive: bool = False) -> bool:
    calc_hash = hashlib.sha256((body["diff"] + body["salt"]).encode("utf-8")).hexdigest()
    alvo_hash = expected_commitment or body["commitment_sha256"]
    if calc_hash != alvo_hash:
        print(f"[-] ALERTA DE INTEGRIDADE: SHA-256 divergente! Esperado={alvo_hash}, Obtido={calc_hash}")
        return False

    repo_root = Path.cwd().resolve()
    target_path = (repo_root / body["target_file"]).resolve()
    if not target_path.is_relative_to(repo_root):
        print(f"[-] ALERTA DE SEGURANCA: caminho invalido fora do repositorio: {body['target_file']}")
        return False

    if target_path.exists():
        orig_lines = target_path.read_text(encoding="utf-8-sig").splitlines()
        fixed_lines = body["fixed_code"].splitlines()
        expected_hunks = list(difflib.unified_diff(orig_lines, fixed_lines, lineterm=""))[2:]
        received_hunks = body["diff"].splitlines()[2:]
        if expected_hunks != received_hunks:
            print("[-] ALERTA DE INTEGRIDADE: fixed_code nao corresponde ao diff assinado pelo SHA-256!")
            return False

    if interactive:
        print("\n--- DIFF VALIDADO (SHA-256 AUTENTICO) ---")
        print(body["diff"])
        resp = input(f"\nAplicar patch em `{body['target_file']}`? [S/n]: ").strip().lower()
        if resp in ("n", "nao", "no"):
            print("[*] Aplicacao cancelada pelo usuario. Nenhum arquivo alterado.")
            return False

    if backup and target_path.exists():
        bak = target_path.with_suffix(target_path.suffix + ".mea.bak")
        bak.write_text(target_path.read_text(encoding="utf-8-sig"), encoding="utf-8")
        print(f"[*] Backup salvo em `{bak.name}`")

    target_path.write_text(body["fixed_code"], encoding="utf-8")
    return True


def formatar_comentario_pr(proof: dict, target_file: str) -> str:
    pay = proof["payment_x402"]
    fence = chr(96) * 3
    brl_txt = f" | Pix: `R$ {pay['amount_brl']:.2f}`" if pay.get("amount_brl") else ""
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
        f"* **Valor:** `{pay['amount_usdc']} {pay['currency']}`{brl_txt} (taxa < $0.001, liquidacao < 1s)\n"
        f"* **Carteira Destino:** `{pay['recipient']}`\n"
        f"* **Link Solana Pay:** `{pay['solana_pay_url']}`\n"
        f"* **Job ID:** `{proof['job_id']}`\n\n"
        f"> Apos o pagamento, comente `/mea-unlock {proof['job_id']} <TX_SIGNATURE>` para aplicar o commit validado contra o SHA-256 acima!\n"
    )


def modo_diagnose(api_url: str, target_file: str, test_file: str):
    extra_files = coletar_extra_files(target_file, test_file)
    payload = {
        "repo": os.getenv("GITHUB_REPOSITORY", "local/demo"),
        "pr_number": int(os.getenv("PR_NUMBER", "1")),
        "target_file": target_file,
        "test_file": test_file,
        "target_code": Path(target_file).read_text(encoding="utf-8-sig"),
        "test_code": Path(test_file).read_text(encoding="utf-8-sig"),
        "extra_files": extra_files,
    }
    code, body = call_json(f"{api_url}/api/v1/diagnose", payload)
    if code == 402:
        api_key = _resolve_api_key()
        if api_key and os.getenv("MEA_AUTO_UNLOCK", "0") == "1":
            st, unl = call_json(
                f"{api_url}/api/v1/reveal-with-credits",
                {"job_id": body["job_id"]},
                headers={"Authorization": f"Bearer {api_key}"},
            )
            if st == 200 and _validar_e_aplicar_unlock(unl, body["commitment_sha256"]):
                print(f"[+] Auto-unlock via creditos MEA concluido ({unl.get('payment_proof')})!")
                return

        md = formatar_comentario_pr(body, target_file)
        print(md)
        Path("mea_pr_comment.md").write_text(md, encoding="utf-8")
        Path("mea_last_job.json").write_text(json.dumps(body, indent=2), encoding="utf-8")
    else:
        print(json.dumps(body, indent=2, ensure_ascii=False))


def modo_unlock(api_url: str, job_id: str, tx_signature: str, expected_commitment: str = "", payment_network: str = "solana"):
    code, body = call_json(f"{api_url}/api/v1/reveal", {
        "job_id": job_id,
        "tx_signature": tx_signature,
        "payment_network": payment_network,
    })
    if code != 200:
        print(f"[-] Falha ao desbloquear ({code}): {body}")
        sys.exit(1)

    if not _validar_e_aplicar_unlock(body, expected_commitment=expected_commitment):
        sys.exit(1)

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


def _run_local_pytest(test_file: str) -> tuple[bool | None, str]:
    try:
        p = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", test_file],
            capture_output=True,
            text=True,
            timeout=20,
        )
        out = (p.stdout + "\n" + p.stderr).strip()
        if "No module named pytest" in out:
            return None, ""
        return p.returncode == 0, out
    except Exception:
        return None, ""


def _fluxo_trial(api_url: str) -> str:
    st, data = call_json(f"{api_url}/api/v1/credits/trial", {})
    if st != 200:
        print(f"[-] {data.get('detail', data)}")
        return ""
    cfg = _load_config()
    cfg["api_url"] = api_url
    cfg["api_key"] = data["api_key"]
    _save_config(cfg)
    print(f"\n[+] {data['message']}")
    print(f"[+] Sua MEA_API_KEY gratuita foi salva em `{CONFIG_PATH}`:\n    {data['api_key']}")
    return data["api_key"]


def _fluxo_topup(api_url: str, pack_id: str | None = None, pay_method: str | None = None, api_key: str = "") -> str:
    st_p, packs_data = call_json(f"{api_url}/api/v1/credits/packs", method="GET")
    if st_p != 200:
        print(f"[-] Erro ao buscar pacotes ({st_p}): {packs_data}")
        return ""

    packs = packs_data["packs"]
    if not pack_id:
        print("\n=== PACOTES DE CREDITOS MEA ===")
        keys = list(packs.keys())
        for idx, pk in enumerate(keys, 1):
            info = packs[pk]
            badge = f" [{info['badge']}]" if info.get("badge") else ""
            print(f"  [{idx}] {pk:<8} -> {info['credits']} creditos{badge} | Pix: R$ {info['pay_brl']:.2f} | Solana: ${info['pay_usdc']:.2f} USDC")
        esc = input("\nEscolha o pacote [1/2/3 ou nome]: ").strip().lower()
        if esc.isdigit() and 1 <= int(esc) <= len(keys):
            pack_id = keys[int(esc) - 1]
        elif esc in packs:
            pack_id = esc
        else:
            print("[-] Opcao invalida.")
            return ""

    if not pay_method:
        m = input("Metodo de pagamento ([1] Pix Mercado Pago / [2] Solana USDC) [1]: ").strip()
        pay_method = "solana" if m == "2" else "mercadopago_pix"
    elif pay_method == "pix":
        pay_method = "mercadopago_pix"

    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    st_c, checkout = call_json(
        f"{api_url}/api/v1/credits/checkout",
        {"pack_id": pack_id, "payment_network": pay_method},
        headers=headers,
    )
    if st_c != 200:
        print(f"[-] Erro ao iniciar recarga ({st_c}): {checkout}")
        return ""

    topup_id = checkout["topup_id"]
    if pay_method == "mercadopago_pix":
        print(f"\n[+] Pix gerado para {checkout['pack_name']} — R$ {checkout['amount_brl']:.2f}")
        if checkout.get("qr_code"):
            _imprimir_qr_terminal(checkout["qr_code"])
            print(f"Pix Copia e Cola:\n{checkout['qr_code']}\n")
        if checkout.get("ticket_url"):
            print(f"Ticket/Sandbox URL: {checkout['ticket_url']}\n")
        print(f"Aguardando confirmacao do Pix (Order {checkout['order_id']})... (Ctrl+C para cancelar)")
        while True:
            st_cl, claim = call_json(
                f"{api_url}/api/v1/credits/claim",
                {"topup_id": topup_id, "tx_signature": checkout["order_id"]},
            )
            if st_cl == 200:
                break
            if st_cl not in (402, 404):
                print(f"[-] Erro ao verificar Pix ({st_cl}): {claim}")
                return ""
            time.sleep(3)
    else:
        print(f"\n[+] Solana Pay para {checkout['pack_name']} — ${checkout['amount_usdc']:.2f} USDC")
        _imprimir_qr_terminal(checkout["solana_pay_url"])
        print(f"Solana Pay URL:\n{checkout['solana_pay_url']}\n")
        print(f"Aguardando confirmacao on-chain (memo mea_topup:{topup_id})... (Ctrl+C para cancelar)")
        tx_sig = ""
        while not tx_sig:
            st_f, found = call_json(f"{api_url}/api/v1/solana/find-tx/{topup_id}?kind=topup", method="GET")
            if st_f == 200 and found.get("found"):
                tx_sig = found["tx_signature"]
                break
            time.sleep(2.5)
        st_cl, claim = call_json(
            f"{api_url}/api/v1/credits/claim",
            {"topup_id": topup_id, "tx_signature": tx_sig},
        )
        if st_cl != 200:
            print(f"[-] Erro ao resgatar creditos ({st_cl}): {claim}")
            return ""

    cfg = _load_config()
    cfg["api_url"] = api_url
    final_key = claim.get("api_key") or api_key
    if claim.get("api_key"):
        cfg["api_key"] = claim["api_key"]
    _save_config(cfg)

    print(f"\n[+] {claim['added_credits']} creditos adicionados! Novo saldo: {claim['credits']} creditos MEA")
    if claim.get("api_key"):
        print(f"[+] Sua MEA_API_KEY foi salva em `{CONFIG_PATH}`:\n    {claim['api_key']}")
        print("    (Guarde em local seguro; ela tambem pode ser usada no Secret MEA_API_KEY do GitHub!)")
    return final_key


def modo_fix(
    api_url: str,
    target_file: str,
    test_file: str,
    pay_mode: str = "auto",
    yes: bool = False,
    backup: bool = True,
    run_pytest: bool = True,
    api_key: str = "",
):
    if not Path(target_file).exists() or not Path(test_file).exists():
        print(f"[-] Arquivo nao encontrado: target={target_file} test={test_file}")
        sys.exit(1)

    if run_pytest:
        ok_pre, out_pre = _run_local_pytest(test_file)
        if ok_pre is True:
            print(f"[+] `{test_file}` ja esta passando localmente via pytest! Nada para reparar.")
            return
        elif ok_pre is False:
            print(f"[*] Falha confirmada localmente em `{test_file}`. Acionando MEA Micro-Surgeon...")

    extra_files = coletar_extra_files(target_file, test_file)
    if extra_files:
        print(f"[*] Contexto AST extra descoberto: {', '.join(extra_files.keys())}")

    print(f"[*] Conectando em {api_url} (sintese AST Zero-LLM)...")
    payload = {
        "repo": os.getenv("GITHUB_REPOSITORY", Path.cwd().name),
        "pr_number": 0,
        "target_file": target_file,
        "test_file": test_file,
        "target_code": Path(target_file).read_text(encoding="utf-8-sig"),
        "test_code": Path(test_file).read_text(encoding="utf-8-sig"),
        "extra_files": extra_files,
    }
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else None
    code, body = call_json(f"{api_url}/api/v1/diagnose", payload, headers=headers)
    if code == 200:
        print(f"[*] Status: {body.get('status')} | {body}")
        return
    if code == 429:
        print(f"[-] Rate Limit: {body.get('detail', body)}")
        sys.exit(1)
    if code != 402:
        print(f"[-] Erro na API ({code}): {body}")
        sys.exit(1)

    pay_info = body["payment_x402"]
    cost_cr = pay_info.get("credits_cost", 1)
    trial_avail = pay_info.get("trial_credits_available", 0)
    print("\n=== MEA MICRO-SURGEON — PROVA ZERO-LEAK ===")
    print(f"  Arquivo:     {target_file}")
    print(f"  Testes:      {body['fit']} PASSED em {body['ms']} ms")
    print(f"  Mutacao:     {body['engine_type']} ({body['repair_class']})")
    print(f"  Commitment:  {body['commitment_sha256']}")
    print(f"  Custo:       {cost_cr} credito(s) MEA  |  Avulso: Pix R$ {pay_info.get('amount_brl', 0.0):.2f} ou ${pay_info['amount_usdc']:.2f} USDC")

    spec = body.get("specification_audit")
    if spec and spec.get("is_ambiguous"):
        print(f"  [!] AUDITORIA DE ESPECIFICACAO: Ambiguidade detectada ({spec['competing_count']} solucoes plausiveis)")
        disc = spec.get("discriminator_call")
        div = spec.get("divergence")
        if disc and div:
            print(f"      Entrada divergente: {disc}")
            print(f"        ? Patch [{div['patch_a'][0]}]: retorna {div['patch_a'][1]}")
            print(f"        ? Patch [{div['patch_b'][0]}]: retorna {div['patch_b'][1]}")
            print(f"      ?? Sugestao: adicione `assert {disc} == <VALOR>` no pytest para desambiguar")
    print("\n" + body["masked_diff"] + "\n")

    job_id = body["job_id"]
    commitment = body["commitment_sha256"]
    unlocked_body = None

    if pay_mode in ("auto", "credits") and api_key:
        st_cr, unl = call_json(
            f"{api_url}/api/v1/reveal-with-credits",
            {"job_id": job_id},
            headers={"Authorization": f"Bearer {api_key}"},
        )
        if st_cr == 200:
            print(f"[+] {unl.get('payment_proof')}")
            unlocked_body = unl
        else:
            print(f"[!] Creditos indisponiveis: {unl.get('detail', unl)}")
            if pay_mode == "credits":
                sys.exit(1)

    if unlocked_body is None:
        escolha = pay_mode
        if escolha == "auto":
            print("Como deseja desbloquear este patch?")
            if not api_key and trial_avail > 0:
                print(f"  [0] Ativar {trial_avail} creditos GRATIS de boas-vindas (sem Pix/cartao)")
            print(f"  [1] Pix avulso (Mercado Pago ? R$ {pay_info.get('amount_brl', 1.50):.2f})")
            print(f"  [2] Solana Pay (${pay_info['amount_usdc']:.2f} USDC)")
            print("  [3] Comprar pacote de creditos (30 creditos por R$ 15,00)")
            raw_esc = input("Escolha [0/1/2/3]: " if (not api_key and trial_avail > 0) else "Escolha [1/2/3]: ").strip()
            escolha = {"0": "trial", "1": "pix", "2": "solana", "3": "topup"}.get(raw_esc, "pix")

        if escolha == "trial":
            trial_key = _fluxo_trial(api_url)
            if not trial_key:
                sys.exit(1)
            st_cr, unlocked_body = call_json(f"{api_url}/api/v1/reveal-with-credits", {"job_id": job_id}, headers={"Authorization": f"Bearer {trial_key}"})
            if st_cr != 200:
                print(f"[-] Falha no reveal com trial: {unlocked_body}")
                sys.exit(1)
            print(f"[+] {unlocked_body.get('payment_proof')}")
        elif escolha == "topup":
            new_key = _fluxo_topup(api_url, api_key=api_key)
            if not new_key:
                sys.exit(1)
            st_cr, unlocked_body = call_json(f"{api_url}/api/v1/reveal-with-credits", {"job_id": job_id}, headers={"Authorization": f"Bearer {new_key}"})
            if st_cr != 200:
                print(f"[-] Falha no reveal apos topup: {unlocked_body}")
                sys.exit(1)
        elif escolha == "pix":
            st_px, px = call_json(f"{api_url}/api/v1/pix/checkout", {"job_id": job_id})
            if st_px != 200:
                print(f"[-] Falha ao gerar Pix ({st_px}): {px}")
                sys.exit(1)
            print(f"\n[+] Pix gerado: R$ {px['amount_brl']:.2f} (Order {px['order_id']})")
            if px.get("qr_code"):
                _imprimir_qr_terminal(px["qr_code"])
                print(f"Pix Copia e Cola:\n{px['qr_code']}\n")
            if px.get("ticket_url"):
                print(f"Ticket/Sandbox URL: {px['ticket_url']}\n")
            print("Aguardando confirmacao do Pix... (Ctrl+C para cancelar)")
            while True:
                st_r, res_r = call_json(
                    f"{api_url}/api/v1/reveal",
                    {"job_id": job_id, "tx_signature": px["order_id"], "payment_network": "mercadopago_pix"},
                )
                if st_r == 200:
                    unlocked_body = res_r
                    break
                if st_r not in (402, 404):
                    print(f"[-] Erro no reveal ({st_r}): {res_r}")
                    sys.exit(1)
                time.sleep(3)
        else:
            print(f"\n[+] Solana Pay — ${pay_info['amount_usdc']:.2f} USDC")
            _imprimir_qr_terminal(pay_info["solana_pay_url"])
            print(f"Solana Pay URL:\n{pay_info['solana_pay_url']}\n")
            print(f"Aguardando transacao on-chain (memo mea:{job_id})... (Ctrl+C para cancelar)")
            tx_sig = ""
            while not tx_sig:
                st_f, found = call_json(f"{api_url}/api/v1/solana/find-tx/{job_id}?kind=job", method="GET")
                if st_f == 200 and found.get("found"):
                    tx_sig = found["tx_signature"]
                    break
                time.sleep(2.5)
            st_r, res_r = call_json(
                f"{api_url}/api/v1/reveal",
                {"job_id": job_id, "tx_signature": tx_sig, "payment_network": "solana"},
            )
            if st_r != 200:
                print(f"[-] Erro no reveal Solana ({st_r}): {res_r}")
                sys.exit(1)
            unlocked_body = res_r

    if not _validar_e_aplicar_unlock(unlocked_body, expected_commitment=commitment, backup=backup, interactive=not yes):
        sys.exit(1)

    print(f"[+] Patch aplicado com sucesso em `{target_file}` (SHA-256 validado)!")
    if run_pytest:
        ok_post, out_post = _run_local_pytest(test_file)
        if ok_post is True:
            print(f"[+] Verificacao local pytest: PASSED!\n{out_post}")
        elif ok_post is False:
            print(f"[!] Atencao: pytest local retornou falha:\n{out_post}")


def modo_balance(api_url: str, api_key: str):
    if not api_key:
        print("[-] Nenhuma MEA_API_KEY configurada. Use `mea topup` ou `mea login <key>`.")
        sys.exit(1)
    st, data = call_json(
        f"{api_url}/api/v1/credits/balance",
        method="GET",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    if st != 200:
        print(f"[-] Erro ({st}): {data}")
        sys.exit(1)
    print(f"[+] Chave: {data['key_prefix']}... | Saldo: ${data['balance_usdc']:.2f} USDC (~{data['micro_repairs_equiv']} micro-reparos)")


def main():
    if len(sys.argv) < 2:
        print("Uso: mea <fix|topup|balance|login|config|diagnose|unlock|issue> ...")
        sys.exit(1)

    cmd = sys.argv[1].lower()
    legacy_cmds = {"diagnose", "unlock", "issue"}
    known_cli_cmds = {"fix", "trial", "topup", "balance", "login", "config", "-h", "--help"}

    if cmd in legacy_cmds or cmd not in known_cli_cmds:
        api_url = _resolve_api_url()
        if cmd == "diagnose":
            modo_diagnose(api_url, sys.argv[2], sys.argv[3])
        elif cmd == "unlock":
            exp = sys.argv[4] if len(sys.argv) > 4 else ""
            net = sys.argv[5] if len(sys.argv) > 5 else "solana"
            modo_unlock(api_url, sys.argv[2], sys.argv[3], exp, payment_network=net)
        elif cmd == "issue":
            modo_issue(api_url, sys.argv[2])
        else:
            modo_diagnose(api_url, sys.argv[1], sys.argv[2])
        return

    parser = argparse.ArgumentParser(prog="mea", description="MEA Micro-Surgeon CLI (Zero-LLM Auto-Repair)")
    sub = parser.add_subparsers(dest="subcmd", required=True)

    p_fix = sub.add_parser("fix", help="Diagnostica, paga/usa saldo e aplica patch validado localmente")
    p_fix.add_argument("target_file")
    p_fix.add_argument("test_file")
    p_fix.add_argument("--pay", choices=["auto", "credits", "trial", "pix", "solana"], default="auto")
    p_fix.add_argument("--yes", "-y", action="store_true", help="Aplica sem pedir confirmacao interativa")
    p_fix.add_argument("--no-backup", action="store_true", help="Nao cria arquivo .mea.bak antes de gravar")
    p_fix.add_argument("--no-pytest", action="store_true", help="Pula checagem local com pytest")
    p_fix.add_argument("--api-url", default=None)
    p_fix.add_argument("--api-key", default=None)

    p_tri = sub.add_parser("trial", help="Ativa 3 creditos gratuitos de boas-vindas")
    p_tri.add_argument("--api-url", default=None)

    p_top = sub.add_parser("topup", help="Compra pacote de creditos via Pix ou Solana USDC")
    p_top.add_argument("--pack", choices=["starter", "pro", "team"], default=None)
    p_top.add_argument("--pay", choices=["pix", "solana"], default=None)
    p_top.add_argument("--api-url", default=None)
    p_top.add_argument("--api-key", default=None)

    p_bal = sub.add_parser("balance", help="Consulta saldo atual da sua MEA_API_KEY")
    p_bal.add_argument("--api-url", default=None)
    p_bal.add_argument("--api-key", default=None)

    p_log = sub.add_parser("login", help="Salva uma MEA_API_KEY localmente em ~/.mea/config.json")
    p_log.add_argument("api_key")
    p_log.add_argument("--api-url", default=None)

    p_cfg = sub.add_parser("config", help="Configura URL padrao da API MEA")
    p_cfg.add_argument("--api-url", required=True)

    args = parser.parse_args()
    api_url = _resolve_api_url(getattr(args, "api_url", None))
    api_key = _resolve_api_key(getattr(args, "api_key", None))

    if args.subcmd == "fix":
        modo_fix(
            api_url=api_url,
            target_file=args.target_file,
            test_file=args.test_file,
            pay_mode=args.pay,
            yes=args.yes,
            backup=not args.no_backup,
            run_pytest=not args.no_pytest,
            api_key=api_key,
        )
    elif args.subcmd == "trial":
        _fluxo_trial(api_url)
    elif args.subcmd == "topup":
        _fluxo_topup(api_url, pack_id=args.pack, pay_method=args.pay, api_key=api_key)
    elif args.subcmd == "balance":
        modo_balance(api_url, api_key)
    elif args.subcmd == "login":
        cfg = _load_config()
        cfg["api_key"] = args.api_key.strip()
        if args.api_url:
            cfg["api_url"] = args.api_url.rstrip("/")
        _save_config(cfg)
        print(f"[+] API Key salva em `{CONFIG_PATH}`")
    elif args.subcmd == "config":
        cfg = _load_config()
        cfg["api_url"] = args.api_url.rstrip("/")
        _save_config(cfg)
        print(f"[+] API URL salva em `{CONFIG_PATH}`: {cfg['api_url']}")


if __name__ == "__main__":
    main()