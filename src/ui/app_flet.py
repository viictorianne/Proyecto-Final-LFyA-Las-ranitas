"""Interfaz Flet del compilador FI-Lang (probar con flet==0.28.3)."""
import base64
import sys
from pathlib import Path

import flet as ft

ROOT = Path(__file__).resolve().parents[2]
for folder in ("frontend", "backend", "ui"):
    sys.path.insert(0, str(ROOT / "src" / folder))

from lexer import tokenize_code          # Pareja 1
from parser import parse_code            # Pareja 1
from ast_visualizer import render_ast_image

try:
    from tac_generator import TACGenerator   # Pareja 2
except ModuleNotFoundError as ex:
    if ex.name != "tac_generator":
        raise
    TACGenerator = None

EXAMPLE = """int x = 0;
while (x < 3) {
    x = x + 1;
}
if (x == 3) {
    print(x);
} else {
    print(0);
}
"""


def main(page: ft.Page):
    page.title = "Compilador FI-Lang"
    page.padding = 20
    page.window.width = 1200
    page.window.height = 750
    state = {"tac": "", "name": "programa"}

    editor = ft.TextField(
        multiline=True, expand=True, value=EXAMPLE,
        text_style=ft.TextStyle(font_family="Consolas"),
        text_vertical_align=ft.VerticalAlignment.START,
    )
    status = ft.Text()

    table = ft.DataTable(
        columns=[ft.DataColumn(ft.Text(t)) for t in ("Tipo", "Lexema", "Línea", "Columna")],
        rows=[],
    )
    ast_box = ft.Column(scroll=ft.ScrollMode.ALWAYS, expand=True)
    output = ft.Text(selectable=True, font_family="Consolas")

    def compile_code(e):
        # Limpiar resultados anteriores
        state["tac"] = ""
        table.rows.clear()
        ast_box.controls.clear()
        output.value = ""
        output.color = None
        export_btn.disabled = True

        try:
            tokens, _ = tokenize_code(editor.value)
            for tok in tokens:
                table.rows.append(ft.DataRow(cells=[
                    ft.DataCell(ft.Text(str(tok[k])))
                    for k in ("type", "lexeme", "lineno", "column")
                ]))

            ast, errors = parse_code(editor.value, debug=False,
                                     outputdir=str(ROOT / "output"))
            if errors or ast is None:
                output.value = "\n".join(errors) or "No se pudo construir el AST."
                output.color = ft.Colors.RED
                status.value = "Compilación con errores"
                tabs.selected_index = 2
            else:
                image = render_ast_image(ast, state["name"])
                ast_box.controls.append(
                    ft.Row([ft.Image(src_base64=base64.b64encode(
                        Path(image).read_bytes()).decode())], scroll=ft.ScrollMode.ALWAYS))
                if TACGenerator is None:
                    output.value = "Generador TAC pendiente (src/backend/tac_generator.py)."
                else:
                    state["tac"] = TACGenerator().generate(ast)
                    output.value = state["tac"]
                    export_btn.disabled = not state["tac"]
                    saved = save_tac()
                    if saved:
                        status.value = f"TAC guardado en {saved}"
                if not status.value.startswith("TAC guardado"):
                    status.value = "Compilación correcta"
                tabs.selected_index = 1
        except Exception as ex:
            output.value = f"{type(ex).__name__}: {ex}"
            output.color = ft.Colors.RED
            status.value = "Error inesperado"
            tabs.selected_index = 2
        page.update()

    def on_open(e: ft.FilePickerResultEvent):
        if not e.files:
            return
        try:
            editor.value = Path(e.files[0].path).read_text(encoding="utf-8-sig")
            state["name"] = Path(e.files[0].name).stem
            status.value = f"Archivo cargado: {e.files[0].name}"
        except (OSError, UnicodeError) as ex:
            status.value = f"No se pudo abrir: {ex}"
        page.update()

    def save_tac():
        """Guarda el TAC en output/tac/<nombre>.tac y devuelve la ruta."""
        if not state["tac"]:
            return None
        out_dir = ROOT / "output" / "tac"
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            path = out_dir / f"{state['name']}.tac"
            path.write_text(state["tac"] + "\n", encoding="utf-8")
            return path
        except OSError as ex:
            status.value = f"No se pudo guardar el TAC: {ex}"
            return None

    def export_tac(e):
        saved = save_tac()
        if saved:
            status.value = f"TAC exportado en {saved}"
        page.update()

    open_dialog = ft.FilePicker(on_result=on_open)
    page.overlay.append(open_dialog)

    load_btn = ft.ElevatedButton(
        "Cargar .fi",
        on_click=lambda e: open_dialog.pick_files(
            file_type=ft.FilePickerFileType.CUSTOM, allowed_extensions=["fi"]))
    compile_btn = ft.ElevatedButton("Compilar", on_click=compile_code)
    export_btn = ft.ElevatedButton(
        "Exportar .tac", disabled=True, on_click=export_tac)

    tabs = ft.Tabs(expand=True, tabs=[
        ft.Tab(text="Tokens", content=ft.Column(
            [ft.Row([table], scroll=ft.ScrollMode.AUTO)],
            scroll=ft.ScrollMode.AUTO, expand=True)),
        ft.Tab(text="AST", content=ast_box),
        ft.Tab(text="TAC / Errores", content=ft.Column(
            [output], scroll=ft.ScrollMode.AUTO, expand=True)),
    ])

    page.add(ft.Row(expand=True, controls=[
        ft.Column([ft.Row([load_btn, compile_btn, export_btn]), editor, status], expand=2),
        ft.VerticalDivider(),
        ft.Column([tabs], expand=3),
    ]))


if __name__ == "__main__":
    ft.app(target=main)
