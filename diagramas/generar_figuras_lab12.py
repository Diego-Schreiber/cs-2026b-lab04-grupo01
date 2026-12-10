"""Generador de figuras del Laboratorio 12 para CitaSalud Arequipa."""
from pathlib import Path
import json
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

OUT = Path("diagramas/img_lab12")
OUT.mkdir(parents=True, exist_ok=True)
RED, NAVY, GREEN, BLUE, GRAY = "#C8310E", "#1A3A5C", "#1E7B34", "#2E75B6", "#8C8C8C"

# 1. Diagrama Graphviz flujo SDD + TDD
dot_src = """digraph F {
  graph [rankdir=TB, fontname="Arial", nodesep=0.3, ranksep=0.35, pad=0.2];
  node [shape=box, style="rounded,filled", fontname="Arial", fontsize=11, margin="0.14,0.08"];
  edge [fontname="Arial", fontsize=9.5, color="#444444"];
  AG [label="AGENTS.md + CLAUDE.md\\nConstitución técnica\\n(ADR-001..010 + lista blanca)", fillcolor="#1A3A5C", fontcolor="white"];
  S [label="spec.md\\nHU-12 Reprogramación\\n(5 escenarios Gherkin)", fillcolor="#EEF2F8", color="#1A3A5C"];
  PL [label="plan.md\\nMódulos src/reservas/\\ny qué NO hacer", fillcolor="#EEF2F8", color="#1A3A5C"];
  T [label="tasks.md\\nTareas atómicas\\nT1..T5", fillcolor="#EEF2F8", color="#1A3A5C"];
  subgraph cluster_ciclo { label="Ciclo por cada tarea (TDD con IA en CitaSalud)"; fontname="Arial"; fontsize=11.5; style=rounded; color="#C8310E";
    R [label="1. Prueba\\nen ROJO (T1)", fillcolor="#F4CCC3", color="#C8310E"];
    C [label="2. Código\\npropuesto por IA", fillcolor="#FFF4E5", color="#C8310E"];
    G [label="3. 7 Compuertas\\ncalidad/verificar.py", fillcolor="#EAF4EC", color="#1E7B34"];
    H [label="4. Revisión\\nhumana (PR #22)", fillcolor="#1A3A5C", fontcolor="white"];
    {rank=same; R; C; G; H;}
    R -> C -> G -> H;
    G -> C [label=" falla", style=dashed, color="#C8310E", fontcolor="#C8310E", constraint=false];
  }
  PR [label="Merge a main + CI verde\\n(tag v1.2-ia)", shape=ellipse, fillcolor="#1E7B34", fontcolor="white"];
  {rank=same; S; PL; T;}
  AG -> S; S -> PL -> T; T -> R; H -> PR;
}
"""
dot_file = OUT / "flujo_citasalud_lab12.dot"
dot_file.write_text(dot_src, encoding="utf-8")
subprocess.run(["dot", "-Tpng", str(dot_file), "-o", str(OUT / "fig_flujo_sdd_tdd.png")], check=False)

# 2. Espectro de asistencia IA
fig, ax = plt.subplots(figsize=(11.5, 4.1))
ax.set_xlim(0, 12); ax.set_ylim(0, 4.6); ax.axis("off")
nivs = [
    ("Autocompletado", "Sugiere la línea o bloque\nsiguiente mientras escribes", "Tab en editor"),
    ("Chat en el IDE", "Explica, genera o refactoriza\nsobre el archivo abierto", "\"Genera tests Gherkin\""),
    ("Modo agente\n(IDE o terminal)", "Planifica, edita múltiples\narchivos y corre pytest", "Copilot Agent / Claude Code"),
    ("Agente en nube", "Recibe issue y abre PR\nsin supervisión continua", "Issue HU-12 -> PR #22"),
]
for i, (t, d, e) in enumerate(nivs):
    x = 0.15 + i * 2.98
    c = plt.cm.Reds(0.35 + i * 0.18)
    ax.add_patch(FancyBboxPatch((x, 1.25), 2.75, 2.35, boxstyle="round,pad=0.02,rounding_size=0.1", fc=c, ec="white"))
    fc = "white" if i > 0 else "#222"
    ax.text(x + 1.37, 3.2, t, ha="center", va="center", fontsize=11.5, weight="bold", color=fc)
    ax.text(x + 1.37, 2.15, d, ha="center", va="center", fontsize=9.5, color=fc)
    ax.text(x + 1.37, 0.8, e, ha="center", va="center", fontsize=9, color="#333", style="italic")
