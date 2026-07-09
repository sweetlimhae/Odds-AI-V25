
from collectors.normalizer import safe_float

def drop_rate(o,c):
    o=safe_float(o); c=safe_float(c)
    return round(((o-c)/o)*100,2) if o>0 and c>0 else 0

def implied_probability(odds):
    odds=safe_float(odds)
    return round((1/odds)*100,2) if odds>0 else 0

def realistic_probability(score):
    score=safe_float(score)
    return min(.72,max(.45,score/135)) if score>0 else 0

def ev_percent(score, odds):
    odds=safe_float(odds)
    return round((realistic_probability(score)*odds-1)*100,2) if odds>1 else 0

def kelly_percent(score, odds):
    odds=safe_float(odds)
    if odds<=1: return 0
    p=realistic_probability(score); b=odds-1
    return round(max(0,min((((b*p)-(1-p))/b)*100,15)),2)

def sharp_component(open_odds,current,pinnacle,avg,m):
    d=drop_rate(open_odds,current); s=0
    if d>=6:s+=25
    elif d>=4:s+=18
    elif d>=2:s+=10
    elif d>=.8:s+=5
    if str(m.get("tracking_status","")).startswith("🔴"): s+=8
    if "Sharp" in str(m.get("tracking_status","")): s+=6
    pin=safe_float(pinnacle); avg=safe_float(avg); cur=safe_float(current)
    if pin and avg and pin<avg:s+=16
    elif pin and avg and pin<=avg*1.01:s+=8
    if pin and cur and abs(pin-cur)/cur<.015:s+=6
    if m.get("is_pinnacle"):s+=10
    return max(0,min(45,round(s,1)))

def steam_component(o,c,m=None):
    d=drop_rate(o,c)
    base = 22 if d>=8 else 16 if d>=5 else 10 if d>=3 else 4 if d>=1 else 0
    if m and str(m.get("tracking_status","")).startswith("🔴"): base += 6
    return min(24, base)

def clv_component(c,p,a):
    c=safe_float(c); p=safe_float(p); a=safe_float(a); s=0
    if p and a and p<a:s+=12
    if c and a and c>=a:s+=8
    if p and c and c>=p:s+=6
    return min(24,s)

def value_gap_component(o,a):
    o=safe_float(o); a=safe_float(a)
    if o<=1 or a<=1:return 0
    g=((o-a)/a)*100
    return 18 if g>=5 else 13 if g>=3 else 8 if g>=1.5 else 4 if g>=.5 else -10 if g<=-3 else 0

def risk_level(score,ev,kelly,d,edge):
    if score>=86 and ev>=2 and kelly>0 and d>=1 and edge>=2:return "low"
    if score>=76 and ev>=-1 and edge>=-1:return "medium"
    return "high"

def confidence_score(score,ev,kelly,risk,edge):
    c=safe_float(score)
    c += 6 if edge>=8 else 3 if edge>=4 else -8 if edge<0 else 0
    c += 5 if ev>=8 else 2 if ev>=3 else -8 if ev<-3 else 0
    c += 3 if kelly>=5 else -4 if kelly<=0 else 0
    c += 4 if risk=="low" else -10 if risk=="high" else 0
    return int(max(0,min(99,round(c))))

def decision(conf,ev,kelly,edge,risk):
    if risk=="high" or ev<-3 or edge<-2:return "NO_BET"
    if conf>=88 and ev>=3 and kelly>0 and edge>=3:return "BET"
    if conf>=76 and ev>=0 and edge>=0:return "WATCH"
    return "NO_BET"

def grade(conf,dec):
    if dec=="NO_BET":return "No Bet"
    return "★★★★★ 강추천" if conf>=92 else "★★★★ 추천" if conf>=85 else "★★★ 관찰"

def analyze_market(g,m):
    odds=safe_float(m.get("odds")); open_odds=safe_float(m.get("open_odds")); pin=safe_float(m.get("pinnacle_odds")); avg=safe_float(m.get("market_avg"))
    d=drop_rate(open_odds,odds); sharp=sharp_component(open_odds,odds,pin,avg,m); steam=steam_component(open_odds,odds,m); clv=clv_component(odds,pin,avg); val=value_gap_component(odds,avg)
    score=int(max(0,min(99,round(38+sharp+steam+clv+val))))
    ai_prob=round(realistic_probability(score)*100,2); market_prob=implied_probability(odds); edge=round(ai_prob-market_prob,2)
    ev=ev_percent(score,odds); kelly=kelly_percent(score,odds); risk=risk_level(score,ev,kelly,d,edge); conf=confidence_score(score,ev,kelly,risk,edge); dec=decision(conf,ev,kelly,edge,risk)
    pattern=None
    if d>=2 and sharp>=20 and ev>0 and edge>0:
        pattern="🔥 Away Sharp Pick" if str(g.get("away","")).lower() in str(m.get("pick","")).lower() else "🔥 Sharp Pick"
    if m.get("tracking_status") in ["🔴 급락", "⭐ Sharp 진입"] and ev > 0:
        pattern = pattern or "⭐ Sharp 진입"
    reasons=[]
    if pattern: reasons.append(pattern)
    if m.get("tracking_status"): reasons.append(f"배당추적: {m.get('tracking_status')}")
    if m.get("is_pinnacle"): reasons.append("Pinnacle 기준 배당")
    if d>=1: reasons.append("배당 하락 감지")
    if sharp>=25: reasons.append("Sharp Money")
    if steam>=10: reasons.append("Steam Move")
    if clv>=14: reasons.append("CLV 기대")
    if val>=8: reasons.append("시장 평균 대비 가치")
    if ev>0: reasons.append("EV 양호")
    if not reasons: reasons=["관찰 필요"]
    return {
        "sport":g.get("sport"),"source":g.get("source"),"league":g.get("league"),"country":g.get("country"),"home":g.get("home"),"away":g.get("away"),"game":f"{g.get('league')} {g.get('home')} vs {g.get('away')}",
        "starts_at":g.get("starts_at"),"kst_time":g.get("kst_time"),"start_in_minutes":g.get("start_in_minutes"),"type":m.get("type"),"pick":m.get("pick"),"bookmaker":m.get("bookmaker"),
        "odds":odds,"open_odds":open_odds,"pinnacle_odds":pin,"market_avg":avg,"first_seen_odds":m.get("first_seen_odds"),"movement_pct":m.get("movement_pct"),"tracking_status":m.get("tracking_status"),
        "drop_rate":d,"market_probability":market_prob,"ai_probability":ai_prob,"ai_edge":edge,"score":score,"confidence":conf,
        "ev":ev,"kelly":kelly,"sharp_score":sharp,"steam_score":steam,"clv_score":clv,"value_score":val,"risk":risk,"decision":dec,"grade":grade(conf,dec),"pattern_tag":pattern,
        "confidence_icon":"🟢 강력추천" if dec=="BET" and conf>=90 else "🟡 관찰" if dec!="NO_BET" else "🔴 배팅금지","is_value_bet":ev>=3 and edge>=2,"is_underdog_value":odds>=2.05 and ev>0 and edge>0,"reasons":reasons
    }

def analyze_games(games):
    picks=[]
    for g in games or []:
        for m in g.get("markets",[]):
            if safe_float(m.get("odds"))>1:picks.append(analyze_market(g,m))
    return sorted(picks,key=lambda p:(p["decision"]=="BET",p["confidence"],p["ev"],p["sharp_score"]),reverse=True)
