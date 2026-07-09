
SOURCES = {
    "betexplorer": {
        "base": "https://www.betexplorer.com",
        "urls": {
            "football": "https://www.betexplorer.com/football/",
            "baseball": "https://www.betexplorer.com/baseball/",
            "basketball": "https://www.betexplorer.com/basketball/",
            "ice-hockey": "https://www.betexplorer.com/hockey/",
        }
    },
    "sofascore": {
        "base": "https://www.sofascore.com",
        "urls": {
            "football": "https://www.sofascore.com/football",
            "baseball": "https://www.sofascore.com/baseball",
            "basketball": "https://www.sofascore.com/basketball",
            "ice-hockey": "https://www.sofascore.com/ice-hockey",
        }
    },
    "bmbets": {
        "base": "https://www.bmbets.com",
        "urls": {
            "football": "https://www.bmbets.com/matches/football/",
            "baseball": "https://www.bmbets.com/matches/baseball",
            "basketball": "https://www.bmbets.com/matches/basketball",
            "volleyball": "https://www.bmbets.com/matches/volleyball",
            "ice-hockey": "https://www.bmbets.com/matches/ice-hockey",
            "american-football": "https://www.bmbets.com/matches/american-football/",
        }
    },
}

BASEBALL_ALLOW = ["mlb", "kbo", "npb", "korea", "japan", "usa", "major league", "korean", "nippon"]
BASEBALL_BLOCK = ["sidama", "welwalo", "adigrat", "soccer", "football", "premier", "liga", "serie", "bundesliga"]

FOOTBALL_ALLOW_HINTS = [
    "premier league", "championship", "la liga", "segunda", "serie a", "serie b",
    "bundesliga", "2. bundesliga", "ligue 1", "ligue 2", "j1", "j2", "k league",
    "k리그", "mls", "cup", "fa cup", "league cup", "copa", "dfb", "uefa", "afc",
    "champions league", "europa", "conference", "world cup", "friendly", "friendlies",
    "nations league", "national", "international"
]

FOOTBALL_BLOCK = [
    "u17", "u18", "u19", "u20", "u21", "u23",
    "youth", "reserve", "reserves", "academy",
    "3rd", "third", "serie c", "liga 3", "regional", "amateur"
]

SPORT_URL_MAP = {
    "all": ["football", "baseball", "basketball", "ice-hockey"],
    "football": ["football"],
    "baseball": ["baseball"],
    "basketball": ["basketball"],
    "ice-hockey": ["ice-hockey"],
    "volleyball": ["volleyball"],
    "american-football": ["american-football"],
}
