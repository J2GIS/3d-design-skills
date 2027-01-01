"""Схема корпуса сервы и её комплектных винтов с размерами из sizes.toml, 3:1.

python servo.py mg90d sg90     пишет <серва>/servo.png

Цвет размера показывает, насколько ему можно верить, см. WORDS. Нужен matplotlib.
"""
import sys

import matplotlib.pyplot as plt

from geometry import ROOT
from sheet import FILL, GREY, HUB, INK, TONES, Sheet, num, tone
from sizes import load, sizes

WORDS = ("чёрным: замер, паспорт или подпись на чертеже", "синим: снято по пикселям с чертежа или фото",
         "оранжевым: взято у похожей сервы или обычное значение, лучше промерить")
K = 3


def draw(name, rec, screws):
    row = sizes(rec)
    v = {k: r[0] for k, r in row.items()}
    c = {k: tone(r) for k, r in row.items()}
    s = Sheet()
    s.text(12, 199, f"Корпус {name.upper()}", size=16, weight="bold")
    s.text(12, 191.5, "Масштаб 3:1, размеры в мм, высоты от дна корпуса. Рядом с числом имя строки в sizes.toml")
    for i, words in enumerate(WORDS):
        s.text(285, 199.5 - 5.5 * i, words, TONES[i][0], ha="right")

    def rect(x0, y0, x1, y1, fill=FILL):
        s.ax.fill([x0, x1, x1, x0], [y0, y0, y1, y1], color=fill, lw=0, zorder=2)
        s.line([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], zorder=3)

    def label(key, sign=""):
        return f"{sign}{num(v[key])}  {key}"

    # вид сбоку: правый торец корпуса (со стороны вала) в x = xr, дно в y = yb
    xr, yb = 143, 48
    X, Y = (lambda x: xr + K * x), (lambda y: yb + K * y)
    mid, shaft = -v["body_l"] / 2, -v["shaft_off"]
    tab = mid + v["tab_l"] / 2
    rect(X(shaft) - K * v["spline_d"] / 2, Y(v["tower_top"]), X(shaft) + K * v["spline_d"] / 2, Y(v["spline_top"]), "white")
    rect(X(shaft - v["bump_reach"]), Y(v["body_top"]), X(shaft - v["tower_d"] / 2), Y(v["tower_top"]))
    rect(X(shaft - v["tower_d"] / 2), Y(v["body_top"]), X(shaft + v["tower_d"] / 2), Y(v["tower_top"]))
    rect(X(2 * mid - tab), Y(v["tab_bottom"]), X(tab), Y(v["tab_bottom"] + v["tab_t"]))
    rect(X(-v["body_l"]), Y(0), X(0), Y(v["body_top"]))
    rect(X(0), Y(v["cable_z"] - 0.6), X(3), Y(v["cable_z"] + 0.6), "white")
    s.line([X(shaft)] * 2, [Y(v["body_top"]), Y(v["spline_top"] + 1.5)], GREY, 0.1, dashes=(9, 2, 1.5, 2), zorder=4)
    for side in (-1, 1):
        x = X(mid + side * v["hole_pitch"] / 2)
        s.line([x, x], [Y(v["tab_bottom"] - 1), Y(v["tab_bottom"] + v["tab_t"] + 1)], GREY, 0.1, dashes=(9, 2, 1.5, 2), zorder=4)

    s.dim_h(X(-v["body_l"]), X(0), yb - 8, label("body_l"), c["body_l"], yb)
    half = v["hole_pitch"] / 2
    s.dim_h(X(mid - half), X(mid + half), yb - 16, label("hole_pitch"), c["hole_pitch"], Y(v["tab_bottom"]))
    s.dim_h(X(2 * mid - tab), X(tab), yb - 24, label("tab_l"), c["tab_l"], Y(v["tab_bottom"]))
    left = X(2 * mid - tab)
    s.dim_v(yb, Y(v["tab_bottom"]), left - 7, label("tab_bottom"), c["tab_bottom"], left)
    s.dim_v(yb, Y(v["tower_top"]), left - 15, label("tower_top"), c["tower_top"], X(shaft - v["bump_reach"]))
    s.dim_v(yb, Y(v["spline_top"]), left - 23, label("spline_top"), c["spline_top"], X(shaft))
    s.dim_v(yb, Y(v["body_top"]), X(tab) + 24, label("body_top"), c["body_top"], X(0))
    s.dim_h(X(shaft), X(0), Y(v["spline_top"]) + 7, label("shaft_off"), c["shaft_off"], Y(v["spline_top"]), Y(v["body_top"]))
    t0, t1, x = Y(v["tab_bottom"]), Y(v["tab_bottom"] + v["tab_t"]), X(tab) + 4
    for y, way in ((t0, 1), (t1, -1)):
        s.line([x, x], [y, y - way * 6], c["tab_t"], 0.16, zorder=4)
        s.arrow(x, y, 0, way, c["tab_t"])
    clear = abs(t1 + 8 - Y(v["body_top"])) > 2                           # иначе число ляжет на выноску body_top
    s.text(x - 1, t1 + 8 if clear else t0 - 8, label("tab_t"), c["tab_t"], ha="center")
    s.dim_v(yb, Y(v["cable_z"]), X(tab) + 3.5, "", c["cable_z"], X(3))          # до середины провода
    s.text(X(tab) + 5, (yb + Y(v["cable_z"])) / 2, label("cable_z"), c["cable_z"])

    # вид сверху: правый торец корпуса в x = xr, ось сервы в y = yt
    xr, yt = 268, 140
    y0, y1 = yt - K * v["body_w"] / 2, yt + K * v["body_w"] / 2
    rect(X(2 * mid - tab), y0, X(tab), y1)
    rect(X(-v["body_l"]), y0, X(0), y1)
    circle = lambda x, d, fill, z=3: s.ax.add_patch(plt.Circle((X(x), yt), K * d / 2, fc=fill, ec=INK, lw=0.35 * 72 / 25.4, zorder=z))
    circle(shaft - v["bump_reach"] + v["bump_d"] / 2, v["bump_d"], FILL)
    circle(shaft, v["tower_d"], HUB)
    circle(shaft, v["spline_d"], "white")
    for side in (-1, 1):
        circle(mid + side * half, v["hole_d"], "white")
        if "tab_slot" in v:                                              # прорезь от отверстия наружу
            hw, edge = K * v["tab_slot"] / 2, X(mid + side * v["tab_l"] / 2)
            start = X(mid + side * (half + ((v["hole_d"] / 2) ** 2 - (v["tab_slot"] / 2) ** 2) ** 0.5))
            s.ax.fill([start - side * 0.6, edge + side * 0.3, edge + side * 0.3, start - side * 0.6], [yt - hw, yt - hw, yt + hw, yt + hw], color="white", lw=0, zorder=4)
            for q in (yt - hw, yt + hw):
                s.line([start, edge], [q, q], zorder=5)
    if "tab_slot" in v:
        s.leader(X(tab) - 1.2, yt - K * v["tab_slot"] / 2, X(tab) - 17, y0 - 5, label("tab_slot"), c["tab_slot"])
    s.dim_v(y0, y1, X(tab) + 8, label("body_w"), c["body_w"], X(tab))
    far = shaft - v["bump_reach"]
    s.dim_h(X(far), X(shaft), y0 - 8, label("bump_reach"), c["bump_reach"], yt)
    s.leader(X(mid - half), yt, X(mid - half) - 4, y1 + 7, label("hole_d", "Ø"), c["hole_d"])
    q = 0.7071 / 2
    s.leader(X(shaft - q * v["tower_d"]), yt + K * q * v["tower_d"], X(shaft) - 12, y1 + 14, label("tower_d", "Ø"), c["tower_d"])
    s.leader(X(shaft + q * v["spline_d"]), yt + K * q * v["spline_d"], X(shaft) + 6, y1 + 7, label("spline_d", "Ø"), c["spline_d"])
    s.leader(X(far + v["bump_d"] / 2), yt - K * v["bump_d"] / 2, X(far) - 14, y0 - 8, label("bump_d", "Ø"), c["bump_d"], "right")

    # границы для всего, что не подтверждено
    y = 104
    s.text(184, y, "Чему верить меньше всего", size=10, weight="bold")
    s.text(284, y, "значение, от и до", GREY, 8, "right")
    order = [k for _, kinds in reversed(TONES) for k in row if row[k][3] in kinds and tone(row[k]) != INK]
    for key in order[:16]:
        y -= 4.6
        value, low, high, kind, _ = row[key]
        s.text(184, y, key, c[key], 8)
        s.text(212, y, kind, c[key], 8)
        s.text(284, y, f"{num(value)}   {num(low)}–{num(high)}", c[key], 8, "right")
    if screws:
        s.text(184, y - 12, "Винты из комплекта", size=10, weight="bold")
        for x, (kind, screw) in zip((197, 250), screws.items()):
            draw_screw(s, x, y - 33, kind, screw)
    s.fig.savefig(ROOT / name / "servo.png", dpi=170)
    plt.close(s.fig)
    print("записан", ROOT / name / "servo.png")


