"""Таблицы размеров в README.md и README.ru.md: числа, границы и источники берутся из sizes.toml.

python readme.py     переписать таблицы в обоих README

Таблица стоит между строками <!-- sizes: имя --> и <!-- /sizes -->, руками её не правят. Остальной текст скрипт не
трогает. Если размеры поменялись, а таблицы нет, об этом скажет sizes.py.
"""
import re
import sys
from pathlib import Path

from sizes import load

ROOT = Path(__file__).resolve().parent.parent
EN, RU = 0, 1
NBSP = "&nbsp;"
READMES = {EN: "README.md", RU: "README.ru.md"}
MARKS = {"замер": "caliper", "снимок": "own photo", "паспорт": "datasheet", "чертёж": "drawing", "масштаб": "scaled",
         "фото": "photo", "аналог": "similar", "типовое": "typical"}

# Строка таблицы: имена в sizes.toml, подпись по-английски, подпись по-русски. Несколько имён стоят в клетке через черту.
SERVO = [
    ("body_l", "Body length", "Длина корпуса"),
    ("body_w", "Body width", "Ширина корпуса"),
    ("body_top", "Height of the rectangular part", "Верх прямоугольной части"),
    ("tower_top", "Height to the top of the tower", "Верх башенки вала"),
    ("spline_top", "Height to the top of the shaft", "Верх вала"),
    ("cable_z", "Height of the wire exit", "Середина провода на выходе"),
    ("tab_bottom", "Height of the tab underside", "Низ ушей"),
    ("tab_t", "Tab thickness", "Толщина ушей"),
    ("tab_l", "Length over the tabs", "Размах ушей"),
    ("hole_pitch", "Between the tab holes", "Между отверстиями в ушах"),
    ("hole_d", "Tab holes, Ø", "Отверстия в ушах, Ø"),
    ("shaft_off", "Shaft axis from the end of the body", "Ось вала от торца корпуса"),
    ("tower_d", "Tower, Ø", "Башенка вала, Ø"),
    ("spline_d", "Shaft over the splines, Ø", "Вал по шлицам, Ø"),
]
TEETH = {"mg90d": ("counted on a photo", "сосчитано на снимке"),          # само число лежит в spec, там у него нет метки
         "mg90s": ("sources disagree", "источники расходятся"),
         "sg90": ("on most, check your horn", "у большинства, проверить по качалке"),
         "es08ma": ("datasheet", "паспорт")}
