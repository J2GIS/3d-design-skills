"""Миллиметровка на A4 для фото детали: по сетке видны масштаб и наклон камеры.

python grid.py лист.pdf "Двухплечая" "Крестовая"     одно или два поля с подписями

Поля тёмные, чтобы на них читались края светлой детали, сетка в них через 1, 5 и 10 мм. По углам полей метки, их координаты
известны точно. Принтер может растянуть лист по-разному вдоль и поперёк, поэтому отрезков для проверки два, по 100 мм.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))    # общий sheet.py

from matplotlib.patches import Circle, Wedge  # noqa: E402

from sheet import GREY, INK, Sheet, plt  # noqa: E402

FILL, LINES = "#566b7d", ((1, "#7d8f9e", 0.07), (5, "#a9b6c1", 0.12), (10, "#eef2f5", 0.2))
ZONE, TOP = (90, 60), 115                                         # размер поля и его низ на листе
LEFT = {1: (103.5,), 2: (32, 175)}                                # левый край полей


class Grid(Sheet):
    def zone(self, x, y, title):
        """Поле: сетка, сантиметры по краям, крест в середине и метки в углах, в 5 мм от краёв."""
        w, h = ZONE
        self.ax.fill([x, x + w, x + w, x], [y, y, y + h, y + h], color=FILL, lw=0, zorder=1)
        for step, color, width in LINES:
            for i in range(0, w + 1, step):
                self.line([x + i] * 2, [y, y + h], color, width, zorder=2 + step / 100)
            for i in range(0, h + 1, step):
                self.line([x, x + w], [y + i] * 2, color, width, zorder=2 + step / 100)
        for i in range(0, w + 1, 10):
            self.text(x + i, y - 2.4, str(i // 10), GREY, 7, "center")
        for i in range(0, h + 1, 10):
            self.text(x - 2.2, y + i, str(i // 10), GREY, 7, "center")
        for cx in (x + 5, x + w - 5):
            for cy in (y + 5, y + h - 5):
                self.target(cx, cy)
        self.text(x + w / 2, y + h - 5, title, "white", 11, "center", weight="bold", zorder=6,
                  bbox=dict(boxstyle="square,pad=0.3", fc=FILL, ec="none"))

    def target(self, x, y, r=3):
        """Метка: белый круг с двумя чёрными четвертями, середина видна до долей миллиметра."""
        self.ax.add_patch(Circle((x, y), r + 0.6, color="white", lw=0, zorder=4))
        for a in (0, 180):
            self.ax.add_patch(Wedge((x, y), r, a, a + 90, color="black", lw=0, zorder=5))

    def rule100(self, x0, y0, x1, y1):
        """Отрезок 100 мм для проверки печати, на концах засечки."""
        self.line([x0, x1], [y0, y1], INK, 0.2)
        dx, dy = (0, 2.5) if y0 == y1 else (2.5, 0)
        for x, y in ((x0, y0), (x1, y1)):
            self.line([x - dx, x + dx], [y - dy, y + dy], INK, 0.2)


def sheet(titles, heading="Миллиметровка для фото детали"):
    """Лист с одним или двумя полями. Низ листа, от 30 до 70 мм, свободен под контуры 1:1."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    s = Grid()
    s.text(12, 200, heading, size=15, weight="bold")
    s.text(12, 193, "Печатать в масштабе 100 %, без подгонки под страницу. Оба отрезка по 100 мм проверить штангенциркулем.", size=9.5)
    s.text(12, 187.5, "Деталь в середину поля, снимать строго сверху, издалека с зумом, без вспышки. Все четыре метки поля должны быть в кадре.",
           size=9.5)
    for x, title in zip(LEFT[len(titles)], titles):
        s.zone(x, TOP, title)
    s.rule100(98.5, 17, 198.5, 17)
    s.text(148.5, 20, "100 мм", INK, 9, "center")
    x = 148.5 if len(titles) == 2 else 60                             # отрезок поперёк листа, между полями
    s.rule100(x, 77, x, 177)
    s.text(x - 2.5, 127, "100 мм", INK, 9, "center", rotation=90)
    return s


def save(s, path, title="Миллиметровка для фото детали"):
    s.fig.savefig(path, metadata={"Title": title, "CreationDate": None})
    print("записан", path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if not 2 <= len(sys.argv) <= 4 or not sys.argv[1].endswith(".pdf"):
        sys.exit(__doc__)
    save(sheet(sys.argv[2:] or [""]), sys.argv[1])
