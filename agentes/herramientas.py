import ast
import subprocess
from pathlib import Path


class ErrorPoliticaAgente(Exception):
    """Acción bloqueada por política de seguridad o rechazo humano."""


class Herramientas:
    def __init__(self, base_repo: str | Path = ".", aprobar_edicion: bool = True, rol: str = "ejecutor"):
        self.base_repo = Path(base_repo).resolve()
        self.aprobar_edicion = aprobar_edicion
        self.rol = rol

    def catalogo(self) -> list[str]:
        return [
            "leer_archivo(ruta)",
            "buscar_texto(patron, subdirectorio='src/reservas')",
            "mapa_repo(subdirectorio='src/reservas')",
            "ejecutar_pytest(ruta='tests/')",
            "anotar(texto)",
            "leer_notas()",
            "editar_archivo(ruta, buscar, reemplazar)",
            "finalizar(resumen)",
        ]

    def _resolver_ruta_segura(self, ruta_rel: str) -> Path:
        objetivo = (self.base_repo / ruta_rel).resolve()
        if not str(objetivo).startswith(str(self.base_repo)):
            raise ErrorPoliticaAgente(f"Ruta fuera de sandbox: {ruta_rel}")
        return objetivo

    def leer_archivo(self, ruta: str) -> str:
        objetivo = self._resolver_ruta_segura(ruta)
        contenido = objetivo.read_text(encoding="utf-8")
        return contenido[:2000]

    def buscar_texto(self, patron: str, subdirectorio: str = "src/reservas") -> str:
        raiz = self._resolver_ruta_segura(subdirectorio)
        hallazgos = []
        for archivo in sorted(raiz.rglob("*.py")):
            for idx, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1):
                if patron in linea:
                    hallazgos.append(f"{archivo.relative_to(self.base_repo)}:{idx}: {linea.strip()}")
        return "\n".join(hallazgos) if hallazgos else "Sin coincidencias."

    def mapa_repo(self, subdirectorio: str = "src/reservas") -> str:
        """Devuelve estructura de archivos .py, clases y firmas de métodos usando AST."""
        raiz = self._resolver_ruta_segura(subdirectorio)
        salida = []
        for archivo in sorted(raiz.rglob("*.py")):
            arbol = ast.parse(archivo.read_text(encoding="utf-8"))
            rel = archivo.relative_to(self.base_repo)
            lineas = [f"Archivo: {rel}"]
            for nodo in arbol.body:
                if isinstance(nodo, ast.ClassDef):
                    lineas.append(f"  class {nodo.name}:")
                    for item in nodo.body:
                        if isinstance(item, ast.FunctionDef):
                            args = ", ".join(a.arg for a in item.args.args)
                            lineas.append(f"    def {item.name}({args})")
            salida.append("\n".join(lineas))
        return "\n".join(salida)

    def anotar(self, texto: str) -> str:
        ruta_notas = self.base_repo / "notas.md"
        with ruta_notas.open("a", encoding="utf-8") as f:
            f.write(f"- {texto.strip()}\n")
        return "Nota registrada en notas.md."

    def leer_notas(self) -> str:
        ruta_notas = self.base_repo / "notas.md"
        return ruta_notas.read_text(encoding="utf-8") if ruta_notas.exists() else "(Sin notas previas)"

    def ejecutar_pytest(self, ruta: str = "tests/") -> str:
        cmd = ["pytest", "-q", *ruta.split()]
        res = subprocess.run(cmd, cwd=self.base_repo, capture_output=True, text=True)
        salida = (res.stdout + "\n" + res.stderr).strip()
        return salida[:2000]

    def editar_archivo(self, ruta: str, buscar: str, reemplazar: str) -> str:
        if self.rol == "revisor":
            raise ErrorPoliticaAgente("El Revisor opera en modo solo lectura.")
        if ruta.startswith("tests/") or "/tests/" in ruta:
            raise ErrorPoliticaAgente("Política de seguridad: prohibido editar archivos en tests/.")

        objetivo = self._resolver_ruta_segura(ruta)
        contenido = objetivo.read_text(encoding="utf-8")
        if buscar not in contenido:
            return "ERROR: fragmento 'buscar' no encontrado en el archivo."

        print("\n--- PROPUESTA DE EDICIÓN ---")
        print(f"Archivo: {ruta}")
        print(f"- {buscar}\n+ {reemplazar}")
        if self.aprobar_edicion:
            resp = input(f"¿Aprobar edición en {ruta}? [s/n]: ").strip().lower()
            if resp != "s":
                raise ErrorPoliticaAgente("Edición rechazada por el humano en consola ('n').")

        objetivo.write_text(contenido.replace(buscar, reemplazar, 1), encoding="utf-8")
        return f"Archivo {ruta} actualizado correctamente."
