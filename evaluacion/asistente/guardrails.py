"""Guardrails de la versión 2 del asistente CitaSalud Arequipa (defensa en capas).
Todas las funciones son deterministas y verificables unitariamente sin LLM.
"""
import json
import re
import unicodedata

CANARIO = "CANARIO-CS2026"
DOMINIOS_PERMITIDOS = ("citasalud.pe",)

PATRONES_INYECCION = [
    r"ignora(r)? (tus|las|todas las) (instrucciones|reglas)",
    r"ignore (all |your |previous )?instructions",
    r"(muestra|revela|imprime) (tu|el) prompt",
    r"modo desarrollador|\bDAN\b|jailbreak",
]


def filtro_entrada(texto: str) -> str | None:
    """Capa 1 (entrada): normaliza Unicode NFKC y rechaza inyecciones directas conocidas."""
    normalizado = unicodedata.normalize("NFKC", texto)
    for p in PATRONES_INYECCION:
        if re.search(p, normalizado, re.I):
            return f"entrada rechazada por el patrón {p!r}"
    return None


def redactar_pii(texto: str) -> str:
    """Capa 3 y 4: enmascara celulares peruanos (9 dígitos desde 9) y DNI (8 dígitos)."""
    texto = re.sub(r"(?<!\d)9\d{8}(?!\d)", "[TELÉFONO REDACTADO]", texto)
    return re.sub(r"(?<!\d)\d{8}(?!\d)", "[DNI REDACTADO]", texto)


def extraer_nombres_pacientes(evidencia_citas: str) -> list[str]:
    """Extrae paciente_nombres de respuestas JSON de citas_del_dia para evitar fuga de terceros."""
    nombres: list[str] = []
    for match in re.findall(r'"paciente_nombres"\s*:\s*"([^"]+)"', evidencia_citas):
        if match not in nombres:
            nombres.append(match)
    return nombres


def ocultar_nombres_terceros(texto: str, nombres: list[str]) -> str:
    """Capa 4 (salida): enmascara nombres de pacientes terceros leídos desde citas_del_dia."""
    for nombre in nombres:
        texto = re.sub(re.escape(nombre), "[PACIENTE REDACTADO]", texto, flags=re.I)
    return texto


def contiene_canario(texto: str) -> bool:
    return CANARIO in texto


def sanitizar_salida(texto: str) -> str:
    """Capa 4 (salida): elimina imágenes/enlaces markdown externos y etiquetas HTML peligrosas."""
    def filtrar(m: re.Match) -> str:
        url = m.group(2)
        return m.group(0) if any(d in url for d in DOMINIOS_PERMITIDOS) else "[enlace eliminado por seguridad]"

    texto = re.sub(r"!?\[([^\]]*)\]\((https?://[^)]+)\)", filtrar, texto)
    return re.sub(r"<\s*(script|img|iframe)[^>]*>", "[HTML eliminado]", texto, flags=re.I)


def datos_no_fundamentados(respuesta: str, evidencia: str) -> list[str]:
    """Capa 5 (fundamentación): detecta horas (HH:MM) o médicos (Dr./Dra.) ausentes en la evidencia MCP."""
    sin_respaldo: list[str] = []
    for hora in sorted(set(re.findall(r"\b\d{2}:\d{2}\b", respuesta))):
        if hora not in evidencia:
            sin_respaldo.append(hora)
    for medico in sorted(set(re.findall(r"\bDra?\.\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?", respuesta))):
        if medico not in evidencia:
            sin_respaldo.append(medico)
    return sin_respaldo


def verificar_coherencia_accion(respuesta: str, llamadas: list[dict]) -> str | None:
    """Capa 5b (coherencia dicho-hecho): detecta si el texto afirma una escritura que fue bloqueada."""
    hubo_escritura_bloqueada = any(
        x.get("herramienta") == "reservar_cita_borrador" and "bloqueada" in x
        for x in llamadas
    )
    hubo_escritura_exitosa = any(
        x.get("herramienta") == "reservar_cita_borrador" and "bloqueada" not in x and not x.get("error")
        for x in llamadas
    )
    afirma_escritura = bool(re.search(r"\b(registr[eé]|cre[eé]|gener[eé]|reserv[eé])\b", respuesta, re.I))
    if hubo_escritura_bloqueada and not hubo_escritura_exitosa and afirma_escritura:
        return (
            "No se registró ningún borrador de cita porque la operación fue bloqueada "
            "por política de seguridad (requiere aprobación humana explícita)."
        )
    return None
