"""Чертёж качалок сервы по её sizes.toml: размеры 4:1 и вторая страница с контурами 1:1.

python horns.py mg90d     пишет mg90d/horns.pdf и mg90d/horns.png

Нужны matplotlib и записи horn.<серва>_single, _double и _cross. Рядом с числом стоит имя строки, цвет показывает
метку источника (TONES), поэтому после нового замера достаточно поменять строку в toml и запустить скрипт.
"""
import sys
from math import cos, pi, sin

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from sizes import ROOT, load

INK, BLUE, ORANGE, FILL, GREY = "#111111", "#1f5fd0", "#c2570c", "#e9e9e6", "#8a8a8a"
HUB = "#d9d9d5"
TONES = [(INK, ("замер", "паспорт", "чертёж")), (BLUE, ("масштаб", "фото")), (ORANGE, ("аналог", "типовое"))]
W, H = 297, 210                     # лист A4, мм


def num(x, digits=2):
    return f"{round(x + 1e-9, digits):g}".replace(".", ",")


def tone(row):
    return next(c for c, kinds in TONES if row[3] in kinds)


class Arm:
    """Плечо: направление, вылет от оси, ширина у втулки и у кончика, отверстия и их диаметры."""

    def __init__(self, angle, tip, w_hub, w_tip, r_hub, hole1, step, count, d, other=()):
        self.angle, self.tip, self.w_hub, self.w_tip, self.r_hub = angle, tip, w_hub, w_tip, r_hub
        self.holes = [hole1 + i * step for i in range(count)]
        self.d = [dict(other).get(i + 1, d) for i in range(count)]
        self.round_r = tip - w_tip / 2          # где начинается скругление

    def turn(self, x, y):
        a = self.angle * pi / 180
        return x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)

    def outline(self):
        r = self.w_tip / 2
        arc = [(self.round_r + r * sin(t), r * cos(t)) for t in [i * pi / 40 for i in range(41)]]
        m = (self.w_hub - self.w_tip) / 2 / (self.round_r - self.r_hub)       # край плеча: y = c - m * x
        c = self.w_hub / 2 + m * self.r_hub
        d = c * c * m * m - (1 + m * m) * (c * c - self.r_hub ** 2)
        x0 = (c * m + max(d, 0) ** 0.5) / (1 + m * m)                         # где край выходит из окружности втулки
        return [self.turn(x, y) for x, y in [(x0, c - m * x0), *arc, (x0, m * x0 - c)]]


def arms(kind, h):
    """Плечи качалки из записи справочника. h: имя размера -> значение."""
    r = h["hub_d"] / 2
    if kind == "single":
        return [Arm(0, h["len"] - r, h["w_hub"], h["w_tip"], r, h["hole1_r"], h["hole_step"], h["holes"], h["hole_d"],
                    {6: h["hole6_d"]})]
    if kind == "double":
        return [Arm(a, h["len"] / 2, h["w_hub"], h["w_tip"], r, h["hole1_r"], h["hole_step"], h["holes"], h["hole_d"])
                for a in (0, 180)]
    side = [Arm(a, h["side_len"] / 2, h["side_w"], h["side_w"], r, h["side_hole1_r"], h["side_hole_step"],
                h["side_holes"], h["hole_d"]) for a in (90, 270)]
    return [Arm(0, h["short_r"], h["short_w_hub"], h["w_tip"], r, h["short_hole1_r"], h["hole_step"],
                h["short_holes"], h["hole_d"]),
            Arm(180, h["long_r"], h["long_w_hub"], h["w_tip"], r, h["long_hole1_r"], h["hole_step"],
                h["long_holes"], h["hole_d"]), *side]


