"""Бланк для замеров: чертёж, где у каждого размера имя, а стрелки стоят там, куда ставить губки штангенциркуля.

Список размеров лежит в toml, образец ../example/sg90_horns.toml. По нему же form.py делает форму, поэтому имена на чертеже,
в форме и в ответе одни и те же. Саму деталь рисует свой короткий скрипт, образец ../example/sg90_horns.py.

Пока в toml нет таблицы values, на чертеже стоят одни имена. Когда она появилась, рядом встают числа, и тот же скрипт рисует
уточнённый чертёж. Размеры из таблицы doubt, которые спорят с другими, становятся оранжевыми.
"""
import sys
import tomllib
from pathlib import Path
from textwrap import wrap

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))    # общий sheet.py

from sheet import BLUE, GREY, INK, ORANGE, Sheet, num, plt  # noqa: E402

NAME, HINT = 13, 10                                               # кегль имён и подписей под ними


def load(path):
    """Список размеров: title и части, у каждой name, sizes, later, values, doubt и photo, размеры с фото."""
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    for part in data["part"]:
        for table in ("sizes", "later", "values", "doubt", "photo"):
            part.setdefault(table, {})
        known = part["sizes"].keys() | part["later"].keys()
        if stray := (part["values"].keys() | part["doubt"].keys()) - known:
            sys.exit(f"{part['name']}: нет таких размеров: {', '.join(sorted(stray))}")
    return data


class Blank(Sheet):
    """Лист A4 в миллиметрах бумаги. Перед размерами части её выбирают через use()."""

    def __init__(self, data):
        super().__init__()
        plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
        self.data, self.part = data, data["part"][0]
        self.measured = any(part["values"] for part in data["part"])

    def use(self, name):
        self.part = next(part for part in self.data["part"] if part["name"] == name)

    def color(self, name):
        return ORANGE if name in self.part["doubt"] else BLUE

    def name(self, x, y, name, ha="center", va="center", hint=None, **kw):
        """Имя размера, а если он уже измерен, то число и имя. Под ним мелко, куда ставить губки."""
        value = self.part["values"].get(name)
        self.text(x, y, name if value is None else f"{num(value)}  {name}", self.color(name), NAME, ha, va, weight="bold",
                  zorder=6, **kw)
        if hint:
            self.text(x, y - 4.9, hint, GREY, HINT, ha, va, zorder=6)

    def rule(self, x, y, name):
        self.line(x, y, self.color(name), 0.2, zorder=4)

    def span_h(self, x0, x1, y, name, y0=None, text=True):
        """Размер по горизонтали на высоте y, выноски от y0. Без y0 линия лежит прямо на детали."""
        if y0 is not None:
            for x in (x0, x1):
                self.rule([x, x], [y0, y + (1.4 if y > y0 else -1.4)], name)
        self.rule([x0, x1], [y, y], name)
        self.arrow(x0, y, -1, 0, self.color(name))
        self.arrow(x1, y, 1, 0, self.color(name))
        if text:
            self.name((x0 + x1) / 2, y + 3.4, name)

    def span_v(self, y0, y1, x, name, x0, x1=None, side=1):
        """Размер по вертикали на x, выноски от x0 и x1. Имя стоит вдоль линии справа, при side=-1 слева."""
        for y, start in ((y0, x0), (y1, x0 if x1 is None else x1)):
            self.rule([start, x + (1.4 if x > start else -1.4)], [y, y], name)
        self.rule([x, x], [y0, y1], name)
        self.arrow(x, y0, 0, -1, self.color(name))
        self.arrow(x, y1, 0, 1, self.color(name))
        self.name(x + side * 4.8, (y0 + y1) / 2, name, rotation=90)

    def jaws_v(self, x, y0, y1, name, tail=8):
        """Узкое место по вертикали: стрелки снаружи, как губки. Имя ставится отдельно."""
        for y, way in ((y0, 1), (y1, -1)):
            self.rule([x, x], [y, y - way * tail], name)
            self.arrow(x, y, 0, way, self.color(name))

    def jaws_h(self, x0, x1, y, name, tail=8):
        """То же по горизонтали."""
        for x, way in ((x0, 1), (x1, -1)):
            self.rule([x, x - way * tail], [y, y], name)
            self.arrow(x, y, way, 0, self.color(name))

    def notes(self, x, y, lines, width=60):
        """Мелкие пояснения под рисунком, длинные строки переносятся. Если есть спорные размеры, вместо пояснений они."""
        doubt = [f"{part['name']}, {name}: {why}" for part in self.data["part"] for name, why in part["doubt"].items()]
        for line in [part for text in doubt or lines for part in wrap(text, width)]:
            self.text(x, y, line, ORANGE if doubt else GREY, 9.5)
            y -= 5

    def heading(self, note):
        """Заголовок листа и строка под ним."""
        self.text(12, 199, self.data["title"] + (": замеры" if self.measured else ": что измерить"), size=18, weight="bold")
        self.text(12, 191, note, GREY, 10.5)

    def table(self, x, y, step=7.7, width=60):
        """Те же имена списком, по столбцу на часть, рядом клетка под число."""
        for i, part in enumerate(self.data["part"]):
            self.use(part["name"])
            left = x + width * i
            self.text(left, y, part["name"], size=12, weight="bold")
            for j, name in enumerate([*part["sizes"], *part["later"]]):
                row, a, b = y - 8.5 - step * j, left + width - 25, left + width - 8
                self.text(left, row, name, self.color(name), 11, weight="bold")
                self.line([a, b, b, a, a], [row - 3.2, row - 3.2, row + 3.2, row + 3.2, row - 3.2], GREY, 0.15)
                if name in part["values"]:
                    self.text((a + b) / 2, row, num(part["values"][name]), INK, 11, "center")

    def save(self, stem, dpi=200):
        """Пишет stem.png для показа и stem.pdf для печати."""
        stem = Path(stem)
        self.fig.savefig(stem.with_suffix(".png"), dpi=dpi)
        self.fig.savefig(stem.with_suffix(".pdf"), metadata={"Title": self.data["title"], "CreationDate": None})
        plt.close(self.fig)
        print("записаны", stem.with_suffix(".png"), "и .pdf")
