"""Compuertas de calidad para código asistido por IA (CitaSalud Arequipa - Lab 12).
Uso: python calidad/verificar.py src.reservas.servicios
"""
import ast, importlib.util, json, os, pathlib, re, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
APROBADAS = {l.strip() for l in open(RAIZ / "calidad/dependencias_aprobadas.txt", encoding="utf-8") if l.strip() and not l.startswith("#")}
UMBRAL_COBERTURA = 85
RANGOS = "ABCDEF"

def correr(cmd, **kw):
    return subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, **kw)

def g_dependencias(archivo: pathlib.Path):
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    usados = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            for a in n.names:
                usados.add(a.name.split(".")[0])
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            usados.add(n.module.split(".")[0])
    malos = sorted(u for u in usados if u not in APROBADAS and not u.startswith("reservas") and not u.startswith("src"))
    return not malos, f"no aprobadas: {', '.join(malos)}" if malos else f"{len(usados)} importaciones aprobadas"

def g_pruebas(modulo: str, archivo: pathlib.Path):
    rel = archivo.relative_to(RAIZ)
    test_target = "tests/test_reprogramacion.py" if (RAIZ / "tests/test_reprogramacion.py").exists() else "tests"
    r = correr([
        sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider",
        test_target, f"--cov={rel.parent.as_posix()}", "--cov-report=json:trazas/.cov_lab12.json"
    ], env={**os.environ, "MODULO": modulo})
    resumen = (r.stdout.strip().splitlines() or ["?"])[-1]
    pasadas = int(m.group(1)) if (m := re.search(r"(\d+) passed", resumen)) else 0
    fallidas = int(m.group(1)) if (m := re.search(r"(\d+) (failed|error)", resumen)) else 0
    cov = 0.0
    try:
        datos = json.load(open(RAIZ / "trazas/.cov_lab12.json", encoding="utf-8"))["files"]
        cov = next((v["summary"]["percent_covered"] for k, v in datos.items() if k.endswith(rel.name)), 0.0)
    except (OSError, KeyError, StopIteration):
        pass
    ok_p = fallidas == 0 and pasadas > 0
    return (ok_p, f"{pasadas} pasan, {fallidas} fallan", pasadas, fallidas), (cov >= UMBRAL_COBERTURA, f"{cov:.0f} % (mínimo {UMBRAL_COBERTURA} %)", cov)

def g_ruff(archivo: pathlib.Path):
    r = correr([sys.executable, "-m", "ruff", "check", "--output-format=json", str(archivo)])
    n = len(json.loads(r.stdout or "[]"))
    return n == 0, f"{n} hallazgo(s)", n

def g_mypy(archivo: pathlib.Path):
    r = correr([sys.executable, "-m", "mypy", "--ignore-missing-imports", str(archivo)])
    errores = [l for l in r.stdout.splitlines() if ": error:" in l]
    return len(errores) == 0, f"{len(errores)} error(es) de tipado", len(errores)

def g_radon(archivo: pathlib.Path):
    r = correr([sys.executable, "-m", "radon", "cc", "-j", str(archivo)])
    bloques = next(iter(json.loads(r.stdout or "{}").values()), [])
    peor = max((b["rank"] for b in bloques), default="A", key=RANGOS.index)
    cc = max((b["complexity"] for b in bloques), default=0)
    return cc <= 8, f"máximo {peor} (CC={cc})", cc

def g_bandit_y_secretos(archivo: pathlib.Path):
    r = correr([sys.executable, "-m", "bandit", "-q", "-f", "json", str(archivo)])
    res = json.loads(r.stdout or "{}").get("results", [])
    t = archivo.read_text(encoding="utf-8")
    hallados = re.findall(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|(?i:api[_-]?key|password)\s*=\s*[\x27\x22][^\x27\x22]+)", t)
    total = len(res) + len(hallados)
    return total == 0, f"{total} hallazgo(s) de seguridad/secretos", total

def g_arquitectura():
    r = correr([sys.executable, "-m", "importlinter.cli", "lint"])
    ok = r.returncode == 0
    return ok, "contratos arquitectónicos intactos" if ok else "violación de frontera de capas", 0 if ok else 1

def verificar(modulo: str) -> bool:
    spec = importlib.util.find_spec(modulo)
    archivo = pathlib.Path(spec.origin) if spec and spec.origin else None
    if archivo is None:
        sys.exit(f"No existe el módulo {modulo}")
    pruebas, cobertura = g_pruebas(modulo, archivo)
    compuertas = {
        "C1. Estilo y Lint (ruff)": g_ruff(archivo),
        "C2. Tipado Estático (mypy)": g_mypy(archivo),
        "C3. Complejidad (radon CC<=8)": g_radon(archivo),
        "C4. Dependencias Aprobadas": g_dependencias(archivo),
        "C5. Pruebas (HU-12)": pruebas,
        "C6. Cobertura (>=85%)": cobertura,
        "C7. Seguridad + Arquitectura": (
            g_bandit_y_secretos(archivo)[0] and g_arquitectura()[0],
            f"{g_bandit_y_secretos(archivo)[1]}; {g_arquitectura()[1]}",
            g_bandit_y_secretos(archivo)[2] + g_arquitectura()[2],
        ),
    }
    print(f"\nCompuertas de calidad · {modulo}")
    for nombre, (ok, detalle, *_) in compuertas.items():
        print(f"  [{'PASA' if ok else 'FALLA'}] {nombre:<30} {detalle}")
    aprobadas = sum(ok for ok, *_ in compuertas.values())
    print(f"  Resultado: {aprobadas}/{len(compuertas)} compuertas aprobadas")
    salida = RAIZ / "trazas" / f"calidad_{modulo.split('.')[-1]}.json"
    salida.write_text(json.dumps({
        k: {"ok": v[0], "detalle": v[1], "valor": v[2] if len(v) > 2 else None}
        for k, v in compuertas.items()
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return aprobadas == len(compuertas)

if __name__ == "__main__":
    sys.path.insert(0, str(RAIZ))
    sys.path.insert(0, str(RAIZ / "src"))
    sys.exit(0 if verificar(sys.argv[1] if len(sys.argv) > 1 else "src.reservas.servicios") else 1)