SCREW = [
    ("d", "Thread, Ø", "Резьба, Ø"),
    ("len", "Length under the head", "Длина под головкой"),
    ("head_d", "Head, Ø", "Головка, Ø"),
    ("head_h", "Head height", "Высота головки"),
]
HORN = [
    ("len", "Length, end to end", "Длина целиком"),
    ("long_r short_r", "Axis to the tip, long / opposite arm", "От оси до кончика, длинное плечо / напротив"),
    ("hub_d", "Hub, Ø", "Втулка, Ø"),
    ("w_hub", "Arm width at the hub", "Ширина плеча у втулки"),
    ("w_tip", "Arm width at the tip", "Ширина плеча у кончика"),
    ("t", "Arm thickness", "Толщина плеча"),
    ("hole1_r", "Axis to the first hole", "От оси до первого отверстия"),
    ("hole_step", "Between the holes", "Шаг отверстий"),
    ("holes", "Holes in an arm", "Отверстий на плече"),
    ("hole_d", "Holes, Ø", "Отверстия, Ø"),
    ("slot_w slot_r0 slot_r1", "Slot instead of holes: width / start / end from the axis",
     "Прорезь вместо отверстий: ширина / начало / конец от оси"),
    ("side_len", "Short bar, end to end", "Короткий отрезок целиком"),
    ("side_w", "Short bar width", "Ширина короткого отрезка"),
    ("side_hole1_r side_hole_step side_holes", "Short bar holes: first / spacing / per side",
     "Отверстия короткого отрезка: первое / шаг / с каждой стороны"),
    ("hub_h", "Arm top to the hub bottom", "От верха плеч до низа втулки"),
    ("ring_d ring_h", "Collar on top: Ø / height", "Воротник сверху: Ø / высота"),
    ("rib_l rib_side_w rib_mid_w", "Ribs on top along the arms: length / side width / middle width",
     "Рёбра сверху вдоль плеч: длина / ширина боковых / среднего"),
    ("above_tower", "Arm top above the servo tower", "Верх плеч над башенкой сервы"),
    ("screw_d recess_d", "Shaft screw hole / head recess, Ø", "Отверстие под винт вала / выемка под головку, Ø"),
]
CROSS = {"w_hub": "long_w_hub short_w_hub", "hole1_r": "long_hole1_r short_hole1_r", "holes": "long_holes short_holes"}
KIT = [
    ("camera w", "Camera width, over the side holes", "Камера, ширина между боковыми отверстиями"),
    ("camera h", "Camera height", "Камера, высота"),
    ("camera d", "Camera depth, connector to lens", "Камера, глубина от разъёма до объектива"),
    ("camera hole_from_rear", "Camera side holes, from the rear", "Боковые отверстия камеры от задней точки"),
    ("camera hole_d", "Camera side holes, Ø, looks like an M2 thread", "Боковые отверстия камеры, Ø, похоже на резьбу M2"),
    ("camera hole_depth", "Camera side holes, depth", "Боковые отверстия камеры, глубина"),
    ("camera lens_d", "Lens, Ø", "Объектив, Ø"),
    ("vtx side", "VTX, side of the square", "Передатчик, сторона квадрата"),
    ("vtx t", "VTX thickness", "Передатчик, толщина"),
    ("vtx hole_pitch", "VTX mounting holes, square pattern for M2", "Крепление передатчика, квадрат под M2"),
    ("vtx coax_z", "Coax exit above the VTX bottom", "Выход коаксиала от дна передатчика"),
    ("vtx usb_z", "USB port above the VTX bottom", "Разъём USB от дна передатчика"),
    ("vtx link_y", "Bind button (Link) from the antenna side", "Кнопка привязки Link от грани с антенной"),
    ("vtx link_z", "Bind button (Link) above the VTX bottom", "Кнопка привязки Link от дна передатчика"),
    ("screw d", "Stock mounting screw, thread Ø", "Штатный винт крепления, резьба Ø"),
    ("screw len", "Stock mounting screw, length under the head", "Штатный винт крепления, длина под головкой"),
    ("screw head_d", "Stock mounting screw, head Ø", "Штатный винт крепления, головка Ø"),
    ("coax free_l", "Coax between the connectors", "Коаксиал снаружи разъёмов"),
    ("coax d", "Coax, Ø", "Коаксиал, Ø"),
    ("antenna len", "Antenna tube length", "Антенна, длина трубки"),
    ("antenna d", "Antenna tube, Ø", "Антенна, трубка Ø"),
    ("antenna cable_l", "Antenna cable, plug to tube", "Антенна, кабель от вилки до трубки"),
]


def num(x, lang):
    return str(x) if lang == EN else str(x).replace(".", ",")


def overall(rec, names, lang):
    """Габариты одной строкой, 22.8 × 12.2 × 28.5."""
    return f"{NBSP}×{NBSP}".join(num(rec[n][0], lang) for n in names.split())


def split(rows, lang):
    """Значения, границы и источники. Жирным то, что измерено штангенциркулем."""
    slash = f"{NBSP}/{NBSP}"
    values = slash.join(f"**{num(r[0], lang)}**" if r[3] == "замер" else num(r[0], lang) for r in rows)
    limits = slash.join(num(r[1], lang) + (f"–{num(r[2], lang)}" if r[2] != r[1] else "") for r in rows)
    marks = slash.join(dict.fromkeys(r[3] if lang == RU else MARKS[r[3]] for r in rows))
    return values, limits, marks.replace(" ", NBSP)


def cell(rec, names, lang):
    """Клетка: значение, под ним мелко границы и источник. Переносится она, только если значений несколько."""
    rows = [rec[n] for n in names.split() if n in rec]
    if not rows:
        return "–"
    values, limits, marks = split(rows, lang)
    return f"{values}<br><sub>{limits},{' ' if len(rows) > 1 else NBSP}{marks}</sub>"


def table(head, body):
    return "\n".join(f"| {' | '.join(row)} |" for row in [head, ["---"] * len(head), *body])


def title(names, words, lang):
    return f"{words[lang]} {' '.join(f'`{n}`' for n in names.split())}"


def model(path, lang):
    """Ссылки на модель: STEP и STL."""
    folder, name = path.rsplit("/", 1)
    view = ("3D view", "в 3D")[lang].replace(" ", NBSP)
    return f"[STEP]({folder}/step/{name}.step){NBSP}·{NBSP}[{view}]({folder}/stl/{name}.stl)"