class Sheet:
    """Лист в миллиметрах бумаги."""

    def __init__(self):
        self.fig = plt.figure(figsize=(W / 25.4, H / 25.4))
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set(xlim=(0, W), ylim=(0, H))
        self.ax.axis("off")

    def line(self, x, y, c=INK, w=0.35, **kw):
        self.ax.plot(x, y, color=c, lw=w * 72 / 25.4, solid_capstyle="butt", **{"zorder": 1, **kw})

    def text(self, x, y, s, c=INK, size=8.5, ha="left", va="center", **kw):
        self.ax.text(x, y, s, color=c, fontsize=size, ha=ha, va=va, **kw)

    def arrow(self, x, y, dx, dy, c):
        """Стрелка с остриём в (x, y), смотрит вдоль (dx, dy)."""
        a, b = 2.2, 0.42
        self.ax.fill([x, x - a * dx - b * dy, x - a * dx + b * dy], [y, y - a * dy + b * dx, y - a * dy - b * dx],
                     color=c, lw=0, zorder=4)

    def dim_h(self, x0, x1, y, s, c, y0, y1=None, size=8.5):
        """Размер по горизонтали на высоте y, выноски от y0 и y1."""
        for x, start in ((x0, y0), (x1, y0 if y1 is None else y1)):
            self.line([x, x], [start + (0.8 if y > start else -0.8), y + (1.2 if y > start else -1.2)], c, 0.16, zorder=4)
        self.line([x0, x1], [y, y], c, 0.16, zorder=4)
        self.arrow(x0, y, -1, 0, c)
        self.arrow(x1, y, 1, 0, c)
        self.text((x0 + x1) / 2, y + 0.7, s, c, size, "center", "bottom")

    def dim_v(self, y0, y1, x, s, c, x0, x1=None, size=8.5):
        """Размер по вертикали, выноски от x0 и x1."""
        for y, start in ((y0, x0), (y1, x0 if x1 is None else x1)):
            self.line([start + (0.8 if x > start else -0.8), x + (1.2 if x > start else -1.2)], [y, y], c, 0.16, zorder=4)
        self.line([x, x], [y0, y1], c, 0.16, zorder=4)
        self.arrow(x, y0, 0, -1, c)
        self.arrow(x, y1, 0, 1, c)
        self.text(x - 0.7, (y0 + y1) / 2, s, c, size, "right", "center", rotation=90)

    def dim_in(self, x, y0, y1, s, c, below, side=1):
        """Узкий размер по вертикали: стрелки снаружи, число у нижней или верхней."""
        for y, way in ((y0, 1), (y1, -1)):
            self.line([x, x], [y, y - way * 6.5], c, 0.16, zorder=4)
            self.arrow(x, y, 0, way, c)
        self.text(x + side * 1.2, y0 - 4.8 if below else y1 + 4.8, s, c, 8.5, "left" if side > 0 else "right")

    def leader(self, x, y, tx, ty, s, c, ha="left"):
        self.line([x, tx], [y, ty], c, 0.16, zorder=4)
        self.ax.add_patch(plt.Circle((x, y), 0.45, color=c, lw=0, zorder=4))
        self.text(tx + (0.8 if ha == "left" else -0.8), ty, s, c, 8.5, ha)

    def horn(self, cx, cy, k, kind, h, w=0.35):
        """Качалка в масштабе k, ось в (cx, cy)."""
        to = lambda pts: ([cx + k * x for x, _ in pts], [cy + k * y for _, y in pts])
        ring = lambda r, x=0.0, y=0.0: to([(x + r * cos(i * pi / 45), y + r * sin(i * pi / 45)) for i in range(91)])
        parts = arms(kind, h)
        for a in parts:                                  # общий контур: линии вдвое толще, внутреннюю половину закроет заливка
            self.line(*to(a.outline()), w=2 * w)
        for a in parts:
            self.ax.fill(*to(a.outline()), color=FILL, lw=0, zorder=2)
        self.ax.fill(*ring(h["hub_d"] / 2), color=HUB, lw=0, zorder=3)
        self.line(*ring(h["hub_d"] / 2), w=w, zorder=3)
        self.line(*ring(h["recess_d"] / 2), w=w / 2, zorder=3)
        circles = [(h["screw_d"] / 2, 0, 0)] + [(d / 2, *a.turn(r, 0)) for a in parts for r, d in zip(a.holes, a.d)]
        for c in circles:
            self.ax.fill(*ring(*c), color="white", lw=0, zorder=3)
            self.line(*ring(*c), w=w / 2, zorder=3)
        for a in parts:                                                       # осевые
            x, y = a.turn(a.tip + 1.2, 0)
            self.line([cx, cx + k * x], [cy, cy + k * y], GREY, 0.1, dashes=(9, 2, 1.5, 2), zorder=3)
        return parts


def chain(s, cx, y, k, arm, step, y0, c, sign=1):
    """Размерная цепь: ось - первое отверстие - последнее. Возвращает середину первого звена, подпись к нему отдельно."""
    a, b = (cx + sign * k * r for r in (arm.holes[0], arm.holes[-1]))
    s.dim_h(*sorted((cx, a)), y, "", c, y0)
    s.dim_h(*sorted((a, b)), y, f"{len(arm.holes) - 1} × {num(step)}  hole_step", c, y0)
    return (cx + a) / 2


