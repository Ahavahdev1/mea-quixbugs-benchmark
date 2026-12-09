import argparse
import collections
import faulthandler
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CORE_DIR = BASE_DIR / "server" / "core"
QUIX_DIR = BASE_DIR / "quixbugs_repo"

if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

try:
    from mea_repair_engine import EpisodicQRAG, _executar_pipeline_reparo
    print("[+] Núcleo do MEA importado com sucesso!", flush=True)
except ImportError as e:
    print(f"[-] Erro crítico ao importar do core do MEA: {e}")
    sys.exit(1)


_SANDBOX_WORKER = r"""
import contextlib, io, json, os, sys, time, types

sys.dont_write_bytecode = True
cwd = os.getcwd()
for p in (cwd, os.path.join(cwd, "python_programs"), os.path.join(cwd, "python_testcases")):
    if p not in sys.path:
        sys.path.insert(0, p)

import pytest
pytest.use_correct = False
import python_programs

class SBPRTimeout(Exception):
    pass

def _exec_budget(fn_or_code, call_args=None, ns=None, budget_s: float = 0.5, max_ticks: int = 150_000):
    deadline = time.perf_counter() + budget_s
    ticks = 0
    def tracer(frame, event, arg):
        nonlocal ticks
        if event in ("line", "call"):
            ticks += 1
            if ticks > max_ticks or (ticks & 1023 == 0 and time.perf_counter() > deadline):
                raise SBPRTimeout()
        return tracer
    buf = io.StringIO()
    try:
        sys.settrace(tracer)
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            if call_args is None:
                exec(compile(fn_or_code, "<quix_eval>", "exec"), ns)
            else:
                fn_or_code(*call_args)
        return True, ""
    except SBPRTimeout:
        return False, "SBPRTimeout"
    except KeyboardInterrupt:
        raise
    except BaseException as e:
        tb = e.__traceback__
        while tb and tb.tb_next:
            tb = tb.tb_next
        ln_txt = f"Line {tb.tb_lineno}: " if tb is not None else ""
        return False, f"{ln_txt}{type(e).__name__}: {e}"
    finally:
        sys.settrace(None)

def _avaliar(algo: str, cand_code: str, test_src: str):
    mod_name = f"python_programs.{algo}"
    mod = types.ModuleType(mod_name)
    mod.__package__ = "python_programs"
    sys.modules[mod_name] = mod
    setattr(python_programs, algo, mod)

    ok_c, err_c = _exec_budget(cand_code, ns=mod.__dict__, budget_s=0.5, max_ticks=150_000)
    if not ok_c:
        return False, 0, 1, err_c

    test_ns = {"__name__": f"test_{algo}"}
    ok_t, err_t = _exec_budget(test_src, ns=test_ns, budget_s=0.5, max_ticks=150_000)
    if not ok_t:
        return False, 0, 1, err_t

    test_fns = [
        v for k, v in test_ns.items()
        if k.startswith("test") and callable(v)
    ]
    if not test_fns:
        return False, 0, 1, "No test functions found"

    ok_cnt = 0
    tot_cnt = 0
    err0 = ""

    for fn in test_fns:
        marks = getattr(fn, "pytestmark", []) or []
        param_mark = next((m for m in marks if getattr(m, "name", "") == "parametrize"), None)
        if param_mark is not None and len(param_mark.args) >= 2:
            argnames, argvalues = param_mark.args[0], list(param_mark.args[1])
            n_args = len([a for a in argnames.split(",") if a.strip()]) if isinstance(argnames, str) else len(argnames)
            for row in argvalues:
                tot_cnt += 1
                c_args = tuple(row) if (n_args > 1 and isinstance(row, (list, tuple))) else (row,)
                ok_i, err_i = _exec_budget(fn, call_args=c_args, budget_s=0.4, max_ticks=150_000)
                if ok_i:
                    ok_cnt += 1
                elif not err0:
                    err0 = err_i
        else:
            tot_cnt += 1
            ok_i, err_i = _exec_budget(fn, call_args=(), budget_s=0.4, max_ticks=150_000)
            if ok_i:
                ok_cnt += 1
            elif not err0:
                err0 = err_i

    return (tot_cnt > 0 and ok_cnt == tot_cnt), ok_cnt, max(1, tot_cnt), err0

_in = sys.stdin
_out = sys.stdout
while True:
    line = _in.readline()
    if not line:
        break
    req = json.loads(line)
    res = _avaliar(req["algo"], req["cand_code"], req["test_src"])
    _out.write(json.dumps(list(res)) + "\n")
    _out.flush()
"""


