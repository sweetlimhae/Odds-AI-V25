
from datetime import datetime, timezone, timedelta
import re

KST = timezone(timedelta(hours=9))

def safe_float(v, default=0.0):
    try:
        if v is None:
            return default
        return float(str(v).replace(",", "").strip())
    except Exception:
        return default

def now_kst():
    return datetime.now(KST)

def parse_time_to_iso(text):
    if not text:
        return now_kst().isoformat()
    s = str(text).strip()
    if "T" in s and "-" in s:
        return s
    today = now_kst()
    m = re.search(r'(\d{1,2})[:.](\d{2})', s)
    if m:
        hour, minute = int(m.group(1)), int(m.group(2))
        dt = today.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if dt < today:
            dt = dt + timedelta(days=1)
        return dt.isoformat()
    # BetExplorer 날짜형 09.07. 18:00
    m = re.search(r'(\d{1,2})\.(\d{1,2})\.\s*(\d{1,2})[:.](\d{2})', s)
    if m:
        day, month, hour, minute = map(int, m.groups())
        dt = today.replace(month=month, day=day, hour=hour, minute=minute, second=0, microsecond=0)
        return dt.isoformat()
    return today.isoformat()

def iso_to_dt(value):
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except Exception:
        return None

def start_in_minutes(starts_at):
    dt = iso_to_dt(starts_at)
    if not dt:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=KST)
    return int((dt.astimezone(timezone.utc) - datetime.now(timezone.utc)).total_seconds() // 60)

def format_kst(starts_at):
    dt = iso_to_dt(starts_at)
    if not dt:
        return "-"
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=KST)
    return dt.astimezone(KST).strftime("%m/%d %H:%M")

def valid_start_time(starts_at, min_minutes=0, max_minutes=1440):
    mins = start_in_minutes(starts_at)
    return mins is not None and min_minutes <= mins <= max_minutes

def implied_open_proxy(current, market_avg=0):
    current = safe_float(current)
    market_avg = safe_float(market_avg)
    if market_avg > 1:
        return round(market_avg * 1.025, 2)
    if current > 1:
        return round(current * 1.025, 2)
    return 0

def normalize_market(pick, odds, market_type, bookmaker, source, open_odds=None):
    odds = safe_float(odds)
    open_odds = safe_float(open_odds) or implied_open_proxy(odds, 0)
    return {
        "pick": str(pick).strip(),
        "type": str(market_type or "Moneyline"),
        "odds": odds,
        "open_odds": open_odds,
        "pinnacle_odds": odds if "pinnacle" in str(bookmaker).lower() else None,
        "market_avg": odds,
        "bookmaker": str(bookmaker or source),
        "is_pinnacle": "pinnacle" in str(bookmaker).lower(),
        "source": source,
    }

def normalize_game(sport, source, league, country, home, away, starts_at, markets, **extra):
    iso = parse_time_to_iso(starts_at)
    return {
        "sport": sport,
        "source": source,
        "league": league or source,
        "league_key": league or source,
        "country": country or "-",
        "home": str(home).strip(),
        "away": str(away).strip(),
        "starts_at": iso,
        "kst_time": format_kst(iso),
        "start_in_minutes": start_in_minutes(iso),
        "markets": markets,
        **extra,
    }

def clean_name(name):
    s = str(name or "").strip()
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'^\d+[:.]\d+\s*', '', s)
    return s.strip(" -|")