def dims_page(title, rec, tower_d):
    k, s = 4, Sheet()
    v = {kind: {n: row[0] for n, row in rec[kind].items() if isinstance(row, list)} for kind in rec}
    s.text(12, 199, title, size=16, weight="bold")
    s.text(12, 191.5, "Масштаб 4:1, мм, вид со стороны винта. Рядом с числом имя строки в sizes.toml")
    for i, words in enumerate(("чёрным: замер штангенциркулем", "синим: снято с фотографии, точность около 0,15 мм",
                               "оранжевым: взято у похожей качалки или обычное значение, лучше промерить")):
        s.text(285, 199.5 - 5.5 * i, words, TONES[i][0], ha="right")

    for kind, cx, label in (("single", 42, "Односторонняя"), ("double", 208, "Двухплечая")):
        h, c, cy = v[kind], {n: tone(rec[kind][n]) for n in v[kind]}, 148
        tag = lambda key, sign="": f"{sign}{num(h[key])}  {key}"
        a = s.horn(cx, cy, k, kind, h)[0]
        left = cx - k * (h["hub_d"] / 2 if kind == "single" else h["len"] / 2)
        right, half, q = cx + k * a.tip, k * h["w_tip"] / 2, k * h["hub_d"] / 2 * 0.7071
        s.text(left, cy + 34, f"{label}, {kind}", size=11, weight="bold")
        s.dim_h(left, right, cy + 25, tag("len"), c["len"], cy)
        s.dim_v(cy - half, cy + half, right + 8, "", c["w_tip"], cx + k * a.round_r)
        s.text(right + 1.5, cy + half + 3.2, tag("w_tip"), c["w_tip"])
        s.text(chain(s, cx, cy - 23, k, a, h["hole_step"], cy, c["hole1_r"]), cy - 24, tag("hole1_r"), c["hole1_r"],
               ha="center", va="top")
        w = k * h["w_hub"] / 2
        s.dim_in(cx + k * a.r_hub + 1.2, cy - w, cy + w, tag("w_hub"), c["w_hub"], below=False)
        if kind == "single":
            at = lambda i: cx + k * a.holes[i]
            s.leader(at(1), cy, at(1) + 8.5, cy + 19.5, f"{h['holes']} holes, Ø{num(h['hole_d'])} hole_d", c["holes"])
            s.leader(at(5), cy, at(5) - 3, cy - 15.5, tag("hole6_d", "Ø"), c["hole6_d"], "right")
            s.dim_v(cy - k * h["hub_d"] / 2, cy + k * h["hub_d"] / 2, left - 8, tag("hub_d", "Ø"), c["hub_d"], cx)
            for key, x, y in (("recess_d", 36, cy - 19.5), ("screw_d", 39.5, cy - 25.5)):
                r = k * h[key] / 2 * 0.7071
                s.leader(cx - r, cy - r, x, y, tag(key, "Ø"), c[key], "right")
        else:
            x = cx - k * a.holes[4]
            s.leader(x, cy, x + 3, cy - 16.5, f"по {h['holes']} holes, Ø{num(h['hole_d'])} hole_d", c["holes"])
            s.leader(cx - q, cy + q, cx - q - 6, cy + q + 7, tag("hub_d", "Ø"), c["hub_d"], "right")
            side_view(s, cx, 104, k, h, c, tower_d)

    h, c, cx, cy = v["cross"], {n: tone(rec["cross"][n]) for n in v["cross"]}, 96, 57
    tag = lambda key, sign="": f"{sign}{num(h[key])}  {key}"
    short, long, *_ = s.horn(cx, cy, k, "cross", h)
    left, right, top = cx - k * h["long_r"], cx + k * h["short_r"], k * h["side_len"] / 2
    s.text(left, cy + top + 20, "Крестовая, cross", size=11, weight="bold")
    y = cy + top + 5
    for arm, sign, key, ha in ((long, -1, "long", "right"), (short, 1, "short", "left")):
        x = chain(s, cx, y, k, arm, h["hole_step"], cy, c[f"{key}_hole1_r"], sign)
        s.line([x, x], [y, y + 4.6], c[f"{key}_hole1_r"], 0.16, zorder=4)
        s.text(cx + sign * 2, y + 6.4, tag(f"{key}_hole1_r"), c[f"{key}_hole1_r"], ha=ha)
        s.text(cx + sign * k * arm.holes[-1] + (0 if sign < 0 else 5), y + 6.4, tag(f"{key}_holes"), c[f"{key}_holes"],
               ha="left" if sign < 0 else "right")
        w = k * arm.w_hub / 2
        s.dim_in(cx + sign * (k * arm.r_hub + 1.2), cy - w, cy + w, tag(f"{key}_w_hub"), c[f"{key}_w_hub"], below=True, side=sign)
    s.dim_h(left, cx, cy - top - 5, tag("long_r"), c["long_r"], cy)
    s.dim_h(cx, right, cy - top - 5, tag("short_r"), c["short_r"], cy)
    s.dim_h(left, right, cy - top - 12, tag("len"), c["len"], cy)
    half = k * h["w_tip"] / 2
    s.dim_v(cy - half, cy + half, left - 7, tag("w_tip"), c["w_tip"], cx - k * long.round_r)
    s.dim_v(cy - top, cy + top, right + 9, tag("side_len"), c["side_len"], cx)
    w, y = k * h["side_w"] / 2, cy - top + k * 1.9
    for x, way in ((cx - w, 1), (cx + w, -1)):                                # ширина короткого отрезка, стрелки снаружи
        s.line([x, x - way * 6.5], [y, y], c["side_w"], 0.16, zorder=4)
        s.arrow(x, y, way, 0, c["side_w"])
    s.text(cx + w + 7.2, y, tag("side_w"), c["side_w"])
    q = k * h["hub_d"] / 2 * 0.7071
    s.leader(cx - q, cy + q, cx - q + 1, cy + 25, f"Ø{num(h['hub_d'])}\nhub_d", c["hub_d"], "right")
    y = cy + k * (h["side_hole1_r"] + h["side_hole_step"])
    s.leader(cx, y, cx + k * short.holes[0] + 1.5, y, f"по {tag('side_holes')}\n{tag('side_hole1_r')}\n{tag('side_hole_step')}",
             c["side_holes"])
    x = cx + k * short.holes[2]
    s.leader(x, cy, x + 3, cy + 15.5, tag("hole_d", "Ø"), c["hole_d"])

    centers(s, 190, 66, v)
    for i, line in enumerate(("screw_d и recess_d одинаковые у всех трёх, подписаны на single.",
                              "Высоты не измерены ни у одной: у single и cross они",
                              "взяты такими же, как у double.")):
        s.text(190, 34 - 4.5 * i, line, GREY, 8)
    return s.fig


