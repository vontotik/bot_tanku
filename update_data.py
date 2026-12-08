import json
import os
from datetime import datetime
import urllib.request

APP_ID = os.environ.get("LESTA_APP_ID", "")
URL = f"https://api.tanki.su/wot/encyclopedia/vehicles/?application_id={APP_ID}&tier=10,11&fields=tank_id,name,tier,type,nation,description,images"

NATIONS = {
    "ussr": "СССР", "germany": "Германия", "usa": "США", "france": "Франция",
    "uk": "Великобритания", "china": "Китай", "japan": "Япония",
    "czech": "Чехословакия", "sweden": "Швеция", "poland": "Польша", "italy": "Италия"
}

def main():
    if not APP_ID:
        print("LESTA_APP_ID не задан, пропускаем обновление.")
        return

    # Загружаем прошлые данные, чтобы сохранить статистику (dmg, wr, moe)
    old_stats = {}
    if os.path.exists("tanks.json"):
        with open("tanks.json", "r", encoding="utf-8") as f:
            for item in json.load(f).get("tanks", []):
                old_stats[item["tank_id"]] = item

    req = urllib.request.urlopen(URL, timeout=20)
    payload = json.loads(req.read().decode("utf-8"))
    vehicles = payload.get("data", {})

    result = []
    for tid_str, v in vehicles.items():
        if not v:
            continue
        tid = int(tid_str)
        prev = old_stats.get(tid, {})
        result.append({
            "tank_id": tid,
            "name": v.get("name"),
            "tier": v.get("tier"),
            "type": v.get("type"),
            "nation": NATIONS.get(v.get("nation"), v.get("nation")),
            "icon": v.get("images", {}).get("big_icon", ""),
            "desc": v.get("description", ""),
            # Сюда можно подставлять парсинг KTTC; пока сохраняем значения из базы
            "dmg": prev.get("dmg", 0),
            "wr": prev.get("wr", 0),
            "moe": prev.get("moe", 0)
        })

    out = {
        "updated_at": datetime.utcnow().strftime("%d.%m.%Y"),
        "tanks": result
    }
    with open("tanks.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Сохранено танков: {len(result)}")

if __name__ == "__main__":
    main()
