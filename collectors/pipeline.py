
import os
from .sources import fetch_source
from .demo import demo_games
from .tracker import apply_odds_tracking
from .config import FOOTBALL_BLOCK, BASEBALL_BLOCK
from .normalizer import valid_start_time, start_in_minutes, format_kst

SOURCE_ORDER = ["betexplorer", "sofascore", "bmbets"]

def exclusion_reason(game, market=None, requested_sport="all"):
    sport = str(game.get("sport","")).lower()
    text = f"{game.get('league','')} {game.get('home','')} {game.get('away','')}".lower()

    if requested_sport and requested_sport not in ("all", sport):
        return f"선택 종목({requested_sport})과 실제 종목({sport}) 불일치"

    if sport == "baseball":
        if any(w in text for w in BASEBALL_BLOCK):
            return "야구가 아닌 팀명/리그명 감지"
        if market:
            mtype = str(market.get("type","")).lower()
            pick = str(market.get("pick","")).lower()
            if mtype in ("1x2", "draw") or pick in ("x", "draw", "무승부"):
                return "야구에는 1X2/X/Draw 마켓 없음"

    if sport == "football":
        if any(w in text for w in FOOTBALL_BLOCK):
            return "축구 제외 기준: 3부 이하/유소년/리저브"
    return None

def dedupe_games(games):
    best = {}
    for g in games:
        key = (g.get("sport"), str(g.get("home","")).lower(), str(g.get("away","")).lower())
        if key not in best or len(g.get("markets",[])) > len(best[key].get("markets",[])):
            best[key] = g
    return list(best.values())

def clean_games(games, sport="all"):
    clean, excluded = [], []
    min_m = int(os.getenv("MIN_START_MINUTES", "0"))
    max_m = int(os.getenv("MAX_START_MINUTES", "1440"))

    for g in dedupe_games(games):
        if not valid_start_time(g.get("starts_at"), min_m, max_m):
            continue
        r = exclusion_reason(g, requested_sport=sport)
        if r:
            excluded.append({"source": g.get("source"), "sport": g.get("sport"), "league": g.get("league"), "game": f"{g.get('home')} vs {g.get('away')}", "reason": r})
            continue

        markets = []
        for m in g.get("markets", []):
            mr = exclusion_reason(g, m, sport)
            if mr:
                excluded.append({"source": g.get("source"), "sport": g.get("sport"), "league": g.get("league"), "game": f"{g.get('home')} vs {g.get('away')}", "pick": m.get("pick"), "reason": mr})
            else:
                markets.append(m)

        if not markets:
            excluded.append({"source": g.get("source"), "sport": g.get("sport"), "league": g.get("league"), "game": f"{g.get('home')} vs {g.get('away')}", "reason": "분석 가능한 배당 없음"})
            continue

        g["markets"] = markets
        g["start_in_minutes"] = start_in_minutes(g.get("starts_at"))
        g["kst_time"] = format_kst(g.get("starts_at"))
        clean.append(g)
    return clean, excluded

def collect_games(sport="all"):
    all_games, all_excluded, sources = [], [], []

    for source in SOURCE_ORDER:
        games, ex = fetch_source(source, sport)
        all_games.extend(games)
        all_excluded.extend(ex)
        sources.append({"name": source, "count": len(games), "status": "enabled" if games else "empty_or_failed"})

    mode = "live_requests"
    notice = "API/Playwright 없이 멀티 소스 requests 수집기 사용 중"

    if not all_games or os.getenv("FORCE_DEMO","0") == "1":
        all_games = demo_games(sport)
        mode = "demo"
        notice = "실시간 수집 실패 또는 경기 없음. 데모 데이터 사용 중"
        sources.append({"name": "Demo", "count": len(all_games), "status": "fallback"})

    clean, ex2 = clean_games(all_games, sport)
    all_excluded.extend(ex2)

    if not clean and os.getenv("ALLOW_DEMO_FALLBACK","1") == "1":
        clean, ex3 = clean_games(demo_games(sport), sport)
        all_excluded.extend(ex3)
        mode = "demo"
        notice = "수집은 되었지만 분석 가능 경기가 없어 데모 데이터 사용 중"
        sources.append({"name": "Demo", "count": len(clean), "status": "fallback_after_no_priced_games"})

    clean = apply_odds_tracking(clean)
    return clean, all_excluded, {"mode": mode, "notice": notice, "sources": sources}