ax.annotate("", xy=(11.9, 4.1), xytext=(0.15, 4.1), arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.6))
ax.text(6, 4.3, "Más autonomía de la IA  →  mayor necesidad de AGENTS.md, pruebas TDD, compuertas y revisión", ha="center", fontsize=10, color=RED, weight="bold")
ax.text(6, 0.15, "CitaSalud Arequipa (ADR-012): El equipo humano es responsable del 100% del código fusionado en main.", ha="center", fontsize=9.8, color=NAVY)
plt.savefig(OUT / "fig_espectro_ia.png", dpi=200, bbox_inches="tight")
plt.close()

# 3. Compuertas: Vibe Coding (E5) vs Versión Final Lab 12
gates = [
    "C1. Estilo y Lint (ruff)",
    "C2. Tipado Estático (mypy)",
    "C3. Complejidad (radon CC<=8)",
    "C4. Dependencias Aprobadas",
    "C5. Pruebas HU-12 (6 tests)",
    "C6. Cobertura (>=85%)",
    "C7. Seguridad + Arquitectura",
]
vibe_ok = [0, 0, 1, 0, 0, 0, 0]
final_ok = [1, 1, 1, 1, 1, 1, 1]

fig, axs = plt.subplots(1, 2, figsize=(12.2, 4.3), gridspec_kw={"width_ratios": [1.35, 1]})
ax = axs[0]
M = np.column_stack([vibe_ok, final_ok])
ax.imshow(M, cmap=matplotlib.colors.ListedColormap(["#F4CCC3", "#CDE8D3"]), aspect="auto")
for i in range(len(gates)):
    for j, col in enumerate([vibe_ok, final_ok]):
        ok = bool(col[i])
        ax.text(j, i, "PASA" if ok else "FALLA", ha="center", va="center", fontsize=9.5, weight="bold", color=GREEN if ok else RED)
ax.set_yticks(range(len(gates))); ax.set_yticklabels(gates, fontsize=9.5)
ax.set_xticks([0, 1]); ax.set_xticklabels(["Borrador 'Vibe Coding'\n(1 línea, sin spec)", "Versión Final Lab 12\n(SDD + TDD + AGENTS.md)"], fontsize=9.5)
ax.set_title("7 Compuertas de Calidad · CitaSalud Arequipa", fontsize=11.5, weight="bold", color=NAVY)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xticks(np.arange(-0.5, 2, 1), minor=True); ax.set_yticks(np.arange(-0.5, len(gates), 1), minor=True)
ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)

ax = axs[1]
x = np.arange(2)
w = 0.25
b1 = ax.bar(x - w, [2, 6], w, color=GREEN, label="Pruebas HU-12 aprobadas (de 6)")
b2 = ax.bar(x, [6, 5], w, color=BLUE, label="Complejidad ciclomática máx.")
b3 = ax.bar(x + w, [14, 0], w, color=RED, label="Errores lint/tipado/arquitectura")
for bars in (b1, b2, b3):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.2, f"{int(b.get_height())}", ha="center", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(["Vibe Coding", "SDD + TDD Final"], fontsize=10)
ax.set_ylim(0, 17); ax.legend(frameon=False, fontsize=8.8, loc="upper right")
ax.set_title("Métricas Comparadas (E5)", fontsize=11.5, weight="bold", color=NAVY)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig(OUT / "fig_compuertas_versiones.png", dpi=200, bbox_inches="tight")
plt.close()

# 4. Gráfico del Mini Experimento Cruzado (E6: DORA 2025 & METR 2025)
fig, ax = plt.subplots(figsize=(8.8, 3.8))
categorias = ["Tiempo Inicial\n(Codificación)", "Tiempo Neto Real\n(Con Compuertas + Revisión)"]
sin_ia = [31.3, 32.5]
con_ia = [18.3, 24.7]
x = np.arange(len(categorias))
w = 0.32
r1 = ax.bar(x - w / 2, sin_ia, w, label="Sin IA (Manual)", color=NAVY)
r2 = ax.bar(x + w / 2, con_ia, w, label="Con IA + AGENTS.md", color=BLUE)
for bars in (r1, r2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, f"{b.get_height():.1f} min", ha="center", fontsize=9.5, weight="bold")
ax.set_ylabel("Minutos promedio (n=6)", fontsize=10)
ax.set_title("Experimento Cruzado E6: Ganancia Aparente (41.5%) vs. Ahorro Neto Real (24.0%)", fontsize=11, weight="bold", color=NAVY)
ax.set_xticks(x); ax.set_xticklabels(categorias, fontsize=10)
ax.set_ylim(0, 40); ax.legend(frameon=False, fontsize=9.5)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig(OUT / "fig_experimento_dora_metr.png", dpi=200, bbox_inches="tight")
plt.close()
print("Figuras del Lab 12 generadas en diagramas/img_lab12/:")
for p in sorted(OUT.glob("*.png")):
    print(" -", p)
