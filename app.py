
from flask import Flask, jsonify, render_template, request
from datetime import datetime, timezone, timedelta
from collectors.pipeline import collect_games
from core.analyzer import analyze_games
from core.recommender import build_recommendations
import os

app = Flask(__name__, template_folder="templates", static_folder="static")
KST = timezone(timedelta(hours=9))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "odds-ai-v25-no-api", "time_kst": datetime.now(KST).isoformat()})

@app.route("/api/live-games")
def live_games():
    sport = request.args.get("sport", "all")
    games, excluded, meta = collect_games(sport)
    return jsonify({
        "mode": meta["mode"],
        "notice": meta["notice"],
        "sources": meta["sources"],
        "count": len(games),
        "excluded_count": len(excluded),
        "games": games,
        "excluded": excluded[:200],
    })

@app.route("/api/recommendations")
def recommendations():
    sport = request.args.get("sport", "all")
    games, excluded, meta = collect_games(sport)
    picks = analyze_games(games)
    combos, top5, no_bet = build_recommendations(picks)

    return jsonify({
        "mode": meta["mode"],
        "notice": meta["notice"],
        "sources": meta["sources"],
        "summary": {
            "total_games": len(games),
            "total_picks": len(picks),
            "top_pick_count": len(top5),
            "recommendation_count": len(combos),
            "excluded_count": len(excluded),
            "mode": meta["mode"],
            "no_bet": no_bet,
            "message": "추천 가능" if not no_bet else "조건에 맞는 2폴더 조합이 없습니다.",
        },
        "top_picks": top5,
        "combos": combos,
        "excluded": excluded[:200],
    })

@app.route("/<path:path>")
def catch_all(path):
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
