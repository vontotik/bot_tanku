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

# Полная базовая таблица танков X–XI уровня (обновляется данными с KTTC)
BASE_TANKS = [
    # XI УРОВЕНЬ
    {"name": "BZT-70", "tier": 11, "type": "ТТ", "nation": "Китай", "dmg": 3120, "wr": 54.4, "moe": 5350},
    {"name": "Объект 279", "tier": 11, "type": "ТТ", "nation": "СССР", "dmg": 3040, "wr": 54.1, "moe": 5180},
    {"name": "MBT-B", "tier": 11, "type": "ТТ", "nation": "США", "dmg": 2980, "wr": 53.2, "moe": 5100},
    {"name": "Champion", "tier": 11, "type": "ТТ", "nation": "Великобритания", "dmg": 2910, "wr": 53.6, "moe": 4990},
    {"name": "Маускёниг", "tier": 11, "type": "ТТ", "nation": "Германия", "dmg": 2860, "wr": 52.8, "moe": 4920},

    # X УРОВЕНЬ — ТТ
    {"name": "Объект 279 (р)", "tier": 10, "type": "ТТ", "nation": "СССР", "dmg": 2680, "wr": 54.2, "moe": 4650},
    {"name": "Chieftain Mk. 6", "tier": 10, "type": "ТТ", "nation": "Великобритания", "dmg": 2610, "wr": 53.8, "moe": 4580},
    {"name": "T95/FV4201 Chieftain", "tier": 10, "type": "ТТ", "nation": "Великобритания", "dmg": 2590, "wr": 53.5, "moe": 4520},
    {"name": "Объект 260", "tier": 10, "type": "ТТ", "nation": "СССР", "dmg": 2440, "wr": 52.4, "moe": 4250},
    {"name": "Vz. 55", "tier": 10, "type": "ТТ", "nation": "Чехословакия", "dmg": 2340, "wr": 51.4, "moe": 4120},
    {"name": "Super Conqueror", "tier": 10, "type": "ТТ", "nation": "Великобритания", "dmg": 2310, "wr": 51.0, "moe": 4050},
    {"name": "60TP Lewandowskiego", "tier": 10, "type": "ТТ", "nation": "Польша", "dmg": 2300, "wr": 50.8, "moe": 3980},
    {"name": "AMX M4 mle. 54", "tier": 10, "type": "ТТ", "nation": "Франция", "dmg": 2280, "wr": 50.9, "moe": 3960},
    {"name": "Kranvagn", "tier": 10, "type": "ТТ", "nation": "Швеция", "dmg": 2260, "wr": 50.7, "moe": 3910},
    {"name": "Объект 277", "tier": 10, "type": "ТТ", "nation": "СССР", "dmg": 2250, "wr": 50.1, "moe": 3940},
    {"name": "T110E5", "tier": 10, "type": "ТТ", "nation": "США", "dmg": 2240, "wr": 50.4, "moe": 3900},
    {"name": "BZ-75", "tier": 10, "type": "ТТ", "nation": "Китай", "dmg": 2220, "wr": 50.2, "moe": 3850},
    {"name": "ИС-7", "tier": 10, "type": "ТТ", "nation": "СССР", "dmg": 2180, "wr": 50.2, "moe": 3740},
    {"name": "ИС-4", "tier": 10, "type": "ТТ", "nation": "СССР", "dmg": 2170, "wr": 50.9, "moe": 3760},
    {"name": "E 100", "tier": 10, "type": "ТТ", "nation": "Германия", "dmg": 2160, "wr": 49.8, "moe": 3750},
    {"name": "Maus", "tier": 10, "type": "ТТ", "nation": "Германия", "dmg": 2150, "wr": 51.5, "moe": 3790},
    {"name": "Pz.Kpfw. VII", "tier": 10, "type": "ТТ", "nation": "Германия", "dmg": 2140, "wr": 50.5, "moe": 3720},
    {"name": "T57 Heavy Tank", "tier": 10, "type": "ТТ", "nation": "США", "dmg": 2270, "wr": 50.3, "moe": 3880},
    {"name": "AMX 50 B", "tier": 10, "type": "ТТ", "nation": "Франция", "dmg": 2230, "wr": 49.9, "moe": 3890},
    {"name": "Rinoceronte", "tier": 10, "type": "ТТ", "nation": "Италия", "dmg": 2130, "wr": 49.6, "moe": 3690},
    {"name": "Type 5 Heavy", "tier": 10, "type": "ТТ", "nation": "Япония", "dmg": 2080, "wr": 49.5, "moe": 3580},
    {"name": "СТ-II", "tier": 10, "type": "ТТ", "nation": "СССР", "dmg": 2120, "wr": 49.7, "moe": 3640},
    {"name": "Объект 705А", "tier": 10, "type": "ТТ", "nation": "СССР", "dmg": 2140, "wr": 49.8, "moe": 3670},

    # X УРОВЕНЬ — СТ
    {"name": "Carro da Combattimento 45 t", "tier": 10, "type": "СТ", "nation": "Италия", "dmg": 2520, "wr": 52.9, "moe": 4420},
    {"name": "Объект 907", "tier": 10, "type": "СТ", "nation": "СССР", "dmg": 2480, "wr": 52.6, "moe": 4380},
    {"name": "Leopard 1", "tier": 10, "type": "СТ", "nation": "Германия", "dmg": 2430, "wr": 50.6, "moe": 4280},
    {"name": "TVP T 50/51", "tier": 10, "type": "СТ", "nation": "Чехословакия", "dmg": 2360, "wr": 51.2, "moe": 4150},
    {"name": "UDES 15/16", "tier": 10, "type": "СТ", "nation": "Швеция", "dmg": 2340, "wr": 51.5, "moe": 4090},
    {"name": "STB-1", "tier": 10, "type": "СТ", "nation": "Япония", "dmg": 2330, "wr": 50.8, "moe": 4080},
    {"name": "CS-63", "tier": 10, "type": "СТ", "nation": "Польша", "dmg": 2310, "wr": 50.9, "moe": 4060},
    {"name": "Объект 430У", "tier": 10, "type": "СТ", "nation": "СССР", "dmg": 2290, "wr": 51.1, "moe": 3920},
    {"name": "Progetto M40 mod. 65", "tier": 10, "type": "СТ", "nation": "Италия", "dmg": 2280, "wr": 50.4, "moe": 3990},
    {"name": "Bat.-Châtillon 25 t", "tier": 10, "type": "СТ", "nation": "Франция", "dmg": 2260, "wr": 50.5, "moe": 3980},
    {"name": "Объект 140", "tier": 10, "type": "СТ", "nation": "СССР", "dmg": 2230, "wr": 50.3, "moe": 3850},
    {"name": "E 50 Ausf. M", "tier": 10, "type": "СТ", "nation": "Германия", "dmg": 2240, "wr": 50.6, "moe": 3870},
    {"name": "Centurion Action X", "tier": 10, "type": "СТ", "nation": "Великобритания", "dmg": 2220, "wr": 50.2, "moe": 3840},
    {"name": "M48A5 Patton", "tier": 10, "type": "СТ", "nation": "США", "dmg": 2190, "wr": 49.9, "moe": 3790},
    {"name": "121B", "tier": 10, "type": "СТ", "nation": "Китай", "dmg": 2350, "wr": 51.4, "moe": 4110},
    {"name": "Т-62А", "tier": 10, "type": "СТ", "nation": "СССР", "dmg": 2160, "wr": 49.7, "moe": 3720},

    # X УРОВЕНЬ — ПТ
    {"name": "Объект 268/4", "tier": 10, "type": "ПТ", "nation": "СССР", "dmg": 2370, "wr": 52.3, "moe": 4010},
    {"name": "Ho-Ri 3", "tier": 10, "type": "ПТ", "nation": "Япония", "dmg": 2390, "wr": 52.1, "moe": 4080},
    {"name": "Minotauro", "tier": 10, "type": "ПТ", "nation": "Италия", "dmg": 2350, "wr": 51.9, "moe": 3990},
    {"name": "Strv 103B", "tier": 10, "type": "ПТ", "nation": "Швеция", "dmg": 2320, "wr": 51.2, "moe": 3960},
    {"name": "T110E3", "tier": 10, "type": "ПТ", "nation": "США", "dmg": 2340, "wr": 51.7, "moe": 3980},
    {"name": "T110E4", "tier": 10, "type": "ПТ", "nation": "США", "dmg": 2280, "wr": 50.4, "moe": 3870},
    {"name": "Grille 15", "tier": 10, "type": "ПТ", "nation": "Германия", "dmg": 2270, "wr": 49.4, "moe": 3880},
    {"name": "Jagdpanzer E 100", "tier": 10, "type": "ПТ", "nation": "Германия", "dmg": 2250, "wr": 50.1, "moe": 3820},
    {"name": "FV4005 Stage II", "tier": 10, "type": "ПТ", "nation": "Великобритания", "dmg": 2210, "wr": 48.9, "moe": 3790},
    {"name": "FV217 Badger", "tier": 10, "type": "ПТ", "nation": "Великобритания", "dmg": 2290, "wr": 51.3, "moe": 3910},
    {"name": "Объект 268", "tier": 10, "type": "ПТ", "nation": "СССР", "dmg": 2240, "wr": 50.2, "moe": 3810},
    {"name": "AMX 50 Foch B", "tier": 10, "type": "ПТ", "nation": "Франция", "dmg": 2230, "wr": 50.5, "moe": 3830},
    {"name": "WZ-113G FT", "tier": 10, "type": "ПТ", "nation": "Китай", "dmg": 2260, "wr": 50.8, "moe": 3850},

    # X УРОВЕНЬ — ЛТ
    {"name": "Panhard EBR 105", "tier": 10, "type": "ЛТ", "nation": "Франция", "dmg": 1620, "wr": 51.9, "moe": 3890},
    {"name": "Manticore", "tier": 10, "type": "ЛТ", "nation": "Великобритания", "dmg": 1480, "wr": 52.4, "moe": 3950},
    {"name": "Т-100 ЛТ", "tier": 10, "type": "ЛТ", "nation": "СССР", "dmg": 1540, "wr": 51.3, "moe": 3720},
    {"name": "AMX 13 105", "tier": 10, "type": "ЛТ", "nation": "Франция", "dmg": 1590, "wr": 50.8, "moe": 3680},
    {"name": "Rheinmetall Panzerwagen", "tier": 10, "type": "ЛТ", "nation": "Германия", "dmg": 1510, "wr": 49.6, "moe": 3590},
    {"name": "XM551 Sheridan", "tier": 10, "type": "ЛТ", "nation": "США", "dmg": 1530, "wr": 49.4, "moe": 3540},
    {"name": "WZ-132-1", "tier": 10, "type": "ЛТ", "nation": "Китай", "dmg": 1520, "wr": 49.7, "moe": 3560},
]


