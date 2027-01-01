"""Модели серв, качалок и винтов по sizes.toml в STEP и STL: макеты для проверки посадки и зазоров.

python model.py mg90d sg90     пишет <серва>/step/*.step и <серва>/stl/*.stl

Серва: начало координат на оси вала в плоскости низа ушей, этой плоскостью она ложится на крепление. Z вверх по валу,
провод выходит в +X. Качалка: начало на оси в плоскости верха плеч, гнездо вала снизу, плечи вдоль X.

Наружные размеры взяты из справочника. Условно, без замеров: глубина гнезда вала и резьбы в валу, форма головок винтов,
провод. Глубина выемки под винт тоже условная, если её нет в справочнике (recess_h). Фасок и скруглений корпуса нет, вал и
гнездо гладкие, без шлицев. Нужен build123d.
"""
import sys

from build123d import Align, Box, Color, Compound, Cone, Cylinder, Polygon, Pos, Rot, extrude

from geometry import ROOT, arms
from export import save
from sizes import load, sizes

UP, DOWN = (Align.CENTER, Align.CENTER, Align.MIN), (Align.CENTER, Align.CENTER, Align.MAX)
PURPLE, STEEL, DARK, WHITE, CABLE = (Color(0.35, 0.20, 0.55), Color(0.75, 0.75, 0.78), Color(0.10, 0.10, 0.11),
                                     Color(0.95, 0.95, 0.92), Color(0.85, 0.40, 0.10))
FLOOR = 1.0                              # дно между гнездом вала и выемкой под винт, условно


def named(shape, label, color):
    shape.label, shape.color = label, color
    return shape


def values(rec):
    return {k: row[0] for k, row in sizes(rec).items()}


def servo(v, label, thread=0):
    """Корпус с ушами и башенкой, вал и выход провода. thread - диаметр резьбы в торце вала, если винт известен."""
    z0, mid = -v["tab_bottom"], v["shaft_off"] - v["body_l"] / 2
    top, tower = z0 + v["body_top"], v["tower_top"] - v["body_top"]
    body = Pos(mid, 0, z0) * Box(v["body_l"], v["body_w"], v["body_top"], align=UP)
    ears = Pos(mid, 0, 0) * Box(v["tab_l"], v["body_w"], v["tab_t"], align=UP)
    for s in (-1, 1):
        x = mid + s * v["hole_pitch"] / 2
        ears -= Pos(x, 0, 0) * Cylinder(v["hole_d"] / 2, v["tab_t"], align=UP)
        if "tab_slot" in v:                                              # прорезь от отверстия наружу
            ears -= Pos(x + s * 5, 0, 0) * Box(10, v["tab_slot"], v["tab_t"], align=UP)
    body += ears
    body += Pos(0, 0, top) * Cylinder(v["tower_d"] / 2, tower, align=UP)
    body += Pos(v["bump_d"] / 2 - v["bump_reach"], 0, top) * Cylinder(v["bump_d"] / 2, tower, align=UP)
    if "pin_h" in v:                                                     # штырёк на малой башенке, есть у EMAX
        body += Pos(-v["pin_off"], 0, z0 + v["tower_top"]) * Cylinder(v["pin_d"] / 2, v["pin_h"], align=UP)
    shaft = Pos(0, 0, z0 + v["tower_top"]) * Cylinder(v["spline_d"] / 2, v["spline_top"] - v["tower_top"], align=UP)
    if thread:
        shaft -= Pos(0, 0, z0 + v["spline_top"]) * Cylinder(thread / 2, 3.5, align=DOWN)
    cable = Pos(v["shaft_off"], 0, z0 + v["cable_z"]) * Box(3, 3.8, 1.2, align=(Align.MIN, Align.CENTER, Align.CENTER))
    return [named(body, f"Servo_{label}", PURPLE), named(shaft, "Servo_shaft", STEEL), named(cable, "Servo_cable", CABLE)]


def socket(h, v):
    """Глубина гнезда вала: вал упирается в дно, когда качалка надета."""
    return max(v["spline_top"] - v["tower_top"] - (h["above_tower"] - h["hub_h"]), 2.5)


def recess(h, v):
    """Глубина выемки под винт от верха воротника."""
    return h["recess_h"] if "recess_h" in h else max(h["hub_h"] + h["ring_h"] - socket(h, v) - FLOOR, 0.3)


def ribs(h, arms):
    """Рёбра сверху, от воротника вдоль плеч: по два у краёв и одно по оси. К концам они скосом сходят к плечу."""
    end, flat, w, mid = h["rib_l"] / 2, h["rib_flat_l"] / 2, h["rib_side_w"], h["rib_mid_w"] / 2
    slope = Rot(90, 0, 0) * extrude(Polygon((-end, 0), (end, 0), (flat, h["ring_h"]), (-flat, h["ring_h"]), align=None), 10, both=True)
    for a in arms:
        m = (a.w_hub - a.w_tip) / 2 / (a.round_r - a.r_hub)                      # край плеча: y = c - m * x
        c = a.w_hub / 2 + m * a.r_hub
        for s in (-1, 1):
            edge = [(0, s * c), (end, s * (c - m * end)), (end, s * (c - m * end - w)), (0, s * (c - w))]
            yield extrude(Polygon(*(a.turn(x, y) for x, y in edge), align=None), h["ring_h"], dir=(0, 0, 1)) & slope
        edge = [(0, -mid), (end, -mid), (end, mid), (0, mid)]
        yield extrude(Polygon(*(a.turn(x, y) for x, y in edge), align=None), h["ring_h"], dir=(0, 0, 1)) & slope


