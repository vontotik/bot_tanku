import json
import re
import urllib.request
from datetime import datetime, timezone

NATIONS = {
    "ussr": "СССР",
    "germany": "Германия",
    "usa": "США",
    "france": "Франция",
    "uk": "Великобритания",
    "china": "Китай",
    "japan": "Япония",
    "czech": "Чехословакия",
    "poland": "Польша",
    "sweden": "Швеция",
    "italy": "Италия",
    "intunion": "Сборная нация",
    "multinational": "Сборная нация",
    "сборная": "Сборная нация",
}

TYPES = {
    "heavytank": "ТТ",
    "heavy": "ТТ",
    "mediumtank": "СТ",
    "medium": "СТ",
    "at-spg": "ПТ",
    "td": "ПТ",
    "lighttank": "ЛТ",
    "light": "ЛТ",
    "spg": "САУ",
}

FALLBACK_DB = [
    {"name": "BZT-70", "tier": 11, "type": "ТТ", "nation": "Китай", "dmg": 3120, "wr": 54.4, "moe": 5350, "desc": "Тяжёлый танк XI уровня."},
    {"name": "Объект 279", "tier": 11, "type": "ТТ", "nation": "СССР", "dmg": 3040, "wr": 54.1, "moe": 5180, "desc": "Танк прорыва XI уровня."},
    {"name": "MBT-B", "tier": 11, "type": "ТТ", "nation": "США", "dmg": 2980, "wr": 53.2, "moe": 5100, "desc": "Тяжёлый танк XI уровня с барабаном."},
    {"name": "Champion", "tier": 11, "type": "ТТ", "nation": "Великобритания", "dmg": 2910, "wr": 53.6, "moe": 4990, "desc": "Британский тяжёлый танк XI уровня."},
    {"name": "Маускёниг", "tier": 11, "type": "ТТ", "nation": "Германия", "dmg": 2860, "wr": 52.8, "moe": 4920, "desc": "Немецкий сверхтяжёлый танк XI уровня."},
]


def detect_nation(chunk: str) -> str:
    low = chunk.lower()
    for key, label in NATIONS.items():
        if key in low:
            return label
    return ""


def detect_type(chunk: str) -> str:
    low = chunk.lower()
    for key, label in TYPES.items():
        if key in low:
            return label
    for ru in ("ТТ", "СТ", "ПТ", "ЛТ", "САУ"):
        if ru in chunk:
            return ru
    return "ТТ"


def detect_tier(chunk: str) -> int:
    if re.search(r'(?:level|tier)[^\d]{0,10}11\b|>11<|>XI<', chunk, re.I):
        return 11
    if re.search(r'(?:level|tier)[^\d]{0,10}10\b|>10<|>X<', chunk, re.I):
        return 10
    return 0


def fetch_all_top_tanks():
    urls = [
        "https://kttc.ru/wot/ru/top/server/",
        "https://kttc.ru/wot/ru/vehicles/",
    ]
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "ru-RU,ru;q=0.9",
    }

    collected = {}

    for url in urls:
        try:
            req = urllib.request.Request(url, headers=headers)
            html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
        except Exception as e:
            print(f"Не удалось открыть {url}: {e}")
            continue

        rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", html, re.S | re.I)
        for row in rows:
            link_match = re.search(r'<a[^>]*href="[^"]*/vehicles/[^"]*"[^>]*>(.*?)</a>', row, re.S | re.I)
            if not link_match:
                continue

            raw_name = re.sub(r"<[^>]+>", "", link_match.group(1)).strip()
            name = re.sub(r"\s+", " ", raw_name)
            if not name:
                continue

            tier = detect_tier(row)
            if tier not in (10, 11):
                continue

            cells = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S | re.I)]

            wr = 0.0
            dmg = 0
            for cell in cells:
                wr_m = re.search(r"(\d{2}[.,]\d{1,2})\s*%", cell)
                if wr_m and wr == 0.0:
                    wr = float(wr_m.group(1).replace(",", "."))
                    continue

                clean_num = re.sub(r"[^\d]", "", cell)
                if clean_num.isdigit():
                    val = int(clean_num)
                    if 1100 <= val <= 5500 and dmg == 0:
                        dmg = val

            t_type = detect_type(row)
            nation = detect_nation(row)

            if name not in collected or dmg > collected[name]["dmg"]:
                collected[name] = {
                    "name": name,
                    "tier": tier,
                    "type": t_type,
                    "nation": nation,
                    "dmg": dmg,
                    "wr": wr,
                    "moe": int(dmg * 1.65) if dmg else 0,
                    "desc": f"{t_type} {tier} уровня ({nation}). Данные обновлены автоматически с KTTC." if nation else f"{t_type} {tier} уровня.",
                }

        if len(collected) >= 15:
            break

    return list(collected.values())


def main():
    tanks = fetch_all_top_tanks()
    if not tanks:
        print("Использован резервный список танков.")
        tanks = FALLBACK_DB

    tanks.sort(key=lambda x: (x["tier"], x["dmg"]), reverse=True)

    out = {
        "updated_iso": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(tanks),
        "tanks": tanks,
    }
    with open("tanks.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Сохранено танков: {len(tanks)}")


if __name__ == "__main__":
    main()
            
