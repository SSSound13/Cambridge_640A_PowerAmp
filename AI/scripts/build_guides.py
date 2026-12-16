"""Assemble the two published PDF guides from their source documents."""

import io
import json
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "AI/history/main-board-documents"
OUTPUT = ROOT / "doc"


def register_fonts():
    pairs = [
        (Path("C:/Windows/Fonts/segoeui.ttf"), Path("C:/Windows/Fonts/segoeuib.ttf")),
        (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
         Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")),
    ]
    for regular, bold in pairs:
        if regular.is_file() and bold.is_file():
            pdfmetrics.registerFont(TTFont("Body", str(regular)))
            pdfmetrics.registerFont(TTFont("Bold", str(bold)))
            return
    raise SystemExit("Install Segoe UI or DejaVu Sans to regenerate the PDF covers.")


def cover(title, subtitle, entries, sections):
    buffer = io.BytesIO()
    pdf = Canvas(buffer, pagesize=(595, 842))

    def line(x, y, text, size, face="Body", color="#192e35"):
        pdf.setFont(face, size)
        pdf.setFillColor(HexColor(color))
        pdf.drawString(x, y, text)

    def paragraph(y, text):
        for row in simpleSplit(text, "Body", 12, 493):
            line(51, y, row, 12)
            y -= 18
        return y

    line(51, 772, "CAMBRIDGE AUDIO AZUR 640A V1", 11, "Bold", "#006e67")
    for i, text in enumerate(title):
        line(51, 712 - i * 36, text, 30, "Bold")
    y = paragraph(641 if len(title) == 1 else 613, subtitle) - 25
    pdf.setStrokeColor(HexColor("#bccbd0"))
    pdf.line(51, y, 544, y)
    y -= 30
    line(51, y, "Содержание", 17, "Bold")
    for label, page in entries:
        y -= 27
        line(51, y, label, 12, "Body")
        pdf.setFont("Bold", 12)
        pdf.drawRightString(544, y, str(page))
    for heading, body in sections:
        y -= 45
        line(51, y, heading, 15, "Bold", "#006e67")
        y = paragraph(y - 23, body)
    assert y > 70
    pdf.setStrokeColor(HexColor("#bccbd0"))
    pdf.line(51, 56, 544, 56)
    line(51, 35, "Основная плата усилителя мощности", 10, "Body", "#50656c")
    pdf.save()
    buffer.seek(0)
    return buffer


def combine(filename, title, first_page, sources):
    writer = PdfWriter()
    writer.append(first_page, import_outline=False)
    writer.add_outline_item("О руководстве", 0)
    for source, bookmark, subheadings in sources:
        index = len(writer.pages)
        writer.append(SOURCES / source, import_outline=False)
        section = writer.add_outline_item(bookmark, index)
        for label, offset in subheadings:
            writer.add_outline_item(label, index + offset, parent=section)
    writer.add_metadata({"/Title": title, "/Subject": "Cambridge Audio Azur 640A V1"})
    with (OUTPUT / filename).open("wb") as stream:
        writer.write(stream)


def build():
    register_fonts()
    manifest = json.loads((ROOT / "KiCad Project/production/manifest.json").read_bytes())
    maps = json.loads((SOURCES / "assembly-notes/source.json").read_bytes())
    assert maps["pcb_sha256"] == manifest["pcb_sha256"]
    assembly = "assembly-notes/640A_PowerAmp_v2_assembly_instructions.pdf"
    pages = PdfReader(SOURCES / assembly).pages
    assembly_pages = len(pages)
    stages = []
    for index, page in enumerate(pages):
        heading = page.extract_text().splitlines()[0]
        if heading.startswith(f"{len(stages)+1:02d}. "):
            stages.append((heading[4:], index))
    assert len(stages) == 13
    combine("Assembly.pdf", "Сборка основной платы",
            cover(["Сборка основной платы"],
                  "Монтаж деталей и подключение жгутов сменной четырёхслойной платы.",
                  [("Порядок монтажа и карты по этапам", 2),
                   ("Контроль монтажа перед включением", assembly_pages + 1),
                   ("Разъёмы, цвета проводов и сборка жгута", assembly_pages + 2)],
                  [("Какая плата показана",
                    f"Монтажные карты от 16 ноября 2026 года соответствуют производственному комплекту PCB 51df3189. "
                    f"Контрольная сумма исходной платы начинается с {maps['pcb_sha256'][:16]}. "
                    "Для другой ревизии сверяйте расположение деталей с её проектом KiCad."),
                   ("Что открыть рядом",
                    "Номиналы и список деталей находятся в BOM.xlsx. После монтажа переходите к отдельному "
                    "руководству Verification.pdf для проверки и первого включения.")]),
            [(assembly, "Монтаж в 13 этапов", stages + [("Контроль монтажа", assembly_pages - 1)]),
             ("640A_PowerAmp_v2_wiring.pdf", "Разъёмы и подключение жгутов", [])])

    report = json.loads((SOURCES / "v2/routing-review/final-drc.json").read_bytes())
    assert not report["unconnected_items"] and not report["schematic_parity"]
    combine("Verification.pdf", "Проверка и первое включение",
            cover(["Проверка и первое включение"],
                  "Порядок проверки собранного усилителя, контрольные точки и установка тока покоя.",
                  [("До включения и проверка разряда", 2), ("Включение через ограничитель и измерения", 3),
                   ("Карта точек измерения", 5), ("Ток покоя и проверка после прогрева", 6)],
                  [("Что уже известно",
                    "Плата собрана и успешно прошла испытания в усилителе Cambridge Audio Azur 640A V1. "
                    "В руководстве приведены контрольные значения для настройки."),
                   ("Проверка проекта в KiCad",
                    "В отчёте по текущей разводке нет несоединённых цепей и расхождений со схемой. "
                    "Остаются замечания к шелкографии и пересечение монтажных контуров D2 и R107. "
                    "Перед измерениями сверьте обозначения и положение точек с вашей платой.")]),
            [("v2/FIRST_POWER_UP_V2.pdf", "Процедура первого включения",
              [("Ограничитель и измерение питания", 1), ("Карта точек измерения", 3),
               ("Ток покоя и прогрев", 4)])])


if __name__ == "__main__":
    build()