def norm_key(name: str) -> str:
    return re.sub(r"[^a-zа-яё0-9]", "", name.lower().replace("ё", "е"))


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
    if re.search(r'(?:level|tier|lvl)[^\d]{0,12}11\b|>11<|>XI<|tier-11|level-11', chunk, re.I):
        return 11
    if re.search(r'(?:level|tier|lvl)[^\d]{0,12}10\b|>10<|>X<|tier-10|level-10', chunk, re.I):
        return 10
    return 0


def parse_kttc_html(html: str) -> list:
    found = []

    # 1. Пробуем вытащить встроенный JSON со списком танков
    for blob in re.findall(r'\[\s*\{[^{}]*"(?:name|title|short_name)"[^{}]*\}(?:\s*,\s*\{[^{}]*\})+\s*\]', html, re.S):
        try:
            arr = json.loads(blob)
            for item in arr:
                if not isinstance(item, dict):
                    continue
                lvl = int(item.get("level") or item.get("tier") or 0)
                if lvl not in (10, 11):
                    continue
                name = str(item.get("short_name") or item.get("name") or item.get("title") or "").strip()
                if not name:
                    continue
                dmg = int(float(item.get("damage") or item.get("avg_damage") or item.get("dmg") or 0))
                wr = float(item.get("winrate") or item.get("wins") or item.get("wr") or 0)
                nation = detect_nation(str(item.get("nation") or ""))
                t_type = detect_type(str(item.get("type") or item.get("class") or ""))
                found.append({"name": name, "tier": lvl, "type": t_type, "nation": nation, "dmg": dmg, "wr": wr})
        except Exception:
            pass

    # 2. Дополнительно парсим строки таблицы <tr>
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", html, re.S | re.I):
        link_match = re.search(r'<a[^>]*href="[^"]*/vehicles/[^"]*"[^>]*>(.*?)</a>', row, re.S | re.I)
        if not link_match:
            continue
        name = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", link_match.group(1))).strip()
        if not name:
            continue
        lvl = detect_tier(row)
        if lvl not in (10, 11):
            continue

        cells = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S | re.I)]
        wr, dmg = 0.0, 0
        for cell in cells:
            wr_m = re.search(r"(\d{2}[.,]\d{1,2})\s*%", cell)
            if wr_m and wr == 0.0:
                wr = float(wr_m.group(1).replace(",", "."))
                continue
            digits = re.sub(r"[^\d]", "", cell)
            if digits.isdigit():
                val = int(digits)
                if 500 <= val <= 5500 and dmg == 0:
                    dmg = val

        found.append({
            "name": name,
            "tier": lvl,
            "type": detect_type(row),
            "nation": detect_nation(row),
            "dmg": dmg,
            "wr": wr,
        })

    return found


