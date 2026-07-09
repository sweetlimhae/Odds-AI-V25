
from .config import SOURCES, SPORT_URL_MAP
from .http_client import get
from .generic_parser import parse_table_games

def fetch_source(source_key, sport="all"):
    cfg = SOURCES[source_key]
    sports = SPORT_URL_MAP.get(sport, [sport])
    games, excluded = [], []

    for sp in sports:
        url = cfg["urls"].get(sp)
        if not url:
            continue
        try:
            res = get(url)
            if res.status_code != 200:
                excluded.append({"source": source_key, "sport": sp, "reason": f"응답 {res.status_code}"})
                continue
            parsed = parse_table_games(res.text, sp, source_key)
            if not parsed:
                excluded.append({"source": source_key, "sport": sp, "reason": "requests 파싱 실패 또는 경기/배당 없음"})
            games.extend(parsed)
        except Exception as e:
            excluded.append({"source": source_key, "sport": sp, "reason": f"요청 실패: {e}"})
    return games, excluded
