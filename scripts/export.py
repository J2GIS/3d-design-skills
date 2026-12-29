"""Запись моделей: STEP для CAD и рядом STL, который GitHub показывает объёмным. Общая для всех скилов, нужен build123d."""
import io
import re

from build123d import export_step, export_stl

STAMP = "2026-01-01T00:00:00"            # одна дата, чтобы STEP не менялся, пока не поменялись размеры


def content(data):
    """STEP без того, что само меняется от запуска к запуску: переносов строк, сквозных номеров и порядка цветов."""
    data = re.sub(rb"\s+", b"", data)
    data = re.sub(rb"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+'", b"", data)
    shapes, _, colors = data.partition(b"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION")
    return shapes, sorted(re.findall(rb"COLOUR\w*\([^;#]*\)", colors))


def save(shape, step):
    """Записать модель в <деталь>/step/имя.step и <деталь>/stl/имя.stl. Если она не изменилась, файлы остаются прежними."""
    fresh = io.BytesIO()
    export_step(shape, fresh, timestamp=STAMP)
    same = step.exists() and content(step.read_bytes()) == content(fresh.getvalue())
    if not same:
        step.parent.mkdir(exist_ok=True)
        step.write_bytes(fresh.getvalue())
    stl = step.parent.parent / "stl" / f"{step.stem}.stl"
    if not same or not stl.exists():
        stl.parent.mkdir(exist_ok=True)
        export_stl(shape, stl, tolerance=0.01, angular_tolerance=0.2)
    print(f"{step.name}: {'без изменений' if same else 'записан'}")