class QuixSandbox:
    def __init__(self, cwd: Path, timeout_s: float = 1.5):
        self.cwd = str(cwd)
        self.timeout_s = timeout_s
        self.proc = self._spawn()

    def _spawn(self) -> subprocess.Popen:
        return subprocess.Popen(
            [sys.executable, "-u", "-c", _SANDBOX_WORKER],
            cwd=self.cwd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )

    def eval(self, algo: str, cand_code: str, test_src: str) -> tuple[bool, int, int, str]:
        if self.proc.poll() is not None:
            self.proc = self._spawn()
        payload = json.dumps({"algo": algo, "cand_code": cand_code, "test_src": test_src}) + "\n"
        killed = {"flag": False}

        def _on_timeout():
            killed["flag"] = True
            try:
                self.proc.kill()
            except Exception:
                pass

        timer = threading.Timer(self.timeout_s, _on_timeout)
        timer.start()
        try:
            self.proc.stdin.write(payload)
            self.proc.stdin.flush()
            resp = self.proc.stdout.readline()
        except Exception as e:
            self.close()
            self.proc = self._spawn()
            return False, 0, 1, f"SandboxIPCError: {e}"
        finally:
            timer.cancel()

        if killed["flag"] or not resp:
            self.close()
            self.proc = self._spawn()
            return False, 0, 1, "SBPRTimeout (HardKill)"

        ok, passed, tot, err = json.loads(resp)
        return bool(ok), int(passed), int(tot), str(err)

    def close(self):
        try:
            if self.proc.stdin:
                self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=0.3)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


def rodar_quixbugs_40(use_distilled: bool = False):
    if not QUIX_DIR.exists():
        print("[*] Clonando jkoppel/QuixBugs...")
        res = subprocess.run(
            ["git", "clone", "--depth", "1", "https://github.com/jkoppel/QuixBugs.git", str(QUIX_DIR)],
            capture_output=True, text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Erro no git clone: {res.stderr}")

    progs_dir = QUIX_DIR / "python_programs"
    tests_dir = QUIX_DIR / "python_testcases"
    test_files = sorted(tests_dir.glob("test_*.py"))

    ep_db = Path(tempfile.gettempdir()) / "mea_quix40_ep.json"
    dist_db = Path(tempfile.gettempdir()) / "mea_quix40_dist.json"
    for fp in (ep_db, dist_db):
        if fp.exists():
            os.remove(fp)

    eqrag = EpisodicQRAG(base_qrag=None, db_path=ep_db)
    sandbox = QuixSandbox(QUIX_DIR, timeout_s=1.5)

    total = len(test_files)
    sucessos = 0
    falhas = 0
    tempos_ms = []
    por_tier = collections.Counter()

    modo_lbl = "Cold-Start Puro (Sem Cache Distilled)" if not use_distilled else "Distilled Isolado"
    print(f"[*] MIT QuixBugs ({total} algoritmos) | {modo_lbl} | 100% Zero-LLM\n", flush=True)

    try:
        for idx, t_path in enumerate(test_files, 1):
            algo = t_path.stem[len("test_"):]
            p_path = progs_dir / f"{algo}.py"
            if not p_path.exists():
                print(f"[{idx:02d}/{total}] {algo:<26} -> PULADO (arquivo ausente)", flush=True)
                continue

            orig_code = p_path.read_text(encoding="utf-8")
            test_src = t_path.read_text(encoding="utf-8")

            print(f"[{idx:02d}/{total}] {algo:<26} ", end="", flush=True)

            eval_counter = {"n": 0}

            def avaliar_fn(cand):
                eval_counter["n"] += 1
                return sandbox.eval(algo, cand, test_src)

            t0 = time.perf_counter()
            faulthandler.dump_traceback_later(15.0)
            try:
                res, _ = _executar_pipeline_reparo(
                    eqrag,
                    orig_code,
                    avaliar_fn=avaliar_fn,
                    allow_ollama=False,
                    force_no_llm=True,
                    test_code=test_src,
                    destilador_db_path=str(dist_db),
                    use_distilled=use_distilled,
                )
                dt_ms = (time.perf_counter() - t0) * 1000
                tempos_ms.append(dt_ms)

                fixed_code = res.get("fixed_code", "")
                passou_real = bool(res.get("ok")) and sandbox.eval(algo, fixed_code, test_src)[0]

                if passou_real:
                    sucessos += 1
                    tipo = res.get("tipo", "ZERO_LLM")
                    por_tier[tipo] += 1
                    print(f"-> OK    em {dt_ms:6.2f}ms (evals={eval_counter['n']:<3}) | {tipo:<10} | {res.get('desc', '')[:42]}", flush=True)
                else:
                    falhas += 1
                    print(f"-> FALHA em {dt_ms:6.2f}ms (evals={eval_counter['n']:<3}) | fit={res.get('fit')} | {res.get('sintoma', '')[:42]}", flush=True)
            except Exception as ex:
                falhas += 1
                print(f"-> EXCEÇÃO: {ex}", flush=True)
            finally:
                faulthandler.cancel_dump_traceback_later()
    finally:
        sandbox.close()

    media_ms = (sum(tempos_ms) / len(tempos_ms)) if tempos_ms else 0.0
    taxa = (sucessos / total * 100) if total else 0.0

    print("\n" + "=" * 68)
    print(f"       RELATÓRIO MIT QUIXBUGS ({total} ALGORITMOS) — ZERO-LLM       ")
    print("=" * 68)
    print(f" Algoritmos avaliados: {total}")
    print(f" Corrigidos (Pass@1):  {sucessos} ({taxa:.1f}%)")
    print(f" Falhas / Exceções:    {falhas}")
    print(f" Latência média (CPU): {media_ms:.2f} ms")
    if por_tier:
        print("-" * 68)
        print(" Motores / Tiers Acionados:")
        for tier, qtd in por_tier.most_common():
            print(f"   - {tier:<22}: {qtd}")
    print("=" * 68)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--use-distilled", action="store_true")
    args = parser.parse_args()
    rodar_quixbugs_40(use_distilled=args.use_distilled)