def servos(data, lang):
    names = ["mg90d", "mg90s", "sg90", "es08ma"]
    body = [[("Body, length × width × height", "Корпус, длина × ширина × высота")[lang],
             *(overall(data[f"servo.{n}"], "body_l body_w tower_top", lang) for n in names)]]
    body += [[title(key, words, lang), *(cell(data[f"servo.{n}"], key, lang) for n in names)] for key, *words in SERVO]
    teeth = [re.findall(r"\d+", str(data[f"servo.{n}"]["spec"]["teeth"])) for n in names]
    body.append([("Spline teeth", "Шлицев на валу")[lang],
                 *(f"{(' or ', ' или ')[lang].join(t)}<br><sub>{TEETH[n][lang]}</sub>" for t, n in zip(teeth, names))])
    for words, file in ((("Servo model", "Модель сервы"), "servo"),
                        (("With the horn on", "С надетой качалкой"), "assembly")):
        body.append([words[lang], *(model(f"skills/servos/{n}/{n}_{file}", lang) for n in names)])
    return table([("Size, mm", "Размер, мм")[lang], *(n.upper() for n in names)], body)


def screws(data, lang):
    head = [("Size, mm", "Размер, мм"), ("Tab screw", "Саморез ушей"), ("Shaft screw", "Винт вала")]
    body = [[title(key, words, lang), *(cell(data[f"screw.mg90d_{k}"], key, lang) for k in ("tab", "shaft"))]
            for key, *words in SCREW]
    body.append([("Model", "Модель")[lang], *(model(f"skills/servos/mg90d/mg90d_screw_{k}", lang) for k in ("tab", "shaft"))])
    return table([words[lang] for words in head], body)


def horns(data, lang, columns):
    """columns: запись качалки -> заголовок столбца. Строки, которых нет ни у одной, пропускаются."""
    head = [("Size, mm", "Размер, мм")[lang], *(words[lang] for words in columns.values())]
    body = []
    for key, *words in HORN:
        own = [CROSS.get(key, key) if n.endswith("_cross") else key for n in columns]
        cells = [cell(data[f"horn.{n}"], keys, lang) for n, keys in zip(columns, own)]
        if set(cells) != {"–"}:
            body.append([title(key, words, lang), *cells])
    links = [model(f"skills/servos/{n.split('_')[0]}/{n.replace('_', '_horn_')}", lang) for n in columns]
    return table(head, [*body, [("Model", "Модель")[lang], *links]])


def black(data, lang):
    return horns(data, lang, {"mg90d_single": ("Single-arm", "Односторонняя"), "mg90d_double": ("Two-arm", "Двухплечая"),
                              "mg90d_cross": ("Cross", "Крестовая")})


def others(data, lang):
    return horns(data, lang, {"sg90_double": ("SG90, two-arm", "SG90, двухплечая"),
                              "sg90_cross": ("SG90, cross", "SG90, крестовая"),
                              "es08ma_double": ("ES08MA, two-arm", "ES08MA, двухплечая")})


def kit(data, lang):
    camera, vtx = data["camera.ascent_lite_plus"], data["vtx.ascent_lite_plus"]
    size = overall(camera, "w h d", lang), overall(vtx, "side side t", lang), overall(vtx, "hole_pitch hole_pitch", lang)
    lead = ("The camera is {} mm (width × height × depth), the VTX is {} mm, its M2 mounting holes are {} mm apart.",
            "Камера {} мм (ширина × высота × глубина), передатчик {} мм, шаг его крепёжных отверстий под M2 {} мм.")
    head = [("Size", "Размер"), ("mm", "мм"), ("From–to", "От и до"), ("Source", "Откуда")]
    body = []
    for key, *words in KIT:
        part, name = key.split()
        body.append([f"{words[lang]} `{key}`", *split([data[f"{part}.ascent_lite_plus"][name]], lang)])
    return f"{lead[lang].format(*size)}\n\n{table([words[lang] for words in head], body)}"


TABLES = {"servos": servos, "screws": screws, "mg90_horns": black, "other_horns": others, "ascent_lite_plus": kit}


def fill(text, data, lang):
    """Текст README со свежими таблицами."""
    return re.sub(r"(<!-- sizes: (\w+) -->\n).*?(?=<!-- /sizes -->)",
                  lambda m: f"{m[1]}\n{TABLES[m[2]](data, lang)}\n\n", text, flags=re.S)


def stale(data):
    """README, в которых таблицы отстали от sizes.toml."""
    texts = {lang: (ROOT / name).read_text(encoding="utf-8") for lang, name in READMES.items()}
    return [f"{READMES[lang]}: таблицы отстали от sizes.toml, перепишет их scripts/readme.py"
            for lang, text in texts.items() if fill(text, data, lang) != text]


def main():
    data = load()
    for lang, name in READMES.items():
        path = ROOT / name
        old = path.read_text(encoding="utf-8")
        new = fill(old, data, lang)
        if new != old:
            path.write_text(new, encoding="utf-8", newline="\n")
        print(f"{name}: {'записан' if new != old else 'без изменений'}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
