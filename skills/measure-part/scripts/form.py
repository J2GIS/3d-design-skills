"""Форма для замеров: поля под числа с теми же именами, что на чертеже из blank.py.

python form.py деталь.toml            пишет рядом деталь_form.html и печатает список, который можно скопировать в ответ
python form.py деталь.toml --widget   печатает разметку, её показывают прямо в чате

Кнопка собирает всё вписанное в одно сообщение. В чате оно ложится в поле ввода, в браузере попадает в буфер обмена.
"""
import sys
from html import escape
from pathlib import Path

from blank import load

STYLE = """<style>
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:24px;padding:4px 0 14px}
.g table{width:100%;border-collapse:collapse;align-self:start}
.g th{font-weight:500;font-size:16px;text-align:left;padding:6px 0;border-bottom:1px solid var(--border-strong)}
.g th+th{text-align:right;color:var(--text-secondary);font-weight:400;font-size:13px}
.g td{border-bottom:1px solid var(--border);padding:5px 10px 5px 0;vertical-align:middle}
.g td+td{width:92px;padding-right:0}
.g label{display:block;font-size:13px;color:var(--text-secondary);line-height:1.35}
.g code{display:block;font-family:var(--font-mono);font-size:14px;color:var(--text-primary);background:none;border:0;padding:0}
.g input{width:92px;box-sizing:border-box;font-size:15px;text-align:right}
.err{font-size:13px;color:var(--text-danger);line-height:1.3}
.done{font-size:13px;color:var(--text-primary);white-space:pre-line}
</style>"""

SCRIPT = """<script>
const boxes=[...document.querySelectorAll('.g input')],by=id=>document.getElementById(id);
const value=b=>b.value.trim().replace(',','.'),say=(text,kind)=>{by('say').textContent=text;by('say').className=kind};
const chat=()=>typeof sendPrompt==='function';
if(!chat())by('go').textContent='Скопировать ответ';
boxes.forEach((b,i)=>{
  b.addEventListener('input',()=>{by(b.id+'e').textContent='';say('','err')});
  b.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();(boxes[i+1]||by('go')).focus()}});
});
by('go').addEventListener('click',async()=>{
  const full=boxes.filter(b=>value(b)),wrong=full.filter(b=>!/^\\d+(\\.\\d+)?$/.test(value(b)));
  wrong.forEach(b=>{by(b.id+'e').textContent='нужно число'});
  if(wrong.length){wrong[0].focus();return}
  if(!full.length){say('Впиши хотя бы один размер','err');boxes[0].focus();return}
  const parts=[...new Set(full.map(b=>b.dataset.part))];
  const text=by('go').dataset.title+'\\n'+parts.map(p=>p+': '+full.filter(b=>b.dataset.part===p)
    .map(b=>b.dataset.size+' = '+value(b)).join(', ')).join('\\n');
  if(chat()){sendPrompt(text);return}
  try{await navigator.clipboard.writeText(text);say('Скопировано, вставь в чат','done')}
  catch{say(text,'done')}
});
</script>"""

PAGE = """<!DOCTYPE html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{title}</title>
<style>:root{{--text-primary:#111;--text-secondary:#555;--text-danger:#b3261e;--border:#ddd;--border-strong:#999;
--font-mono:Consolas,monospace}}body{{font-family:system-ui,sans-serif;max-width:760px;margin:24px auto;padding:0 16px}}
.sr-only{{position:absolute;left:-9999px}}input,button{{padding:6px 8px;font-size:15px}}</style>
<body>
{body}
</body></html>
"""


def widget(data):
    """Таблица с полями, кнопка и скрипт. Полей без имени и чисел из чужих источников здесь нет."""
    title = escape(data["title"], quote=True)
    out = [f'<h2 class="sr-only">Таблица для записи размеров: {title}, миллиметры</h2>', STYLE, '<div class="g">']
    for i, part in enumerate(data["part"]):
        name = escape(part["name"], quote=True)
        out.append(f"<table><tr><th>{name}</th><th>мм</th></tr>")
        rows = [(k, v) for k, v in part["sizes"].items()] + [(k, f"{v}, можно позже") for k, v in part["later"].items()]
        for j, (size, what) in enumerate(rows):
            key, size = f"s{i}_{j}", escape(size, quote=True)
            out.append(f'<tr><td><label for="{key}"><code>{size}</code>{escape(what)}</label></td><td><input id="{key}" type="text" '
                       f'data-part="{name}" data-size="{size}" data-share-edit="{name} {size}" inputmode="decimal" '
                       f'autocomplete="off" aria-describedby="{key}e"><div id="{key}e" class="err" aria-live="polite"></div></td></tr>')
        out.append("</table>")
    out.append(f'</div>\n<button id="go" type="button" data-title="Замеры: {title}, мм." aria-describedby="say">Перенести в '
               'сообщение</button> <span id="say" class="err" aria-live="polite"></span>')
    return "\n".join([*out, SCRIPT])


def text(data):
    """Тот же список для ответа руками."""
    out = [f"Замеры: {data['title']}, мм."]
    for part in data["part"]:
        width = max(map(len, [*part["sizes"], *part["later"]]))
        out += ["", part["name"], *(f"{k:<{width}} =" for k in part["sizes"])]
        if part["later"]:
            out += ["можно позже:", *(f"{k:<{width}} =" for k in part["later"])]
    return "\n".join(out)


def main(args):
    if not args or args[1:] not in ([], ["--widget"]):
        sys.exit(__doc__)
    path = Path(args[0])
    data = load(path)
    if args[1:]:
        print(widget(data))
        return
    page = path.with_name(f"{path.stem}_form.html")
    page.write_text(PAGE.format(title=escape(data["title"]), body=widget(data)), encoding="utf-8", newline="\n")
    print(text(data))
    print(f"\nзаписан {page}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
