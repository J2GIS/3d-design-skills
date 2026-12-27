# 3d-design-skills

Скилы для Claude Code с размерами покупных деталей для 3D-моделей: что уже измерено, что нашлось в документах и
насколько этому можно верить.

| Скил | Что внутри |
|---|---|
| [servos](skills/servos/SKILL.md) | сервы [MG90D](skills/servos/mg90d/research.md), [MG90S](skills/servos/mg90s/research.md), [SG90](skills/servos/sg90/research.md), [EMAX ES08MA](skills/servos/es08ma/research.md) и их качалки |

## Как устроено

Один скил на тип деталей, внутри по папке на каждую модель:

```
skills/servos/
  SKILL.md         общие правила и таблица, по ней Claude выбирает папку
  scripts/         проверка размеров и чертежи по ним
  mg90d/
    sizes.toml     размеры: значение, границы, источник
    research.md    откуда числа, где источники спорят, что промерить
    horns.pdf      чертёж качалок, рядом horns.png
    servo.png      схема корпуса
```

Новый тип (камеры, моторы, платы) добавляется папкой `skills/<тип>/` со своим `SKILL.md`.

## Как подключить

Репозиторий оформлен как плагин Claude Code:

```
claude plugin marketplace add J2GIS/3d-design-skills
claude plugin install 3d-design-skills@j2gis
```

Скил сработает сам, когда речь зайдёт о сервах, или по команде `/3d-design-skills:servos`.

Скриптам нужен Python 3.11 или новее, чертежам ещё `matplotlib`.
