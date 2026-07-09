
from datetime import timedelta
from .normalizer import now_kst, normalize_game, normalize_market

def demo_games(sport="all"):
    now = now_kst()
    data = [
        ("baseball", "MLB", "USA", "LA Dodgers", "Milwaukee Brewers", 220, [("LA Dodgers",1.82),("Milwaukee Brewers",2.05)]),
        ("baseball", "KBO", "KR", "LG Twins", "KIA Tigers", 260, [("KIA Tigers",2.12),("LG Twins",1.76)]),
        ("baseball", "NPB", "JP", "Yomiuri Giants", "Hanshin Tigers", 310, [("Hanshin Tigers",2.18),("Yomiuri Giants",1.70)]),
        ("football", "친선경기", "INT", "Japan", "South Korea", 300, [("South Korea",2.45),("Japan",2.70)]),
        ("football", "EPL", "UK", "Arsenal", "Chelsea", 360, [("Arsenal",1.78),("Chelsea",4.25)]),
    ]
    games = []
    for sp, league, country, home, away, mins, odds in data:
        if sport != "all" and sport != sp:
            continue
        mtype = "1X2" if sp == "football" else "Moneyline"
        markets = [normalize_market(p, o, mtype, "Demo", "demo") for p,o in odds]
        games.append(normalize_game(sp, "Demo", league, country, home, away, (now+timedelta(minutes=mins)).isoformat(), markets, data_quality="demo"))
    return games