def main():
    merged = {}
    for t in BASE_TANKS:
        item = dict(t)
        item["desc"] = f"{item['type']} {item['tier']} уровня ({item['nation']})."
        merged[norm_key(item["name"])] = item

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "ru-RU,ru;q=0.9",
    }
    urls = [
        "https://kttc.ru/wot/ru/top/server/",
        "https://kttc.ru/wot/ru/vehicles/",
    ]

    for url in urls:
        try:
            req = urllib.request.Request(url, headers=headers)
            html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
            for f_tank in parse_kttc_html(html):
                key = norm_key(f_tank["name"])
                if key in merged:
                    if f_tank["dmg"] > 0:
                        merged[key]["dmg"] = f_tank["dmg"]
                    if f_tank["wr"] > 0:
                        merged[key]["wr"] = f_tank["wr"]
                    if f_tank["nation"]:
                        merged[key]["nation"] = f_tank["nation"]
                else:
                    dmg = f_tank["dmg"]
                    nation = f_tank["nation"] or "Сборная нация"
                    merged[key] = {
                        "name": f_tank["name"],
                        "tier": f_tank["tier"],
                        "type": f_tank["type"],
                        "nation": nation,
                        "dmg": dmg,
                        "wr": f_tank["wr"],
                        "moe": int(dmg * 1.65) if dmg else 0,
                        "desc": f"{f_tank['type']} {f_tank['tier']} уровня ({nation}).",
                    }
        except Exception as e:
            print(f"Ошибка загрузки {url}: {e}")

    tanks = sorted(merged.values(), key=lambda x: (x["tier"], x["dmg"]), reverse=True)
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
