
import json
import statistics
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

DESTINATIONS = [
    {"id": "tirana", "city": "Tirana", "country": "Albania", "wiki": "Tirana", "cat": "culture"},
    {"id": "kotor", "city": "Kotor", "country": "Montenegro", "wiki": "Kotor", "cat": "coast"},
    {"id": "tromso", "city": "Tromsø", "country": "Norway", "wiki": "Tromsø", "cat": "nature"},
    {"id": "kanazawa", "city": "Kanazawa", "country": "Japan", "wiki": "Kanazawa", "cat": "culture"},
    {"id": "dolomites", "city": "Dolomites", "country": "Italy", "wiki": "Dolomites", "cat": "alpine"},
    {"id": "oaxaca", "city": "Oaxaca", "country": "Mexico", "wiki": "Oaxaca", "cat": "culture"},
    {"id": "madeira", "city": "Madeira", "country": "Portugal", "wiki": "Madeira", "cat": "coast"},
    {"id": "tbilisi", "city": "Tbilisi", "country": "Georgia", "wiki": "Tbilisi", "cat": "culture"},
    {"id": "lisbon", "city": "Lisbon", "country": "Portugal", "wiki": "Lisbon", "cat": "coast"},
    {"id": "kyoto", "city": "Kyoto", "country": "Japan", "wiki": "Kyoto", "cat": "culture"},
    {"id": "banff", "city": "Banff", "country": "Canada", "wiki": "Banff", "cat": "alpine"},
    {"id": "santorini", "city": "Santorini", "country": "Greece", "wiki": "Santorini", "cat": "coast"},
    {"id": "queenstown", "city": "Queenstown", "country": "New Zealand", "wiki": "Queenstown,_New_Zealand", "cat": "alpine"},
    {"id": "tallinn", "city": "Tallinn", "country": "Estonia", "wiki": "Tallinn", "cat": "culture"},
    {"id": "lofoten", "city": "Lofoten", "country": "Norway", "wiki": "Lofoten", "cat": "nature"},
    {"id": "udaipur", "city": "Udaipur", "country": "India", "wiki": "Udaipur", "cat": "culture"},
    {"id": "florianopolis", "city": "Florianópolis", "country": "Brazil", "wiki": "Florianópolis", "cat": "coast"},
    {"id": "chamonix", "city": "Chamonix", "country": "France", "wiki": "Chamonix", "cat": "alpine"},
    {"id": "jeju", "city": "Jeju Island", "country": "South Korea", "wiki": "Jeju_Island", "cat": "nature"},
    {"id": "faroe", "city": "Faroe Islands", "country": "Denmark", "wiki": "Faroe_Islands", "cat": "nature"},
    {"id": "seville", "city": "Seville", "country": "Spain", "wiki": "Seville", "cat": "culture"},
    {"id": "zermatt", "city": "Zermatt", "country": "Switzerland", "wiki": "Zermatt", "cat": "alpine"},
    {"id": "colmar", "city": "Colmar", "country": "France", "wiki": "Colmar", "cat": "culture"},
    {"id": "azores", "city": "Azores", "country": "Portugal", "wiki": "Azores", "cat": "nature"},
    {"id": "tokyo", "city": "Tokyo", "country": "Japan", "wiki": "Tokyo", "cat": "culture"},
]

HEADERS = {"User-Agent": "TrendVoyageBot/1.0 (https://github.com/trendvoyage)"}

def fetch_daily_views(project, article, start_str, end_str):
    encoded = urllib.parse.quote(article, safe="")
    url = (
        f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
        f"{project}/all-access/user/{encoded}/daily/{start_str}/{end_str}"
    )
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return [item["views"] for item in data.get("items", [])]
    except Exception:
        return []

def main():
    end_dt = datetime.now(timezone.utc) - timedelta(days=1)
    start_dt = end_dt - timedelta(days=34)
    start_str = start_dt.strftime("%Y%m%d")
    end_str = end_dt.strftime("%Y%m%d")

    results = []
    for dest in DESTINATIONS:
        wp_views = fetch_daily_views("en.wikipedia", dest["wiki"], start_str, end_str)
        wv_views = fetch_daily_views("en.wikivoyage", dest["wiki"], start_str, end_str)
        if len(wp_views) < 14:
            continue

        baseline_28 = wp_views[:-7] or wp_views
        recent_7 = wp_views[-7:]
        avg28d = max(100, round(statistics.mean(baseline_28)))
        med7d = round(statistics.median(recent_7))

        wv_recent = sum(wv_views[-7:]) if wv_views else 0
        wp_recent = sum(recent_7)
        wv_share = round(min(0.65, max(0.15, (wv_recent * 4) / max(1, wp_recent + wv_recent * 4))), 2)

        results.append({
            **dest,
            "avg28d": avg28d,
            "daily7d": recent_7,
            "med7d": med7d,
            "wvShare": wv_share,
        })

    payload = {
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "Wikimedia & Wikivoyage Pageviews API",
        "destinations": results,
    }

    with open("trends.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