def horn(kind, h, v, white, label):
    """Качалка kind (single, double или cross) с размерами h на вал сервы v."""
    body = None
    for a in arms(kind, h):
        root = a.w_hub + (a.w_hub - a.w_tip) / (a.round_r - a.r_hub) * a.r_hub          # ширина, продолженная до оси
        edge = [(0, -root / 2), (a.round_r, -a.w_tip / 2), (a.round_r, a.w_tip / 2), (0, root / 2)]
        arm = extrude(Polygon(*(a.turn(x, y) for x, y in edge), align=None), -h["t"])
        arm += Pos(*a.turn(a.round_r, 0), 0) * Cylinder(a.w_tip / 2, h["t"], align=DOWN)
        for r, d in zip(a.holes, a.d):
            arm -= Pos(*a.turn(r, 0), 0) * Cylinder(d / 2, h["t"], align=DOWN)
        if "slot_w" in h:                                                # прорезь вместо отверстий, есть у EMAX
            arm -= Rot(0, 0, a.angle) * Pos((h["slot_r0"] + h["slot_r1"]) / 2, 0, 0) * Box(
                h["slot_r1"] - h["slot_r0"], h["slot_w"], h["t"], align=DOWN)
        body = arm if body is None else body + arm
    body += Cylinder(h["hub_d"] / 2, h["hub_h"], align=DOWN) + Cylinder(h["ring_d"] / 2, h["ring_h"], align=UP)
    if "rib_l" in h:                                                     # белые SG90: воротник шире втулки, вдоль плеч рёбра
        body += Cylinder(h["ring_d"] / 2, h["t"], align=DOWN)
        for rib in ribs(h, arms(kind, h)[:2]):
            body += rib
    body -= Pos(0, 0, -h["hub_h"]) * Cylinder(v["spline_d"] / 2, socket(h, v), align=UP)
    body -= Pos(0, 0, h["ring_h"]) * Cylinder(h.get("recess_d", 4.6) / 2, recess(h, v), align=DOWN)
    body -= Pos(0, 0, h["ring_h"]) * Cylinder(h.get("screw_d", 2.5) / 2, h["hub_h"] + h["ring_h"], align=DOWN)
    return named(body, label, WHITE if white else DARK)


def screw(v, pointed, label):
    """Винт головкой вверх, начало координат в плоскости под головкой."""
    r, rim = v["head_d"] / 2, v["head_h"] * 0.35
    body = Cylinder(r, rim, align=UP) + Pos(0, 0, rim) * Cone(r, r * 0.6, v["head_h"] - rim, align=UP)
    tip = 1.5 if pointed else 0
    body += Cylinder(v["d"] / 2, v["len"] - tip, align=DOWN)
    if pointed:
        body += Pos(0, 0, tip - v["len"]) * Cone(0.1, v["d"] / 2, tip, align=DOWN)
    return named(body, label, STEEL)


def models(name, data):
    """Все модели одной сервы: имя файла -> список тел."""
    rec = data[f"servo.{name}"]
    v, up = values(rec), name.upper()
    thread = data[rec["shaft_screw"]]["d"][0] if "shaft_screw" in rec else 0
    out = {"servo": servo(v, up, thread)}
    kinds = {k: data[f"horn.{name}_{k}"] for k in ("single", "double", "cross") if f"horn.{name}_{k}" in data}
    for kind, h in kinds.items():
        out[f"horn_{kind}"] = [horn(kind, values(h), v, "белая" in h["title"], f"Horn_{kind}_{up}")]
    for kind in ("tab", "shaft"):
        if f"screw.{name}_{kind}" in data:
            out[f"screw_{kind}"] = [screw(values(data[f"screw.{name}_{kind}"]), kind == "tab", f"Screw_{kind}_{up}")]

    fitted = data[rec["horn"]]                                           # сборка: двухплечая качалка на валу и винты
    h, z = values(fitted), v["tower_top"] - v["tab_bottom"]
    z += h["above_tower"]
    parts = [*servo(v, up, thread), Pos(0, 0, z) * horn("double", h, v, "белая" in fitted["title"], "Horn_double")]
    parts[-1] = named(parts[-1], "Horn_double", WHITE if "белая" in fitted["title"] else DARK)
    if "screw_shaft" in out:
        at = Pos(0, 0, z + h["ring_h"] - recess(h, v))
        parts.append(named(at * out["screw_shaft"][0], "Screw_shaft", STEEL))
        mid = v["shaft_off"] - v["body_l"] / 2
        for s in (-1, 1):
            parts.append(named(Pos(mid + s * v["hole_pitch"] / 2, 0, v["tab_t"]) * out["screw_tab"][0], "Screw_tab", STEEL))
    out["assembly"] = parts
    return out


def main(names):
    data = load()
    known = [k[6:] for k in data if k.startswith("servo.")]
    if not names or set(names) - set(known):
        sys.exit(f"укажите сервы из списка: {', '.join(known)}")
    for name in names:
        for file, parts in models(name, data).items():
            for part in parts:
                assert part.is_valid and len(part.solids()) == 1, f"{name} {file}: {part.label} не одно целое тело"
            shape = parts[0] if len(parts) == 1 else Compound(label=f"{name.upper()}_{file}", children=parts)
            save(shape, ROOT / name / "step" / f"{name}_{file}.step")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
