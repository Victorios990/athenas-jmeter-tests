#!/usr/bin/env python3
"""
Executa um Thread Group específico do JMX desabilitando todos os outros.
Uso: python3 run_tg.py <número-do-TG>   ex: python3 run_tg.py 2
"""
import sys, os, subprocess, shutil, xml.etree.ElementTree as ET

BASE   = os.path.dirname(os.path.abspath(__file__))
JMX    = os.path.join(BASE, "Athenas_Suite_Performance.jmx")
JMETER = "/usr/local/bin/jmeter"
JAVA   = "/usr/local/opt/openjdk@21"

def run(tg_num: int):
    tree = ET.parse(JMX)
    root = tree.getroot()

    tgs = root.findall(".//ThreadGroup")
    if tg_num < 1 or tg_num > len(tgs):
        print(f"TG inválido. Existem {len(tgs)} thread groups (1–{len(tgs)}).")
        sys.exit(1)

    for i, tg in enumerate(tgs, start=1):
        tg.set("enabled", "true" if i == tg_num else "false")
        print(f"  TG-0{i} '{tg.get('testname')}' → {'ON' if i == tg_num else 'off'}")

    tmp_jmx = os.path.join(BASE, f"_tmp_tg{tg_num}.jmx")
    ET.register_namespace("", "")
    tree.write(tmp_jmx, encoding="UTF-8", xml_declaration=True)

    results_dir = os.path.join(BASE, "results")
    os.makedirs(results_dir, exist_ok=True)
    jtl  = os.path.join(results_dir, f"tg{tg_num}_report.jtl")
    html = os.path.join(results_dir, f"tg{tg_num}_html")

    if os.path.exists(html):
        shutil.rmtree(html)

    env = os.environ.copy()
    env["JAVA_HOME"] = JAVA

    cmd = [JMETER, "-n", "-t", tmp_jmx, "-l", jtl, "-e", "-o", html]
    print(f"\nExecutando: {' '.join(cmd)}\n")
    result = subprocess.run(cmd, env=env)

    os.remove(tmp_jmx)

    if result.returncode == 0:
        print(f"\n✅  TG-0{tg_num} concluído. Relatório HTML em: {html}/index.html")
    else:
        print(f"\n❌  TG-0{tg_num} falhou (exit code {result.returncode})")

    return result.returncode

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 run_tg.py <1|2|3|4|5>")
        sys.exit(1)
    sys.exit(run(int(sys.argv[1])))
