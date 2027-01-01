
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

# Время Киева
tz = ZoneInfo("Europe/Kyiv")
now = datetime.now(tz)

real_date = now.isoformat(timespec="seconds")
visible_date = now.strftime("%d-%m-%Y, %H:%M")

# endDate — конец текущего дня
end_date = now.replace(
    hour=23,
    minute=59,
    second=55,
    microsecond=0
).isoformat(timespec="seconds")

updated = 0

totals = {
    "uploadDate": 0,
    "startDate": 0,
    "endDate": 0,
    "datePublished": 0,
    "sh9": 0,
    "dateicon_content": 0,
    "dateicon_text": 0,
    "time_datetime": 0,
    "time_text": 0
}

for path in Path(".").rglob("*"):

    if not path.is_file():
        continue

    if path.suffix.lower() not in (".html", ".htm"):
        continue

    if ".git" in path.parts or "public" in path.parts:
        continue

    try:
        original = path.read_text(encoding="utf-8")

        # Обрабатываем только страницы VideoObject
        if '"@type": "VideoObject"' not in original:
            continue

        content = original

        # JSON-LD uploadDate
        content, count = re.subn(
            r'("uploadDate"\s*:\s*")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content
        )
        totals["uploadDate"] += count

        # JSON-LD startDate
        content, count = re.subn(
            r'("startDate"\s*:\s*")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content
        )
        totals["startDate"] += count

        # JSON-LD endDate
        content, count = re.subn(
            r'("endDate"\s*:\s*")[^"]+(")',
            lambda m: m.group(1) + end_date + m.group(2),
            content
        )
        totals["endDate"] += count

        # JSON-LD datePublished
        content, count = re.subn(
            r'("datePublished"\s*:\s*")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content
        )
        totals["datePublished"] += count

        # Видимая дата в блоке Добавлен
        content, count = re.subn(
            r'(<div\b[^>]*class="[^"]*\bsh9\b[^"]*"[^>]*>\s*Добавлен:\s*)'
            r'\d{2}[-.]\d{2}[-.]\d{4},?\s*\d{2}:\d{2}',
            lambda m: m.group(1) + visible_date,
            content,
            flags=re.IGNORECASE
        )
        totals["sh9"] += count

        # span.dateicon — обновляем атрибут content
        content, count = re.subn(
            r'(<span\b(?=[^>]*\bclass="[^"]*\bdateicon\b[^"]*")'
            r'(?=[^>]*\bitemprop="datePublished")[^>]*\bcontent=")'
            r'[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content,
            flags=re.IGNORECASE
        )
        totals["dateicon_content"] += count

        # span.dateicon — обновляем видимую дату,
        # сохраняя вложенный selection_index
        def update_dateicon(match):
            inner = match.group(2)

            updated_inner, replacements = re.subn(
                r'\d{2}[-.]\d{2}[-.]\d{4},?\s*\d{2}:\d{2}',
                lambda m: visible_date,
                inner,
                count=1
            )

            return match.group(1) + updated_inner + match.group(3)

        content, count = re.subn(
            r'(<span\b(?=[^>]*\bclass="[^"]*\bdateicon\b[^"]*")'
            r'(?=[^>]*\bitemprop="datePublished")[^>]*>)'
            r'(.*?)'
            r'(</span>)',
            update_dateicon,
            content,
            flags=re.IGNORECASE | re.DOTALL
        )
        totals["dateicon_text"] += count

        # time datetime
        content, count = re.subn(
            r'(<time\b[^>]*\bitemprop="datePublished"'
            r'[^>]*\bdatetime=")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content,
            flags=re.IGNORECASE
        )
        totals["time_datetime"] += count

        # Видимая дата внутри time
        content, count = re.subn(
            r'(<time\b[^>]*\bitemprop="datePublished"'
            r'[^>]*>).*?(</time>)',
            lambda m: m.group(1) + visible_date + m.group(2),
            content,
            flags=re.IGNORECASE | re.DOTALL
        )
        totals["time_text"] += count

        # Записываем только изменённые файлы
        if content != original:
            path.write_text(content, encoding="utf-8")
            updated += 1
            print("Updated:", path)

    except Exception as e:
        print("ERROR:", path, e)

print("--------------------------------")
print("Обновлено файлов:", updated)
print("Текущая дата:", visible_date)
print("uploadDate:", real_date)
print("startDate:", real_date)
print("endDate:", end_date)
print("datePublished:", real_date)
print("Всего замен:", totals)
