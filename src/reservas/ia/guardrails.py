import unicodedata


def _normalizar_ascii(texto: str) -> str:
    nfd = unicodedata.normalize("NFD", texto.strip().lower())
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn")


class EspecialidadDelCatalogo:
    CATALOGO_OFICIAL = {
        "Medicina General",
        "Pediatría",
        "Cardiología",
        "Dermatología",
        "Ginecología",
    }

    def validar(self, especialidad: str) -> bool:
        normalizadas = {_normalizar_ascii(item) for item in self.CATALOGO_OFICIAL}
        return _normalizar_ascii(especialidad) in normalizadas
