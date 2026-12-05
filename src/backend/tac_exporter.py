from pathlib import Path


class TACExporter:
    """Exporta código TAC generado a la carpeta output/tac/ con extensión .tac."""

    @staticmethod
    def export(tac_code: str, filename: str = "salida.tac", output_dir: str = "output/tac") -> str:
        base_dir = Path(output_dir)
        base_dir.mkdir(parents=True, exist_ok=True)

        target = Path(filename)
        if not target.is_absolute() and target.parent == Path("."):
            target = base_dir / target

        if target.suffix.lower() != ".tac":
            target = target.with_suffix(".tac")

        target.write_text(tac_code, encoding="utf-8")
        return str(target.resolve())


def export_tac(tac_code: str, filename: str = "salida.tac", output_dir: str = "output/tac") -> str:
    """Función auxiliar de acceso directo para la interfaz en src/ui."""
    return TACExporter.export(tac_code, filename, output_dir)