def draw_screw(s, x, y, kind, rec):
    """Винт лёжа, головкой влево: x - низ головки, y - ось."""
    row = sizes(rec)
    d, length, head_d, head_h = (K * row[k][0] for k in ("d", "len", "head_d", "head_h"))
    tag = lambda key, sign="": f"{sign}{num(row[key][0])}  {key}"
    c = {k: tone(r) for k, r in row.items()}
    tip = 4 if "аморез" in rec["title"] else 0.8                         # у самореза острый конец
    for pts, fill in (([(0, d / 2), (length - tip, d / 2), (length, 0.3 if tip > 1 else d / 2 - 0.6),
                        (length, -0.3 if tip > 1 else 0.6 - d / 2), (length - tip, -d / 2), (0, -d / 2)], FILL),
                      ([(0, head_d / 2), (-head_h * 0.35, head_d / 2), (-head_h, head_d * 0.28),
                        (-head_h, -head_d * 0.28), (-head_h * 0.35, -head_d / 2), (0, -head_d / 2)], HUB)):
        px, py = [x + p[0] for p in pts], [y + p[1] for p in pts]
        s.ax.fill(px, py, color=fill, lw=0, zorder=2)
        s.line(px + px[:1], py + py[:1], zorder=3)
    for i in range(1, int((length - tip) / 1.8)):                        # витки
        s.line([x + 1.8 * i, x + 1.8 * i + 0.7], [y - d / 2, y + d / 2], w=0.12, zorder=3)
    s.dim_h(x, x + length, y - head_d / 2 - 9, tag("len"), c["len"], y - d / 2, y)
    s.dim_v(y - head_d / 2, y + head_d / 2, x - head_h - 4, "", c["head_d"], x - head_h * 0.35)
    s.text(x - head_h - 6, y + head_d / 2 + 6.5, tag("head_d", "Ø"), c["head_d"])
    s.text(x - head_h - 6, y + head_d / 2 + 3, tag("head_h"), c["head_h"])
    for q, way in ((x - head_h, 1), (x, -1)):                            # высота головки, стрелки снаружи
        s.line([q, q - way * 5], [y - head_d / 2 - 2.4] * 2, c["head_h"], 0.16, zorder=4)
        s.line([q, q], [y - head_d / 2 + (2.4 if way > 0 else -0.3), y - head_d / 2 - 3.2], c["head_h"], 0.16, zorder=4)
        s.arrow(q, y - head_d / 2 - 2.4, way, 0, c["head_h"])
    s.dim_v(y - d / 2, y + d / 2, x + length + 4, "", c["d"], x + length - tip)
    s.text(x + length + 5.5, y, tag("d", "Ø"), c["d"])
    s.text(x - head_h - 6, y - head_d / 2 - 14, f"{kind}: {rec['title'].split(' из ')[0].lower()}, {rec['spec']['count']} шт.", size=8)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    data = load()
    names = sys.argv[1:]
    if not names or any(f"servo.{n}" not in data for n in names):
        sys.exit(f"укажите сервы из списка: {', '.join(k[6:] for k in data if k.startswith('servo.'))}")
    plt.rcParams["font.family"] = "DejaVu Sans"
    for n in names:
        draw(n, data[f"servo.{n}"], {k.split("_", 1)[1]: r for k, r in data.items() if k.startswith(f"screw.{n}_")})
