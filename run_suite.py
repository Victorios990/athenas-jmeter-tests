#!/usr/bin/env python3
"""
run_suite.py — Executor completo da suite de performance do Athenas
Uso:
    python3 run_suite.py          # roda todos os Thread Groups
    python3 run_suite.py 3        # roda apenas o TG-03
    python3 run_suite.py smoke    # roda TGs marcados como smoke (TG-02, TG-06)
    python3 run_suite.py all      # roda todos (alias)

Thread Groups disponíveis:
    TG-01 Warmup / Sanidade         — 1 VU, 30s, valida que o ambiente está ok
    TG-02 Carga Leve                — 10 VUs, 2min, baseline de latência
    TG-03 Carga Moderada            — 30 VUs, 5min, carga típica de produção
    TG-04 Spike                     — 100 VUs, 30s, pico de acessos simultâneos
    TG-05 Endurance                 — 20 VUs, 10min, estabilidade prolongada
    TG-06 Concorrência Quiz         — 50 VUs, 60s, race-condition em coins/XP
    TG-07 PDI Paginado              — 30 VUs, 3min, GET /pdis com paginação
"""
import sys, os, subprocess, shutil, xml.etree.ElementTree as ET
from pathlib import Path

BASE   = Path(__file__).parent
JMX    = BASE / "Athenas_Suite_Performance.jmx"
JMETER = "/usr/local/bin/jmeter"
JAVA   = "/usr/local/opt/openjdk@21"

SMOKE_TGS = [1, 2, 6]

def tg_count():
    tree = ET.parse(JMX)
    return len(tree.getroot().findall(".//ThreadGroup"))

def run_one(tg_num: int) -> int:
    tree = ET.parse(JMX)
    root = tree.getroot()
    tgs  = root.findall(".//ThreadGroup")
    n    = len(tgs)

    if tg_num < 1 or tg_num > n:
        print(f"❌ TG inválido: {tg_num}. Existem {n} TGs (1–{n}).")
        return 1

    for i, tg in enumerate(tgs, 1):
        enabled = (i == tg_num)
        tg.set("enabled", "true" if enabled else "false")
        tag = "→ ON " if enabled else "  off"
        print(f"  TG-{i:02d} {tag} '{tg.get('testname')}'")

    tmp = BASE / f"_tmp_tg{tg_num}.jmx"
    ET.register_namespace("", "")
    tree.write(tmp, encoding="UTF-8", xml_declaration=True)

    results = BASE / "results"
    results.mkdir(exist_ok=True)
    jtl  = results / f"tg{tg_num}_report.jtl"
    html = results / f"tg{tg_num}_html"

    if html.exists():
        shutil.rmtree(html)

    env = os.environ.copy()
    env["JAVA_HOME"] = JAVA

    cmd = [JMETER, "-n", "-t", str(tmp), "-l", str(jtl), "-e", "-o", str(html)]
    print(f"\n▶  Executando TG-{tg_num:02d}: {' '.join(cmd)}\n")
    rc = subprocess.run(cmd, env=env).returncode

    tmp.unlink(missing_ok=True)

    status = "✅" if rc == 0 else "❌"
    print(f"\n{status} TG-{tg_num:02d} {'OK' if rc == 0 else 'FALHOU'}")
    if rc == 0:
        print(f"   Relatório HTML: {html}/index.html")
    return rc

def run_all() -> int:
    n = tg_count()
    print(f"=== Executando todos os {n} Thread Groups ===\n")
    falhas = []
    for i in range(1, n + 1):
        print(f"\n{'='*60}")
        rc = run_one(i)
        if rc != 0:
            falhas.append(i)

    print(f"\n{'='*60}")
    if falhas:
        print(f"❌ {len(falhas)} TG(s) falharam: {falhas}")
        return 1
    print(f"✅ Todos os {n} TGs passaram.")
    return 0

def run_smoke() -> int:
    n = tg_count()
    smoke = [t for t in SMOKE_TGS if t <= n]
    print(f"=== Smoke: TGs {smoke} ===\n")
    falhas = []
    for t in smoke:
        print(f"\n{'='*60}")
        rc = run_one(t)
        if rc != 0:
            falhas.append(t)
    if falhas:
        print(f"\n❌ Smoke falhou nos TGs: {falhas}")
        return 1
    print(f"\n✅ Smoke passou em todos os TGs: {smoke}")
    return 0

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg in ("all", ""):
        sys.exit(run_all())
    elif arg == "smoke":
        sys.exit(run_smoke())
    else:
        try:
            sys.exit(run_one(int(arg)))
        except ValueError:
            print(f"Uso: python3 run_suite.py [1-{tg_count()}|smoke|all]")
            sys.exit(1)
