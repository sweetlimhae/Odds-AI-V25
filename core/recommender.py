
import math
from collectors.normalizer import safe_float

def game_key(p): return f"{p.get('sport')}|{p.get('home')}|{p.get('away')}|{p.get('starts_at')}"
def score(p): return (safe_float(p.get("confidence")),safe_float(p.get("ai_edge")),safe_float(p.get("ev")),safe_float(p.get("sharp_score")))
def one_pick_per_game(picks):
    best={}
    for p in picks:
        k=game_key(p)
        if k not in best or score(p)>score(best[k]):best[k]=p
    return sorted(best.values(),key=score,reverse=True)
def combo_stats(t,picks):
    total=math.prod([safe_float(p.get("odds"),1) for p in picks])
    avg=lambda k: sum(safe_float(p.get(k)) for p in picks)/len(picks)
    if t=="안정형": stake,risk,reasons="추천 비중 3~5%","낮음",["AI 신뢰도 높음","중복 경기 없음"]
    elif t=="평균형": stake,risk,reasons="추천 비중 1~3%","보통",["균형형 2폴더","EV 양수 위주"]
    else: stake,risk,reasons="소액 도전 0.5~1.5%","높음",["Value Bet/역배 가치 중심","고배당 도전형"]
    return {"type":t,"folder_size":2,"total_odds":round(total,2),"avg_confidence":round(avg("confidence"),1),"avg_ev":round(avg("ev"),2),"avg_kelly":round(avg("kelly"),2),"avg_edge":round(avg("ai_edge"),2),"risk":risk,"stake_guide":stake,"reasons":reasons,"picks":picks}
def select_two(cands,used):
    sel=[]
    for p in cands:
        k=game_key(p)
        if k in used: continue
        sel.append(p); used.add(k)
        if len(sel)==2:return sel
    for p in sel: used.discard(game_key(p))
    return None
def build_recommendations(raw):
    unique=one_pick_per_game([p for p in raw if p["decision"]!="NO_BET" and safe_float(p.get("ev"))>=0])
    top5=unique[:5]; used=set(); combos=[]
    groups=[
        ("안정형",[p for p in unique if p["confidence"]>=90 and p["ev"]>=3 and p["kelly"]>=2 and p["risk"]=="low"]),
        ("평균형",[p for p in unique if 80<=p["confidence"]<90 and p["ev"]>=0 and p["risk"] in ("low","medium")]),
        ("도전형",[p for p in unique if p["ev"]>=1 and p["ai_edge"]>=1 and (p["odds"]>=2.05 or p.get("is_value_bet") or p.get("is_underdog_value"))]),
    ]
    for name,cands in groups:
        s=select_two(cands,used)
        if s: combos.append(combo_stats(name,s))
    return combos,top5,len(combos)==0
