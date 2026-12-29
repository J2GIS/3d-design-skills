"""Размеры всех деталей базы из файлов skills/<тип>/<модель>/sizes.toml. Общая для всех скилов.

python sizes.py                   проверить файлы и таблицы в README, показать список записей
python sizes.py servo.mg90d       одна запись, самые ненадёжные размеры сверху
python sizes.py --compare ПУТЬ    чем копия записей в проекте отличается от базы, ПУТЬ это файл или папка с toml
"""
import sys
import tomllib
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
KINDS = ("замер", "снимок", "паспорт", "чертёж", "масштаб", "фото", "аналог", "типовое")   # от надёжного к ненадёжному
NO_LINK = ("замер", "снимок", "аналог", "типовое")


def load():
    """Все записи базы: "servo.mg90d" -> таблица из файла."""
    out = {}
    for path in sorted(SKILLS.glob("*/*/sizes.toml")):
        for group, items in tomllib.loads(path.read_text(encoding="utf-8")).items():
            for name, rec in items.items():
                key = f"{group}.{name}"
                if key in out:
                    sys.exit(f"{key} записан дважды, второй раз в {path}")
                out[key] = rec
    return out


def sizes(rec):
    """Только строки размеров: имя -> [значение, мин, макс, откуда, что это]."""
    return {k: v for k, v in rec.items() if isinstance(v, list)}


def problems(data):
    out = []
    for key, rec in data.items():
        for name, row in sizes(rec).items():
            if len(row) != 5:
                out.append(f"{key}.{name}: нужно 5 полей, а их {len(row)}")
                continue
            value, low, high, kind, _ = row
            if not low <= value <= high:
                out.append(f"{key}.{name}: {value} вне границ {low}..{high}")
            if kind not in KINDS:
                out.append(f"{key}.{name}: неизвестная метка {kind!r}")
            elif kind not in NO_LINK and {"масштаб": "чертёж"}.get(kind, kind) not in rec.get("links", {}):
                out.append(f"{key}.{name}: метка {kind!r} без ссылки")
        for ref in ("horn", "tab_screw", "shaft_screw"):
            if ref in rec and rec[ref] not in data:
                out.append(f"{key}: нет записи {rec[ref]}")
    return out


def show(key, rec):
    print(f"{key}: {rec['title']}")
    for name, (value, low, high, kind, what) in sorted(sizes(rec).items(), key=lambda i: -KINDS.index(i[1][3])):
        print(f"  {name:<15}{value:>6}  {low:>5} .. {high:<5}  {kind:<8} {what}")
    for table in ("photo", "spec", "links"):
        for name, value in rec.get(table, {}).items():
            print(f"  {table}.{name}: {value}")


def compare(data, path):
    """Строки, которые в проекте не такие, как в базе. Записи, которых нет в базе, не трогает."""
    diff, path = [], Path(path)
    for file in sorted(path.rglob("*.toml")) if path.is_dir() else [path]:
        for group, items in tomllib.loads(file.read_text(encoding="utf-8")).items():
            for name, rec in items.items() if isinstance(items, dict) else ():
                key = f"{group}.{name}"
                if key not in data or not isinstance(rec, dict):
                    continue
                here, there = sizes(data[key]), sizes(rec)
                for row in sorted(here.keys() | there.keys()):
                    if here.get(row) != there.get(row):
                        diff.append(f"{key}.{row}\n    база   {here.get(row, 'нет')}\n    проект {there.get(row, 'нет')}")
    return diff


def main(args):
    data = load()
    if args[:1] == ["--compare"] and len(args) == 2:
        diff = compare(data, args[1])
        print("\n".join(diff) if diff else "Копия совпадает с базой")
        return not diff
    if args:
        if unknown := [a for a in args if a not in data]:
            sys.exit(f"нет записи {', '.join(unknown)}, есть: {', '.join(data)}")
        for key in args:
            show(key, data[key])
        return True
    for key, rec in data.items():
        print(f"{key:<26}{rec['title']}, размеров: {len(sizes(rec))}")
    from readme import stale                    # здесь, а не наверху: readme.py сам берёт размеры из этого файла

    bad = problems(data) + stale(data)
    print("\n".join(bad) if bad else "Ошибок нет")
    return not bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(not main(sys.argv[1:]))
