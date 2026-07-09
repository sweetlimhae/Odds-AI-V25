
import json
from pathlib import Path
from datetime import datetime, timezone

STORE = Path("data/odds_history.json")
STORE.parent.mkdir(parents=True, exist_ok=True)

def _load():
    if not STORE.exists():
        return {}
    try:
        return json.loads(STORE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def _save(data):
    STORE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def key_for(game, market):
    return "|".join([
        str(game.get("sport")),
        str(game.get("league")),
        str(game.get("home")),
        str(game.get("away")),
        str(market.get("pick")),
        str(market.get("type")),
    ]).lower()

def apply_odds_tracking(games):
    data = _load()
    now = datetime.now(timezone.utc).isoformat()

    for g in games:
        for m in g.get("markets", []):
            k = key_for(g, m)
            current = float(m.get("odds") or 0)
            hist = data.get(k, [])
            if not hist:
                m["tracking_status"] = "NEW"
                m["first_seen_odds"] = current
                m["movement_pct"] = 0
            else:
                first = float(hist[0].get("odds") or current)
                m["first_seen_odds"] = first
                if first:
                    pct = round(((first - current) / first) * 100, 2)
                else:
                    pct = 0
                m["movement_pct"] = pct
                if pct >= 4:
                    m["tracking_status"] = "🔴 급락"
                elif pct <= -4:
                    m["tracking_status"] = "🟢 급상승"
                elif pct >= 1.5:
                    m["tracking_status"] = "⭐ Sharp 진입"
                else:
                    m["tracking_status"] = "보통"

            if not hist or hist[-1].get("odds") != current:
                hist.append({"time": now, "odds": current})
                data[k] = hist[-50:]

    _save(data)
    return games
