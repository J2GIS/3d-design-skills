"""Модели камеры, передатчика и антенны по sizes.toml в STEP: макеты для проверки посадки и зазоров.

python model.py ascent_lite_plus     пишет <комплект>/step/*.step

Наружные размеры и место кнопки привязки взяты из справочника. Условно, без замеров: рёбра охлаждения, щели разъёмов и
площадки питания на передатчике, форма тонкой части антенны. Кабелей здесь нет: их форма зависит от раскладки, длины и
диаметры записаны в sizes.toml. Нужен build123d.
"""
import sys
from pathlib import Path

from build123d import Align, Axis, Box, Color, Cylinder, Pos, Rot, export_step, fillet

ROOT = Path(__file__).resolve().parent.parent                              # skills/fpv
sys.path.insert(0, str(ROOT.parent.parent / "scripts"))                    # здесь sizes.py, он общий для всех скилов

from sizes import load, sizes  # noqa: E402

UP, DOWN = (Align.CENTER, Align.CENTER, Align.MIN), (Align.CENTER, Align.CENTER, Align.MAX)
AHEAD = (Align.CENTER, Align.MIN, Align.CENTER)                            # от плоскости вперёд по Y
GREY, DARK, BLACK = Color(0.45, 0.46, 0.48), Color(0.20, 0.20, 0.22), Color(0.08, 0.08, 0.08)
STAMP = "2026-01-01T00:00:00"              # одна дата, чтобы STEP не менялся, пока не поменялись размеры


def named(shape, label, color):
    shape.label, shape.color = label, color
    return shape


def rod(d, y0, y1):
    """Цилиндр вдоль Y."""
    return Pos(0, y0, 0) * Rot(-90, 0, 0) * Cylinder(d / 2, y1 - y0, align=UP)


def camera(v, label):
    """Начало координат на оси боковых отверстий, Y вперёд по взгляду, Z вверх."""
    rear = -v["hole_from_rear"]
    board, front = rear + v["conn_d"], rear + v["d"]
    body = Pos(0, board, 0) * Box(v["w"], v["plate_front"] - v["conn_d"], v["h"], align=AHEAD)
    body = fillet(body.edges().filter_by(Axis.Y), v["corner_r"])
    body += Pos(0, rear, 0) * Box(v["conn_w"], v["conn_d"], v["h"] - 2, align=AHEAD)
    body += Pos(0, board, 0) * Box(v["w"], v["boss_front"] - v["conn_d"], v["boss_h"], align=AHEAD)
    head, neck = front - v["lens_head_l"], rear + v["boss_front"] + 1.0
    body += rod(v["neck_d"], board, neck) + rod(v["thread_d"], neck, head) + rod(v["lens_d"], head, front)
    hole = Rot(0, 90, 0) * Cylinder(v["hole_d"] / 2, v["hole_depth"], align=UP)
    for x in (-v["w"] / 2, v["w"] / 2 - v["hole_depth"]):
        body -= Pos(x, 0, 0) * hole
    return named(body, label, GREY)


def vtx(v, label):
    """Начало координат в центре дна, Z к рёбрам охлаждения, Y к коаксиалу, X к площадкам V G R T."""
    h, t = v["side"] / 2, v["t"]
    body = Box(v["side"], v["side"], t, align=UP)
    body = fillet(body.edges().filter_by(Axis.Z), 1.2)
    for i in range(-3, 4):                                                 # рёбра охлаждения
        body -= Pos(0, i * 2.6, t) * Box(v["side"], 1.0, 1.2, align=DOWN)
    body -= Pos(0, h, v["coax_z"]) * Box(7.5, 3.0, 1.6)
    body -= Pos(0, h, v["usb_z"]) * Box(5.0, 3.0, 1.8)
    for i in range(4):                                                     # площадки питания и UART
        body -= Pos(h, 5.7 - i * 2.2, 1.0) * Box(2.0, 1.2, 2.0)
    body -= Pos(h, v["link_y"] - h, v["link_z"]) * Box(2.0, 2.1, 1.0)      # клавиша привязки Link
    p = v["hole_pitch"] / 2
    for x in (-p, p):
        for y in (-p, p):
            body -= Pos(x, y, 0) * Cylinder(0.8, 4, align=UP)
    if v["head_h"]:                                                        # винты корпуса, если их головки выступают
        for s in (-p, p):
            body += Pos(s, s, 0) * Cylinder(v["head_d"] / 2, v["head_h"], align=DOWN)
    body += Pos(0, -h, v["ant_z"]) * Box(3.0, 1.6, 2.0)                    # разъём антенны
    return named(body, label, DARK)


def antenna(v, label):
    """Начало координат на нижнем конце трубки, откуда выходит кабель, Z вверх."""
    body = Cylinder(v["d"] * 0.33, v["len"], align=UP) + Pos(0, 0, 4.8) * Cylinder(v["d"] / 2, 12.8, align=UP)
    return named(body, label, BLACK)


def main(names):
    data = load()
    known = [k.split(".")[1] for k in data if k.startswith("camera.")]
    if not names or set(names) - set(known):
        sys.exit(f"укажите комплекты из списка: {', '.join(known)}")
    for name in names:
        folder = ROOT / name / "step"
        folder.mkdir(exist_ok=True)
        for kind, build in (("camera", camera), ("vtx", vtx), ("antenna", antenna)):
            v = {k: row[0] for k, row in sizes(data[f"{kind}.{name}"]).items()}
            part = build(v, f"{kind.capitalize() if kind != 'vtx' else 'VTX'}_{name}")
            assert part.is_valid and len(part.solids()) == 1, f"{name} {kind}: не одно целое тело"
            export_step(part, str(folder / f"{name}_{kind}.step"), timestamp=STAMP)
        print("записаны", ", ".join(sorted(p.name for p in folder.glob("*.step"))))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