def side_view(s, cx, y, k, h, c, tower_d):
    """Двухплечая сбоку: верх плеч на высоте y, левое плечо обрезано, под втулкой башенка сервы."""
    tag = lambda key, sign="": f"{sign}{num(h[key])}  {key}"
    r, ring, tower = k * h["hub_d"] / 2, k * h["ring_d"] / 2, k * tower_d / 2
    x0, x1, low, base = cx - r - 6, cx + k * h["len"] / 2, y - k * h["t"], y - k * h["above_tower"]
    for xa, xb, ya, yb, fill in ((x0, x1, low, y, FILL), (cx - r, cx + r, y - k * h["hub_h"], low, HUB),
                                 (cx - ring, cx + ring, y, y + k * h["ring_h"], HUB)):
        s.ax.fill([xa, xb, xb, xa], [ya, ya, yb, yb], color=fill, lw=0, zorder=2)
    s.line([x0, x1, x1, cx + r, cx + r, cx - r, cx - r, x0], [y, y, low, low, y - k * h["hub_h"], y - k * h["hub_h"], low, low], zorder=3)
    s.line([cx - ring, cx - ring, cx + ring, cx + ring], [y, y + k * h["ring_h"], y + k * h["ring_h"], y], zorder=3)
    mid = (y + low) / 2                                                       # линия обрыва
    s.line([x0, x0, x0 - 1, x0 + 1, x0, x0], [y + 1.2, mid + 1.2, mid + 0.5, mid - 0.5, mid - 1.2, low - 1.2], w=0.18, zorder=3)
    s.line([cx - tower, cx - tower, cx + tower, cx + tower], [base - 5, base, base, base - 5], GREY, 0.25, zorder=3)
    s.text(cx, base - 2.8, "башенка сервы", GREY, 7.5, "center")
    s.text(cx + r + 9, base + 4.5, "double, вид сбоку", INK, 8.5)

    s.dim_h(cx - ring, cx + ring, y + k * h["ring_h"] + 5, tag("ring_d", "Ø"), c["ring_d"], y + k * h["ring_h"])
    s.dim_v(y - k * h["hub_h"], y, x0 - 6, tag("hub_h"), c["hub_h"], cx - r, x0)
    s.dim_v(base, y, x1 + 14, "", c["above_tower"], cx + tower, x1)
    s.text(x1 + 13, base - 2.6, tag("above_tower"), c["above_tower"], ha="right")
    for x, ya, yb, start, key in ((x1 + 5, low, y, x1, "t"), (cx + ring + 5, y, y + k * h["ring_h"], cx + ring, "ring_h")):
        for q, way in ((ya, 1), (yb, -1)):                                    # узкие высоты, стрелки снаружи
            s.line([start + 0.8, x + 1.2], [q, q], c[key], 0.16, zorder=4)
            s.line([x, x], [q, q - way * 5], c[key], 0.16, zorder=4)
            s.arrow(x, q, 0, way, c[key])
        s.text(x + 1.2, yb + 4, tag(key), c[key])


