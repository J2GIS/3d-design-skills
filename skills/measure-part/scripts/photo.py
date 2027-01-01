"""Размеры с фото детали на миллиметровке из grid.py: разворачивает снимок в вид строго сверху на нужной высоте над листом.

python photo.py фото.jpg "650,497 1584,496 601,1096 1661,1095" --z 4.2

После имени фото стоят места четырёх меток поля на глаз, в пикселях: верхняя левая, верхняя правая, нижняя левая, нижняя правая.
Точные места скрипт найдёт сам. Фото с одного телефона лучше давать вместе, каждое со своими метками: так точнее находится
фокус. Рядом с фото появится фото_top.png, 40 пикселей на миллиметр, левый нижний угол поля это 0, 0.

Деталь выше листа, поэтому ближе к камере и кажется крупнее. --z это высота грани, которую меряют: верх плеч качалки, лежащей на
втулке, стоит на 4,2 мм. Из своего скрипта удобнее класс Photos: top() разворачивает, trace() кладёт на разворот контур детали.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares, minimize

from grid import ZONE

K = 40                                                            # пикселей разворота на миллиметр
W, H = ZONE
MARKS = np.array([(5, H - 5), (W - 5, H - 5), (5, 5), (W - 5, 5)], float)
NODES = [(x, y) for x in range(10, W, 10) for y in range(10, H, 10)]


def centre(gray, guess, offsets, reach=8.0):
    """Середина метки или перекрестия сетки: узор точечно-симметричен, яркость в c+d и c-d должна совпасть."""
    def cost(c):
        a, b = (map_coordinates(gray, [c[1] + s * offsets[:, 1], c[0] + s * offsets[:, 0]], order=1, mode="nearest") for s in (1, -1))
        return ((a - b) ** 2).mean() / (a.var() + b.var() + 1e-9) + max(np.hypot(*(c - guess)) - reach, 0) ** 2
    start = min((guess + (i, j) for i in range(-6, 7, 2) for j in range(-6, 7, 2)), key=cost)
    got = minimize(cost, start, method="Nelder-Mead", options=dict(xatol=.01, fatol=1e-7))
    return got.x, got.fun


def homography(a, b):
    rows = []
    for (x, y), (u, v) in zip(a, b):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    return np.linalg.svd(np.array(rows))[2][-1].reshape(3, 3)


def through(h, points):
    q = np.c_[np.atleast_2d(points), np.ones(len(np.atleast_2d(points)))] @ h.T
    return q[:, :2] / q[:, 2:]


def turn(v):
    """Матрица поворота из вектора: направление это ось, длина это угол."""
    t = np.linalg.norm(v)
    if t < 1e-12:
        return np.eye(3)
    x, y, z = v / t
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k


class Photos:
    """Одно или несколько фото с одной камеры. marks: имя файла -> четыре точки на глаз."""

    def __init__(self, marks):
        self.names = list(marks)
        self.image = {n: np.asarray(Image.open(n).convert("RGB")).astype(float) for n in self.names}
        self.points = {n: self.find(n, np.array(marks[n], float)) for n in self.names}
        for _ in range(3):                                        # точки под деталью и не в фокусе отсеиваются
            left = self.fit()
            for n, e in zip(self.names, left):
                keep = np.hypot(*e.T) < 1.2
                self.points[n] = tuple(p[keep] for p in self.points[n])
        self.error = float(np.sqrt(np.mean(np.concatenate([e.ravel() for e in self.fit()]) ** 2)))

    def find(self, n, guess):
        gray = gaussian_filter(self.image[n].mean(axis=2), .8)
        scale = np.linalg.norm(guess[1] - guess[0]) / (W - 10)    # пикселей фото на миллиметр, примерно
        r = 2 * scale
        disc = np.array([(i, j) for i in np.arange(-r, r, r / 12) for j in np.arange(-r, r, r / 12) if i * i + j * j < r * r])
        found = [centre(gray, g, disc) for g in guess]
        if max(f for _, f in found) > .15:
            sys.exit(f"{n}: метки не найдены, проверь их порядок и места")
        sheet, pixels = list(MARKS), [c for c, _ in found]
        h = homography(MARKS, pixels)
        cross = np.array([(i, j) for i in np.arange(-3.6, 3.7, .3) for j in np.arange(-3.6, 3.7, .3)])
        for node in NODES:
            c = through(h, node)[0]
            got, cost = centre(gray, c, through(h, cross + node) - c)
            if cost < .15 and np.linalg.norm(got - c) < 7:
                sheet.append(np.array(node, float))
                pixels.append(got)
        return np.array(sheet), np.array(pixels)

    def start(self, n, f):
        """Положение камеры на глаз: из гомографии при фокусе f."""
        rows, cols = self.image[n].shape[:2]
        a = np.array([[1 / f, 0, -cols / 2 / f], [0, 1 / f, -rows / 2 / f], [0, 0, 1]]) @ homography(*self.points[n])
        a /= np.linalg.norm(a[:, :2], axis=0).mean() * np.sign(a[2, 2])
        u, _, v = np.linalg.svd(np.c_[a[:, 0], a[:, 1], np.cross(a[:, 0], a[:, 1])])
        r = u @ v
        t = np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1))
        return np.r_[np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]]) * t / (2 * np.sin(t)), a[:, 2]]

    def fit(self):
        """Фокус и дисторсия общие, положение у каждого фото своё, ещё одно число это растяжение листа принтером поперёк."""
        f0 = .75 * max(self.image[self.names[0]].shape[:2])
        first = np.r_[f0, 0, 1, np.concatenate([self.start(n, f0) for n in self.names])]

        def errors(p):
            self.lens, self.stretch = p[:2], p[2]
            self.pose = {n: p[3 + 6 * i:9 + 6 * i] for i, n in enumerate(self.names)}
            return [self.pixel(n, self.points[n][0] * (1, self.stretch), 0) - self.points[n][1] for n in self.names]
        best = least_squares(lambda p: np.concatenate([e.ravel() for e in errors(p)]), first, loss="soft_l1", f_scale=.7,
                             x_scale=np.r_[1000, .1, .01, np.tile([.1, .1, .1, 10, 10, 100], len(self.names))])
        return errors(best.x)

    def pixel(self, n, points, z):
        """Куда на фото попадает точка над листом на высоте z. Миллиметры вдоль и поперёк одинаковы, даже если лист растянут."""
        p = np.atleast_2d(points)
        q = np.c_[p, np.full(len(p), float(z))] @ turn(self.pose[n][:3]).T + self.pose[n][3:]
        a = q[:, :2] / q[:, 2:]
        rows, cols = self.image[n].shape[:2]
        return np.array([cols / 2, rows / 2]) + self.lens[0] * a * (1 + self.lens[1] * (a ** 2).sum(1, keepdims=True))

    def eye(self, n):
        """Где стояла камера: x, y на листе и высота над ним, мм."""
        x, y, z = -turn(self.pose[n][:3]).T @ self.pose[n][3:]
        return np.array([x, y, abs(z)])

    def side(self, n):
        """+1 или -1: в какую сторону от листа камера, знак высоты в pixel()."""
        return np.sign((-turn(self.pose[n][:3]).T @ self.pose[n][3:])[2])

    def top(self, n, z=0.0, box=(0, W, 0, H)):
        """Вид строго сверху на плоскость высотой z, в пределах box: x от и до, y от и до."""
        x0, x1, y0, y1 = box
        x, y = np.meshgrid(np.arange(x0, x1, 1 / K), np.arange(y1, y0, -1 / K))
        uv = self.pixel(n, np.c_[x.ravel(), y.ravel()], z * self.side(n))
        rgb = [map_coordinates(self.image[n][:, :, c], [uv[:, 1], uv[:, 0]], order=3, mode="nearest").reshape(x.shape) for c in range(3)]
        return Image.fromarray(np.stack(rgb, -1).clip(0, 255).astype("uint8"))

    def trace(self, n, points, z, plane, box=(0, W, 0, H)):
        """Пиксели разворота top(plane) для точек, лежащих на высоте z: так рисуют контур поверх фото."""
        e = self.eye(n)
        q = e[:2] + (np.atleast_2d(points) - e[:2]) * (e[2] - plane) / (e[2] - z)
        return [((x - box[0]) * K, (box[3] - y) * K) for x, y in q]


def main(args):
    z = 0.0
    if "--z" in args:
        i = args.index("--z")
        z = float(args[i + 1])
        del args[i:i + 2]
    if not args or len(args) % 2:
        sys.exit(__doc__)
    marks = {n: [tuple(map(float, p.split(","))) for p in spots.split()] for n, spots in zip(args[::2], args[1::2])}
    photos = Photos(marks)
    print(f"невязка {photos.error:.2f} пикселя, лист растянут поперёк в {photos.stretch:.3f} раза относительно длины")
    for n in photos.names:
        x, y, height = photos.eye(n)
        lean = np.degrees(np.arctan2(np.hypot(x - W / 2, y - H / 2), height))
        out = Path(n).with_name(f"{Path(n).stem}_top.png")
        photos.top(n, z).save(out)
        print(f"{out}: вид на высоте {z:g} мм. Камера в {height:.0f} мм над листом, на середину поля смотрит под {lean:.0f}° от отвеса")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
