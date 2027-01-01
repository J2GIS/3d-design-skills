"""Образец: бланк для белых качалок SG90, двухплечей и крестовой, и он же с числами.

python sg90_horns.py     пишет рядом sg90_horns_blank (одни имена) и sg90_horns (с ответом из sg90_horns.toml)

Здесь только форма детали и места, куда ставить губки, остальное делает ../scripts/blank.py. Пока качалку никто не мерил, форма
и пропорции взяты у похожей чёрной MG90D, а с ответом чертёж строится уже по нему.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scripts"), str(HERE.parents[1] / "servos/scripts")]

from blank import GREY, HINT, INK, Blank, load  # noqa: E402
from horns import FILL, HUB, HornSheet  # noqa: E402
from sizes import load as base  # noqa: E402

K = 4                                                             # масштаб вида сверху, у вида сбоку 5
CLOSE, BEFORE = 2.2, 0.5                                          # где стоят губки: упёршись в воротник и до начала скругления
LOW = dict(t=1.4, hub_h=4.4, ring_d=7.4, ring_h=0.6, rib_l=9.7, rib_flat_l=9.7, rib_side_w=0.7, rib_mid_w=0.5, above_tower=4.8,
           screw_d=2.5, recess_d=4.6)                             # до замера


def line(tip, circle, near, far):
    """Ширины плеча у края круга и у начала скругления по двум замерам: мерили чуть в стороне от этих мест."""
    w = far
    for _ in range(40):
        slope = (near - far) / (tip - w / 2 - BEFORE - CLOSE)
        w = far - slope * BEFORE
    return near - slope * (circle / 2 - CLOSE), w


def shapes(data):
    """Размеры для рисунка: из ответа, а без него от чёрной качалки."""
    black = {kind: {k: row[0] for k, row in base()[f"horn.mg90d_{kind}"].items() if isinstance(row, list)}
             for kind in ("double", "cross")}
    two, four = (part["values"] for part in data["part"])
    if not two:                                                   # первое отверстие чёрной попало бы на ребро, его нет
        for kind, arm in (("double", ""), ("cross", "long_"), ("cross", "short_")):
            black[kind][f"{arm}hole1_r"] += black[kind]["hole_step"]
            black[kind][f"{arm}holes"] -= 1
        return black["double"] | LOW, black["cross"] | LOW
    hub_h = two["hub_h + ring_h"] - two["ring_h"]
    near, far = line(two["len"] / 2, two["ring_d"], two["w_hub"], two["w_tip"])
    tower = two["above_tower"] if "above_tower" not in data["part"][0]["doubt"] else hub_h + 0.3
    first = LOW | two | dict(w_hub=near, w_tip=far, hub_h=hub_h, above_tower=tower) | data["part"][0]["photo"]
    near, far = line(four["len"] / 2, four["ring_d"], four["long_w_hub"], four["w_tip"])
    seen = data["part"][1]["photo"]
    second = LOW | four | seen | dict(long_r=four["len"] / 2, short_r=four["len"] / 2, long_w_hub=near, short_w_hub=near, w_tip=far,
                                      long_hole1_r=seen["hole1_r"], short_hole1_r=seen["hole1_r"], long_holes=seen["holes"],
                                      short_holes=seen["holes"])
    return black["double"] | first, black["cross"] | second


def half(arm, r):
    """Половина ширины плеча на расстоянии r от оси."""
    return (arm.w_tip + (arm.w_hub - arm.w_tip) * max(arm.round_r - r, 0) / (arm.round_r - arm.r_hub)) / 2


def places(arm):
    """Куда ставить губки на плече: вплотную к втулке и перед скруглением."""
    return CLOSE, arm.round_r - BEFORE


def top(s, cx, y, kind, h):
    """Качалка сверху: в середине воротник, от него вдоль длинных плеч рёбра, два по краям и одно посередине."""
    arms = HornSheet.horn(s, cx, y, K, kind, h | dict(hub_d=h["ring_d"]))
    r, a, w, mid = h["ring_d"] / 2, h["rib_l"] / 2, h["rib_side_w"], h["rib_mid_w"] / 2
    for arm, side in zip(arms, (1, -1)):                                      # за контур плеча рёбра не выходят
        x = r
        for _ in range(20):                                                   # где внутренний край ребра выходит из воротника
            x = (r * r - (half(arm, x) - w) ** 2) ** 0.5
        start = (r * r - mid * mid) ** 0.5
        for pts in ([(x, half(arm, x) - w), (a, half(arm, a) - w), (a, half(arm, a))], [(x, w - half(arm, x)), (a, w - half(arm, a)), (a, -half(arm, a))],
                    [(start, mid), (a, mid), (a, -mid), (start, -mid)]):
            s.line([cx + side * K * q for q, _ in pts], [y + K * v for _, v in pts], INK, 0.25, zorder=4)
    return arms


def double(s, x, y, h):
    s.use("Двухплечая")
    end = K * h["len"] / 2
    cx = x + end
    arm = top(s, cx, y, "double", h)[0]
    s.text(x, y + 36, "Двухплечая", size=14, weight="bold")
    s.span_h(x, x + 2 * end, y + 22, "len", y)
    for r, sign, name, hint in zip(places(arm), (-1, 1), ("w_hub", "w_tip"), ("вплотную к втулке", "перед скруглением")):
        at, w = cx + sign * K * r, K * half(arm, r)
        s.jaws_v(at, y - w, y + w, name)
        s.name(at, y - w - 11.5, name, hint=hint)
    at, edge = cx - K * (h["rib_l"] / 2 - 0.5), K * (half(arm, h["rib_l"] / 2) - h["rib_side_w"] / 2)
    for name, start, end, text in (("rib_side_w", edge, 15.5, 17.5), ("rib_mid_w", 0, -15.5, -17.5)):
        s.rule([at, at - 6], [y + start, y + end], name)
        s.name(at - 7, y + text, name, "right")
    q = K * h["ring_d"] / 2 * 0.7071
    s.rule([cx + q, cx + q + 7], [y + q, y + q + 6.5], "ring_d")
    s.name(cx + q + 8, y + q + 7, "ring_d", "left")


def cross(s, x, y, h):
    s.use("Крестовая")
    cx, end = x + K * h["long_r"], K * h["side_len"] / 2
    right = cx + K * h["short_r"]
    short, long, *_ = top(s, cx, y, "cross", h)
    s.text(x, y + 38, "Крестовая", size=14, weight="bold")
    s.span_h(x, right, y - end - 11, "len", y)
    s.span_v(y - end, y + end, right + 5, "side_len", cx)
    for arm, sign, name, ha in ((long, -1, "long_w_hub", "right"), (short, 1, "short_w_hub", "left")):
        r = places(arm)[0]
        at, w = cx + sign * K * r, K * half(arm, r)
        s.jaws_v(at, y - w, y + w, name)
        s.name(at + sign * 2, y - w - 5.5, name, ha, hint="вплотную к втулке")
    r = places(long)[1]
    at, w = cx - K * r, K * half(long, r)
    s.jaws_v(at, y - w, y + w, "w_tip")
    s.name(at - 8, y + w + 16.5, "w_tip", "left", hint="перед скруглением")
    at, w = y + K * 5.9, K * h["side_w"] / 2
    s.jaws_h(cx - w, cx + w, at, "side_w")
    s.name(cx + w + 10, at, "side_w", "left")


def side(s, x, y, h, tower_d, k=5):
    """Середина двухплечей сбоку: верх плеч на высоте y, плечи обрезаны, под втулкой башенка сервы."""
    s.use("Двухплечая")
    cx, r, ring, rib, flat, reach = x + 57, *(k * h[n] / 2 for n in ("hub_d", "ring_d", "rib_l", "rib_flat_l")), 41
    low, bottom, crown, tower = (y + k * z for z in (-h["t"], -h["hub_h"], h["ring_h"], -h["above_tower"]))
    x0, x1, mid = cx - reach, cx + reach, (y + low) / 2
    s.ax.fill([cx - rib, cx + rib, cx + flat, cx - flat], [y, y, crown, crown], color=FILL, lw=0, zorder=2)
    for xa, xb, ya, yb, fill in ((x0, x1, low, y, FILL), (cx - r, cx + r, bottom, low, HUB), (cx - ring, cx + ring, y, crown, HUB)):
        s.ax.fill([xa, xb, xb, xa], [ya, ya, yb, yb], color=fill, lw=0, zorder=2)
    s.line([x0, x1], [y, y], zorder=3)
    s.line([x0, cx - r, cx - r, cx + r, cx + r, x1], [low, low, bottom, bottom, low, low], zorder=3)
    s.line([cx - rib, cx - flat, cx + flat, cx + rib], [y, crown, crown, y], zorder=3)
    for at in (x0, x1):                                                       # линии обрыва
        s.line([at, at, at - 1.1, at + 1.1, at, at], [y + 1.4, mid + 1.3, mid + 0.5, mid - 0.5, mid - 1.3, low - 1.4], w=0.18, zorder=3)
    t = k * tower_d / 2
    s.line([cx - t, cx - t, cx + t, cx + t], [tower - 9, tower, tower, tower - 9], GREY, 0.25, zorder=3)
    s.text(cx, tower - 5, "башенка сервы", GREY, HINT, "center")
    s.text(x, y + 26, "Вид сбоку", size=14, weight="bold")

    s.span_h(cx - r, cx + r, bottom + 3.2, "hub_d")
    s.span_v(bottom, crown, x0 - 6, "hub_h + ring_h", cx - r, cx - rib, side=-1)
    s.span_h(cx - rib, cx + rib, crown + 6, "rib_l", y)
    at = cx + rib + 4
    s.rule([cx + flat, at + 1.4], [crown, crown], "ring_h")
    s.jaws_v(at, y, crown, "ring_h", 7)
    s.name(at + 5, crown + 11.5, "ring_h")
    s.jaws_v(cx + 36, low, y, "t", 7)
    s.name(cx + 34, low - 5, "t", "right")
    s.span_v(tower, y, x1 + 7, "above_tower", cx + t, x1)
    s.notes(x, tower - 14, ["hub_d: самое широкое место втулки под плечами.", "above_tower: качалка надета на серву до упора."])


def draw(data, stem):
    two, four = shapes(data)
    s = Blank(data)
    s.heading("Миллиметры, вид сверху со стороны винта. " + (
        "Контур сверен с фото, отверстия сняты с него же." if s.measured else "Форма снята с фото продавца, твоя может отличаться."))
    double(s, 14, 145, two)
    cross(s, 14, 57, four)
    side(s, 173, 155, two, base()["servo.sg90"]["tower_d"][0])
    if s.measured:
        s.text(14, 106, "Отверстия с фото: на плечах первое в 6 мм от оси, дальше через 2,5; на поперечном отрезке первое в 5.", GREY, 9)
    s.table(173, 100, 7)
    s.save(stem, dpi=150)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = Path(sys.argv[1]) if sys.argv[1:] else HERE
    answered = load(HERE / "sg90_horns.toml")
    draw(answered, out / "sg90_horns")
    for part in answered["part"]:                                             # тот же лист до замера
        part["values"], part["doubt"] = {}, {}
    draw(answered, out / "sg90_horns_blank")