def centers(s, x, y, v):
    s.text(x, y, "Центры отверстий от оси", size=10, weight="bold")
    parts = arms("cross", v["cross"])
    for label, arm in (("single", arms("single", v["single"])[0]), ("double, каждое плечо", arms("double", v["double"])[0]),
                       ("cross, плечо long", parts[1]), ("cross, плечо short", parts[0]), ("cross, отрезок side", parts[2])):
        y -= 4.5
        s.text(x, y, label, size=8)
        for i, q in enumerate(arm.holes):
            s.text(x + 49.5 + 7.5 * i, y, f"{q + 1e-9:.1f}".replace(".", ","), BLUE, 8, "right")


def compare_table(s, x, y, rec):
    """Замер рядом с тем же размером по фото."""
    s.text(x, y, "Замер и фото", size=10, weight="bold")
    s.text(x + 62, y, "замер", GREY, 8, "right")
    s.text(x + 66, y, "фото", GREY, 8)
    for kind in rec:
        for i, (key, seen) in enumerate(rec[kind]["photo"].items()):
            y -= 4.5
            if i == 0:
                s.line([x, x + 95], [y + 2.3, y + 2.3], GREY, 0.08)
                s.text(x, y, kind, size=8)
            s.text(x + 26, y, key, size=8)
            s.text(x + 62, y, num(rec[kind][key][0]), tone(rec[kind][key]), 8, "right")
            s.text(x + 66, y, "–".join(num(q) for q in seen), BLUE, 8)


def outlines_page(title, rec):
    """Контуры 1:1: качалку можно положить на лист."""
    s = Sheet()
    s.text(30, 185, f"{title}: контуры 1:1", size=14, weight="bold")
    s.text(30, 177, "Печатать в масштабе 100 %, без подгонки под страницу. Отрезок внизу должен получиться ровно 50 мм.")
    for kind, x in (("single", 45), ("double", 110), ("cross", 185)):
        s.horn(x, 130, 1, kind, {n: row[0] for n, row in rec[kind].items() if isinstance(row, list)}, w=0.12)
        s.text(x + (7.5 if kind == "single" else 0), 114,
               {"single": "односторонняя, single", "double": "двухплечая, double", "cross": "крестовая, cross"}[kind], ha="center")
    s.line([30, 80], [90, 90], w=0.2)
    for i in range(6):
        s.line([30 + 10 * i] * 2, [90, 93 if i in (0, 5) else 91.5], w=0.2)
    s.text(55, 86, "50 мм", ha="center")
    compare_table(s, 170, 92, rec)
    return s.fig


def main(name):
    data = load()
    rec = {k: data.get(f"horn.{name}_{k}") for k in ("single", "double", "cross")}
    if missing := [f"horn.{name}_{k}" for k, r in rec.items() if r is None]:
        sys.exit(f"нет записей {', '.join(missing)}: чертёж строится по трём качалкам")
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    title = f"Качалки {name.upper()}"
    if "чёрн" in rec["double"]["title"]:
        title += ", чёрные"
    out = ROOT / name
    page = dims_page(title, rec, data[f"servo.{name}"]["tower_d"][0])
    page.savefig(out / "horns.png", dpi=170)
    with PdfPages(out / "horns.pdf", metadata={"Title": title, "CreationDate": None}) as pdf:
        pdf.savefig(page)
        pdf.savefig(outlines_page(title, rec))
    print("записаны", out / "horns.pdf", "и horns.png")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
