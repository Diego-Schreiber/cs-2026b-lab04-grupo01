"""Genera los diagramas .dot (Graphviz) y el gráfico matplotlib (E6) leyendo las métricas reales."""
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
TRAZA = RAIZ / "trazas" / "mcp_trafico.jsonl"
MET_ANTES = RAIZ / "trazas" / "metricas_e6_antes.json"
MET_DESPUES = RAIZ / "trazas" / "metricas_e6_despues.json"
OUT_DIR = RAIZ / "diagramas" / "img_mcp"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def verificar_archivos() -> None:
    faltantes = [str(p.relative_to(RAIZ)) for p in (TRAZA, MET_ANTES, MET_DESPUES) if not p.exists()]
    if faltantes:
        sys.exit(
            "ERROR: Faltan archivos de trazas reales para generar las figuras:\n  - "
            + "\n  - ".join(faltantes)
            + "\nEjecute primero E4 (agente.ejecutar_e4_mcp) y E6 (cliente/traza_mcp.py antes y después de optimizar)."
        )


def escribir_dots() -> None:
    # (a) N x M frente a N + M con fuentes reales de CitaSalud
    (OUT_DIR / "nxm_citasalud.dot").write_text("""digraph NxM_vs_NplusM {
    rankdir=LR;
    node [shape=box, style="rounded,filled", fillcolor="#EEF4FA", fontname="Arial"];
    subgraph cluster_sin {
        label="Sin MCP: N x M (3 x 3 = 9 adaptadores a medida)";
        style=rounded; color="#B85C5C";
        H1 [label="VS Code / Copilot"];
        H2 [label="Agente Lab 10"];
        H3 [label="Claude Code / Gemini"];
        F1 [label="Agenda y Cupos", fillcolor="#EAF6EE"];
        F2 [label="Drivers y ADRs", fillcolor="#EAF6EE"];
        F3 [label="Borradores de Cita", fillcolor="#EAF6EE"];
        H1 -> F1; H1 -> F2; H1 -> F3;
        H2 -> F1; H2 -> F2; H2 -> F3;
        H3 -> F1; H3 -> F2; H3 -> F3;
    }
    subgraph cluster_con {
        label="Con MCP: N + M (3 + 3 = 6 piezas estándar)";
        style=rounded; color="#3B7A57";
        C1 [label="VS Code / Copilot"];
        C2 [label="Agente Lab 10"];
        C3 [label="Claude Code / Gemini"];
        BUS [label="Servidor MCP citasalud\\n(JSON-RPC 2.0 / stdio)", shape=ellipse, fillcolor="#C0392B", fontcolor="white"];
        S1 [label="src/reservas (Cupos/Citas)", fillcolor="#EAF6EE"];
        S2 [label="docs/architecture (ADR/Drivers)", fillcolor="#EAF6EE"];
        S3 [label="borradores_citas/", fillcolor="#EAF6EE"];
        C1 -> BUS; C2 -> BUS; C3 -> BUS;
        BUS -> S1; BUS -> S2; BUS -> S3;
    }
}
""", encoding="utf-8")

    # (b) Arquitectura Host - Cliente - Servidor
    (OUT_DIR / "arquitectura_citasalud.dot").write_text("""digraph ArquitecturaMCP {
    rankdir=LR;
    node [shape=box, style="rounded,filled", fontname="Arial"];
    subgraph cluster_host {
        label="Host MCP (VS Code Copilot / Agente Lab 10)";
        style=rounded; color="#2C3E50";
        LLM [label="LLM / ModeloInteractivo\\n(elige herramientas)", shape=ellipse, fillcolor="#C0392B", fontcolor="white"];
        CLI1 [label="Cliente MCP 1 (1:1)", fillcolor="#EEF4FA"];
        LLM -> CLI1 [style=dashed];
    }
    SRV [label="Servidor Local citasalud_mcp.py\\n(transporte stdio, spec 2026-07-28)", fillcolor="#EAF6EE", color="#3B7A57"];
    DOM [label="Dominio CitaSalud\\nServicioReservas + ADRs + Borradores", shape=cylinder, fillcolor="#F9F9F9"];
    CLI1 -> SRV [label="JSON-RPC 2.0"];
    SRV -> DOM;
}
""", encoding="utf-8")

    # (c) Las tres primitivas MCP de CitaSalud
    (OUT_DIR / "primitivas_citasalud.dot").write_text("""digraph PrimitivasMCP {
    rankdir=TB;
    node [shape=box, style="rounded,filled", fontname="Arial"];
    T [label="HERRAMIENTAS (las elige el MODELO)\\ncupos_disponibles | citas_del_dia | ★ reservar_cita_borrador", fillcolor="#FDEBD0"];
    R [label="RECURSOS (los elige la APLICACIÓN / HOST)\\ncitasalud://reglas-reserva | citasalud://adr/{numero}", fillcolor="#D6EAF8"];
    P [label="PROMPTS (los elige el USUARIO)\\nresumen_del_dia(fecha)", fillcolor="#D5F5E3"];
}
""", encoding="utf-8")


def graficar_matplotlib() -> None:
    import matplotlib.pyplot as plt

    antes = json.loads(MET_ANTES.read_text(encoding="utf-8"))
    despues = json.loads(MET_DESPUES.read_text(encoding="utf-8"))

    lat = despues["trafico"]["latencia_media_ms"]
    metodos = list(lat.keys())
    valores_lat = [lat[m] for m in metodos]

    herrs = list(antes["catalogo_tokens"]["por_herramienta"].keys())
    tok_antes = [antes["catalogo_tokens"]["por_herramienta"][h]["tokens_aprox"] for h in herrs]
    tok_despues = [despues["catalogo_tokens"]["por_herramienta"][h]["tokens_aprox"] for h in herrs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))

    # Subgráfico 1: Latencia media por método JSON-RPC (escala logarítmica)
    colores = ["#7F8C8D" if "discover" in m else "#2980B9" for m in metodos]
    bars1 = ax1.bar(metodos, valores_lat, color=colores)
    ax1.set_yscale("log")
    ax1.set_ylabel("Latencia media (ms, escala log)")
    ax1.set_title("Latencia por método JSON-RPC (stdio)")
    ax1.tick_params(axis="x", rotation=20)
    for b, val in zip(bars1, valores_lat):
        ax1.text(b.get_x() + b.get_width() / 2, val * 1.15, f"{val} ms", ha="center", va="bottom", fontsize=9)

    # Subgráfico 2: Tokens del catálogo por herramienta (Antes vs Después)
    x = range(len(herrs))
    w = 0.35
    b_a = ax2.bar([i - w / 2 for i in x], tok_antes, width=w, label=f"Antes ({antes['catalogo_tokens']['total_tokens_aprox']} tok)", color="#C0392B")
    b_d = ax2.bar([i + w / 2 for i in x], tok_despues, width=w, label=f"Después ({despues['catalogo_tokens']['total_tokens_aprox']} tok)", color="#27AE60")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(herrs, rotation=15)
    ax2.set_ylabel("Tokens aprox. (caracteres / 4)")
    ax2.set_title("Costo de contexto del catálogo (Antes vs Después)")
    ax2.legend()
    for b in list(b_a) + list(b_d):
        h_val = b.get_height()
        ax2.text(b.get_x() + b.get_width() / 2, h_val + 2, str(h_val), ha="center", va="bottom", fontsize=8)

    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_e6_metricas.png", dpi=180)
    print(f"Figuras generadas correctamente en {OUT_DIR.relative_to(RAIZ)}/")


if __name__ == "__main__":
    verificar_archivos()
    escribir_dots()
    graficar_matplotlib()
