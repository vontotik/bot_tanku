import json
import re
import urllib.request
from datetime import datetime, timezone

TANKS_DB = [
    {"name": "BZT-70", "tier": 11, "type": "ТТ", "nation": "Китай", "dmg": 3120, "wr": 54.4, "moe": 5350, "desc": "Тяжёлый танк XI уровня с рекордным разовым уроном более 1000 ед. и электромашинным усилителем."},
    {"name": "Объект 279", "tier": 11, "type": "ТТ", "nation": "СССР", "dmg": 3040, "wr": 54.1, "moe": 5180, "desc": "Танк прорыва XI уровня с 560 ед. разового урона и центробежным нагнетателем."},
    {"name": "MBT-B", "tier": 11, "type": "ТТ", "nation": "США", "dmg": 2980, "wr": 53.2, "moe": 5100, "desc": "Динамичный тяжёлый танк XI уровня с барабаном на 4 снаряда."},
    {"name": "Champion", "tier": 11, "type": "ТТ", "nation": "Великобритания", "dmg": 2910, "wr": 53.6, "moe": 4990, "desc": "Британский тяжёлый танк XI уровня с крепкой лобовой бронёй и 152-мм орудием."},
    {"name": "Объект 279 (р)", "tier": 10, "type": "ТТ", "nation": "СССР", "dmg": 2680, "wr": 54.2, "moe": 4650, "desc": "Опытный четырёхгусеничный тяжёлый танк, разработанный в 1957–1959 годах в Ленинграде."},
    {"name": "Chieftain Mk. 6", "tier": 10, "type": "ТТ", "nation": "Великобритания", "dmg": 2610, "wr": 53.8, "moe": 4580, "desc": "Британский основной боевой танк с крепкой башней и отличными УВН."},
    {"name": "Leopard 1", "tier": 10, "type": "СТ", "nation": "Германия", "dmg": 2430, "wr": 50.6, "moe": 4280, "desc": "Основной боевой танк ФРГ 1965 года с высокой подвижностью и точным орудием."},
    {"name": "Объект 268/4", "tier": 10, "type": "ПТ", "nation": "СССР", "dmg": 2370, "wr": 52.3, "moe": 4010, "desc": "Проект штурмовой ПТ-САУ с кормовым расположением боевого отделения."},
    {"name": "Vz. 55", "tier": 10, "type": "ТТ", "nation": "Чехословакия", "dmg": 2340, "wr": 51.4, "moe": 4120, "desc": "Чехословацкий тяжёлый танк с орудием с цикличным или барабанным заряжанием."},
    {"name": "Super Conqueror", "tier": 10, "type": "ТТ", "nation": "Великобритания", "dmg": 2310, "wr": 51.0, "moe": 4050, "desc": "Британский тяжёлый танк с усиленным бронированием и скорострельным орудием."},
    {"name": "Объект 430У", "tier": 10, "type": "СТ", "nation": "СССР", "dmg": 2290, "wr": 51.1, "moe": 3920, "desc": "Проект среднего танка с мощным бронированием корпуса и башни."},
    {"name": "EBR 105", "tier": 10, "type": "ЛТ", "nation": "Франция", "dmg": 1620, "wr": 51.9, "moe": 3890, "desc": "Колёсная разведывательная машина с высокой максимальной скоростью."}
]

def try_fetch_open_stats():
    try:
        req = urllib.request.Request(
            "https://kttc.ru/wot/ru/top/server/",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
        for tank in TANKS_DB:
            pattern = re.escape(tank["name"]) + r".*?(\d{2}\.\d{2})%.*?(\d{3,4})"
            m = re.search(pattern, html, re.S)
            if m:
                tank["wr"] = float(m.group(1))
                tank["dmg"] = int(m.group(2))
    except Exception as e:
        print("Используем локальную базу:", e)

def main():
    try_fetch_open_stats()
    out = {
        "updated_iso": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tanks": TANKS_DB
    }
    with open("tanks.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
    
