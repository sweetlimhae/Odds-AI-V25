
import re, json
from bs4 import BeautifulSoup
from .normalizer import normalize_game, normalize_market, safe_float, clean_name, now_kst

def _json_roots(html):
    roots = []
    soup = BeautifulSoup(html, "html.parser")
    for s in soup.find_all("script"):
        text = (s.string or s.get_text() or "").strip()
        if not text:
            continue
        if s.get("type") == "application/json" or s.get("id") in ("__NEXT_DATA__", "__NUXT_DATA__"):
            try:
                roots.append(json.loads(text))
            except Exception:
                pass
        # 단순 window state 추출
        for marker in ["window.__INITIAL_STATE__=", "__INITIAL_STATE__=", "window.__NUXT__=", "__NUXT__="]:
            if marker in text:
                part = text.split(marker, 1)[1].strip().rstrip(";")
                try:
                    roots.append(json.loads(part))
                except Exception:
                    pass
    return roots

def _walk(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)

def _val(d, names):
    lower = {str(k).lower(): k for k in d.keys()}
    for name in names:
        k = lower.get(name.lower())
        if k is not None:
            v = d.get(k)
            if isinstance(v, dict):
                return v.get("name") or v.get("title") or v.get("label")
            return v
    return None

def parse_json_games(html, sport, source):
    games, seen = [], set()
    for root in _json_roots(html):
        for d in _walk(root):
            if not isinstance(d, dict):
                continue
            home = _val(d, ["home", "home_team", "homeTeam", "home_name", "homeName", "participant1", "team1"])
            away = _val(d, ["away", "away_team", "awayTeam", "away_name", "awayName", "participant2", "team2"])
            league = _val(d, ["league", "competition", "tournament", "category", "leagueName", "competitionName"])
            start = _val(d, ["start_time", "startTime", "commence_time", "date", "time", "startDate", "kickoff"])
            if not home or not away:
                continue
            home, away = clean_name(home), clean_name(away)
            if not home or not away or home.lower() == away.lower():
                continue

            markets = []
            for node in _walk(d):
                if not isinstance(node, dict):
                    continue
                price = node.get("odds") or node.get("price") or node.get("decimal") or node.get("odd") or node.get("value")
                price = safe_float(price)
                if not (1.01 <= price <= 50):
                    continue
                pick = node.get("pick") or node.get("name") or node.get("team") or node.get("label") or node.get("outcome") or node.get("selection")
                if isinstance(pick, dict):
                    pick = pick.get("name") or pick.get("label")
                if not pick:
                    continue
                mtype = node.get("market") or node.get("type") or ("1X2" if sport == "football" else "Moneyline")
                book = node.get("bookmaker") or node.get("book") or source
                markets.append(normalize_market(pick, price, mtype, book, source))

            if not markets:
                continue
            key = (sport, home.lower(), away.lower(), str(start))
            if key in seen:
                continue
            seen.add(key)
            games.append(normalize_game(sport, source, str(league or source), "-", home, away, start or now_kst().isoformat(), markets, data_quality="json"))
    return games

def parse_text_games(html, sport, source):
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text("\n", strip=True)
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    joined = " ".join(lines)
    games, seen = [], set()

    patterns = [
        r'([A-Za-z가-힣0-9 ._\-]{2,45})\s+(?:vs|v|VS)\s+([A-Za-z가-힣0-9 ._\-]{2,45})',
        r'([A-Za-z가-힣0-9 ._\-]{2,45})\s+-\s+([A-Za-z가-힣0-9 ._\-]{2,45})',
    ]
    for pat in patterns:
        for m in re.finditer(pat, joined):
            home, away = clean_name(m.group(1)), clean_name(m.group(2))
            if not home or not away or home.lower() == away.lower():
                continue
            chunk = joined[max(0, m.start()-160):m.end()+220]
            odds = [safe_float(x) for x in re.findall(r'\b(?:[1-9]|[1-4][0-9])\.\d{2}\b', chunk)]
            odds = [x for x in odds if 1.01 <= x <= 50]
            if not odds:
                continue
            key = (home.lower(), away.lower())
            if key in seen:
                continue
            seen.add(key)
            mtype = "1X2" if sport == "football" else "Moneyline"
            markets = [normalize_market(home, odds[0], mtype, source, source)]
            if len(odds) >= 2:
                # 축구 3way면 두 번째가 Draw일 수 있지만 텍스트 구조 불확실. away로 우선 매핑
                markets.append(normalize_market(away, odds[1], mtype, source, source))
            games.append(normalize_game(sport, source, source, "-", home, away, now_kst().isoformat(), markets, data_quality="text"))
    return games[:80]

def parse_table_games(html, sport, source):
    games = parse_json_games(html, sport, source)
    if games:
        return games
    return parse_text_games(html, sport, source)
