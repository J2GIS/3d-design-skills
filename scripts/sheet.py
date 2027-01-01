"""Чертёж на листе A4: линии, подписи и размеры. Общий для всех скилов, нужен matplotlib."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK, BLUE, ORANGE, FILL, GREY = "#111111", "#1f5fd0", "#c2570c", "#e9e9e6", "#8a8a8a"
HUB = "#d9d9d5"
TONES = [(INK, ("замер", "паспорт", "чертёж")), (BLUE, ("снимок", "масштаб", "фото")), (ORANGE, ("аналог", "типовое"))]
W, H = 297, 210                     # лист A4, мм


def num(x, digits=2):
    return f"{round(x + 1e-9, digits):g}".replace(".", ",")


def tone(row):
    if row[3] == "снимок" and row[2] - row[1] > 0.6:                     # грубая оценка, а не размер
        return ORANGE
    return next(c for c, kinds in TONES if row[3] in kinds)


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
