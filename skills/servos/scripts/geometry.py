"""Форма качалок в плане: плечи, скругления и отверстия. Общая для чертежа (horns.py) и моделей (model.py)."""
import sys
from math import cos, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent                              # skills/servos
sys.path.insert(0, str(ROOT.parent.parent / "scripts"))                    # здесь sizes.py, он общий для всех скилов


class Arm:
    """Плечо: направление, вылет от оси, ширина у втулки и у кончика, отверстия и их диаметр."""

    def __init__(self, angle, tip, w_hub, w_tip, r_hub, hole1, step, count, d):
        self.angle, self.tip, self.w_hub, self.w_tip, self.r_hub = angle, tip, w_hub, w_tip, r_hub
        self.holes = [hole1 + i * step for i in range(count)]
        self.d = [d] * count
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
        return [Arm(0, h["len"] - r, h["w_hub"], h["w_tip"], r, h["hole1_r"], h["hole_step"], h["holes"], h["hole_d"])]
    if kind == "double":
        holes = [h.get(k, 0) for k in ("hole1_r", "hole_step", "holes", "hole_d")]       # у ES08MA вместо отверстий прорезь
        return [Arm(a, h["len"] / 2, h["w_hub"], h["w_tip"], r, *holes) for a in (0, 180)]
    side = [Arm(a, h["side_len"] / 2, h["side_w"], h["side_w"], r, h["side_hole1_r"], h["side_hole_step"],
                h["side_holes"], h.get("side_hole_d", h["hole_d"])) for a in (90, 270)]
    return [Arm(0, h["short_r"], h["short_w_hub"], h["w_tip"], r, h["short_hole1_r"], h["hole_step"],
                h["short_holes"], h["hole_d"]),
            Arm(180, h["long_r"], h["long_w_hub"], h["w_tip"], r, h["long_hole1_r"], h["hole_step"],
                h["long_holes"], h["hole_d"]), *side]
