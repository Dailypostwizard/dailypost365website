# =====================================================================
# DAILYPOST365 - V112.0 WORLD-CLASS MULTI-PAGE STATIC SITE GENERATOR
# FOUNDER: SUMESH MULLATH (100% INDEPENDENT SOLO INITIATIVE)
# ARCHITECTURE: 9 DEDICATED SEO HUB PAGES | ZERO TAILWIND CDN JIT
#               100% OFFICIAL APPROVED FREE APIS | UAE LEGAL COMPLIANT
#               INTERACTIVE 3D OIL & GAS PLANT | VIDEO-SITEMAP + SEARCH
# =====================================================================

import github
from github import Auth
import os
import re
import requests
import json
import hashlib
import html as html_lib
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone


def load_local_env():
    """Safely load key=value pairs from local .env without ever printing secrets."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(env_path):
        return
    try:
        with open(env_path, "r", encoding="utf-8") as ef:
            for raw_line in ef:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and k not in os.environ:
                    os.environ[k] = v
    except Exception:
        pass


load_local_env()

def load_github_token():
    """Load GitHub token cleanly: env in GitHub Actions, local .github/github token.txt first on desktop."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        return os.environ.get("GITHUB_TOKEN", "").strip()
    token_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".github", "github token.txt")
    if os.path.exists(token_path):
        try:
            with open(token_path, "r", encoding="utf-8") as tf:
                for line in tf:
                    tok = line.strip()
                    if tok:
                        return tok
        except Exception:
            pass
    return os.environ.get("GITHUB_TOKEN", "").strip()


# ========================================
# CONFIGURATION (100% OFFICIAL FREE APIS, ZERO HARDCODED SECRETS)
# ========================================
TOKEN = load_github_token()
CRICAPI_KEY = os.environ.get("CRICAPI_KEY", "").strip()
FOOTBALL_DATA_API_KEY = os.environ.get("FOOTBALL_DATA_API_KEY", "").strip()
COINGECKO_DEMO_API_KEY = os.environ.get("COINGECKO_DEMO_API_KEY", "").strip()
YOUTUBE_API_KEY = os.environ.get("YOUTUBE_API_KEY", "").strip()
ENABLE_BBC_NON_COMMERCIAL_RSS = os.environ.get("ENABLE_BBC_NON_COMMERCIAL_RSS", "true").lower() == "true"

REPO_NAME = "Dailypostwizard/dailypost365website"
SITE_URL = "https://dailypost365.com"
X_PROFILE_URL = "https://x.com/DailyPostW92945"
X_HANDLE = "@DailyPostW92945"
X_ACCOUNT_NAME = "DailyPost365Telemetry"
ENGINE_VERSION = "V113.0-3D-MULTI-MODEL-DAY-NIGHT"
BUILD_UTC = datetime.now(timezone.utc)
BUILD_ISO = BUILD_UTC.strftime("%Y-%m-%dT%H:%M:%SZ")
BUILD_HUMAN_UTC = BUILD_UTC.strftime("%d %b %Y, %H:%M UTC")
USD_TO_AED = 3.6725

# GOOGLE PLAY STORE LAUNCH SLOTS (Paste live Play Store URL once approved & published)
PLAY_STORE_CRICKET_STRATEGY_URL = ""
PLAY_STORE_CRICKET_GAMING_URL = ""


class MasterSanitizer:
    @staticmethod
    def clean(text):
        if not text:
            return ""
        return str(text).replace("<script", "").replace("</script>", "").replace("{{", "").replace("}}", "").strip()

    @staticmethod
    def safe_url(url, fallback="#"):
        u = str(url or "").strip()
        if u.startswith("https://") or u.startswith("http://"):
            return html_lib.escape(u, quote=True)
        return fallback


sanitizer = MasterSanitizer()

# ========================================
# 1. CRYPTO DATA (COINGECKO OFFICIAL DEMO + BINANCE PUBLIC MARKET API)
# ========================================
FALLBACK_CRYPTO = {
    "btc": {"symbol": "BTC", "name": "Bitcoin", "usd": 63170.00, "change_24h": 0.0},
    "eth": {"symbol": "ETH", "name": "Ethereum", "usd": 1778.00, "change_24h": 0.0},
    "sol": {"symbol": "SOL", "name": "Solana", "usd": 73.50, "change_24h": 0.0},
    "sui": {"symbol": "SUI", "name": "Sui", "usd": 0.71, "change_24h": 0.0},
    "bnb": {"symbol": "BNB", "name": "BNB", "usd": 586.00, "change_24h": 0.0},
}


def fetch_crypto_seed():
    data = {k: dict(v) for k, v in FALLBACK_CRYPTO.items()}
    fetched = False
    try:
        symbols = '["BTCUSDT","ETHUSDT","SOLUSDT","SUIUSDT","BNBUSDT"]'
        res = requests.get("https://api.binance.com/api/v3/ticker/24hr", params={"symbols": symbols}, timeout=6)
        if res.status_code == 200:
            for item in res.json():
                sym = item.get("symbol", "").replace("USDT", "").lower()
                if sym in data:
                    price = float(item.get("lastPrice", 0))
                    chg = float(item.get("priceChangePercent", 0))
                    if price > 0:
                        data[sym]["usd"] = price
                        data[sym]["change_24h"] = chg
                        fetched = True
    except Exception:
        pass

    if not fetched:
        try:
            cg_headers = {"x-cg-demo-api-key": COINGECKO_DEMO_API_KEY} if COINGECKO_DEMO_API_KEY else {}
            res = requests.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={"ids": "bitcoin,ethereum,solana,sui,binancecoin", "vs_currencies": "usd", "include_24hr_change": "true"},
                headers=cg_headers,
                timeout=6,
            )
            if res.status_code == 200:
                cg = res.json()
                for cg_id, key in {"bitcoin": "btc", "ethereum": "eth", "solana": "sol", "sui": "sui", "binancecoin": "bnb"}.items():
                    if cg_id in cg and cg[cg_id].get("usd"):
                        data[key]["usd"] = float(cg[cg_id]["usd"])
                        data[key]["change_24h"] = float(cg[cg_id].get("usd_24h_change", 0) or 0)
        except Exception:
            pass

    for v in data.values():
        v["aed"] = round(v["usd"] * USD_TO_AED, 2)
        v["usd_fmt"] = f"${v['usd']:,.2f}"
        sign = "+" if v["change_24h"] >= 0 else ""
        v["chg_fmt"] = f"{sign}{v['change_24h']:.2f}%"
        v["chg_cls"] = "chg-up" if v["change_24h"] >= 0 else "chg-dn"
    return data


def fetch_fear_and_greed():
    """Official Free Alternative.me Crypto Fear & Greed Index API (0 key, commercial-allowed with attribution)."""
    fallback = {"value": None, "classification": "Live Sentiment Syncing", "updated": BUILD_HUMAN_UTC}
    try:
        res = requests.get("https://api.alternative.me/fng/?limit=1", timeout=6)
        if res.status_code == 200:
            items = res.json().get("data", [])
            if items:
                val = int(items[0].get("value", 50))
                cls = str(items[0].get("value_classification", "Neutral")).strip()
                return {"value": val, "classification": cls, "updated": BUILD_HUMAN_UTC}
    except Exception:
        pass
    return fallback


def load_x_feed(base_dir):
    """Load zero-cost local X briefing feed (data/x_feed.json) — avoids X's $100+/mo paid Read API."""
    fp = os.path.join(base_dir, "data", "x_feed.json")
    default_feed = {
        "account_name": X_ACCOUNT_NAME,
        "handle": X_HANDLE,
        "profile_url": X_PROFILE_URL,
        "posts": [],
    }
    if not os.path.exists(fp):
        return default_feed
    try:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return default_feed


def render_x_telemetry_widget(crypto_seed, fng, x_feed):
    """Render live DailyPost365Telemetry X Daily Crypto Briefing Card (0 X API fees, 100% UAE VARA compliant)."""
    btc, eth, sol = crypto_seed["btc"], crypto_seed["eth"], crypto_seed["sol"]
    fng_val = fng.get("value")
    fng_cls = html_lib.escape(str(fng.get("classification", "Sentiment")))
    if fng_val is None:
        fng_badge = '<span style="color:#94a3b8;font-weight:800;">Fear &amp; Greed: Syncing on live build</span>'
    else:
        fng_col = "#ff4757" if fng_val <= 25 else ("#f59e0b" if fng_val <= 45 else ("#38bdf8" if fng_val <= 55 else "#39ff14"))
        fng_badge = f'<span style="color:{fng_col};font-weight:900;">F&amp;G Index: {fng_val}/100 ({fng_cls})</span>'

    posts_html = ""
    for p in (x_feed.get("posts") or [])[:3]:
        lbl = html_lib.escape(str(p.get("label", "DAILY BRIEFING")))
        dt = html_lib.escape(str(p.get("date", "")))
        sm = html_lib.escape(str(p.get("summary", "")))
        purl = sanitizer.safe_url(p.get("url") or X_PROFILE_URL, X_PROFILE_URL)
        tags = " ".join(f'<span style="color:#38bdf8;font-weight:700;">{html_lib.escape(str(t))}</span>' for t in (p.get("tags") or [])[:5])
        posts_html += (
            f'<div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.08);border-radius:10px;padding:14px;margin-top:12px;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;">'
            f'<span style="color:#facc15;font-family:var(--font-display);font-size:0.7rem;font-weight:900;letter-spacing:0.1em;">{lbl}</span>'
            f'<span style="color:#94a3b8;font-size:0.7rem;">{dt}</span></div>'
            f'<p style="color:#e2e8f0;font-size:0.84rem;margin:0 0 8px 0;line-height:1.5;">{sm}</p>'
            f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;font-size:0.74rem;">'
            f'<div>{tags}</div>'
            f'<a href="{purl}" target="_blank" rel="noopener noreferrer" style="color:#39ff14;font-weight:800;text-decoration:none;">View &amp; Reply on X &rarr;</a></div></div>'
        )

    return f"""
    <div class="card" style="border:1px solid rgba(56,189,248,0.45);background:linear-gradient(145deg,rgba(8,16,32,0.94),rgba(4,9,18,0.96));">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:12px;">
            <div>
                <span class="eyebrow" style="color:#38bdf8;"><i class="fab fa-twitter"></i> DAILY X CRYPTO TELEMETRY FEED</span>
                <h3 style="margin:0;font-size:1.25rem;color:#fff;">DailyPost365Telemetry <span style="color:#94a3b8;font-weight:600;font-size:0.9rem;">({X_HANDLE})</span></h3>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <a href="{X_PROFILE_URL}" target="_blank" rel="noopener noreferrer" class="btn-primary" style="padding:8px 14px;font-size:0.74rem;"><i class="fas fa-external-link-alt"></i> Follow {X_HANDLE} on X</a>
                <a href="https://www.youtube.com/@DailyPost365Telemetry" target="_blank" rel="noopener noreferrer" class="btn-ghost"><i class="fab fa-youtube" style="color:#ef4444;"></i> @DailyPost365Telemetry</a>
            </div>
        </div>
        <div style="background:rgba(0,0,0,0.45);border:1px solid rgba(57,255,20,0.28);border-radius:10px;padding:13px 15px;font-family:ui-monospace,monospace;font-size:0.8rem;line-height:1.65;">
            <div style="color:#39ff14;font-weight:900;margin-bottom:4px;">LIVE DAILY TELEMETRY SNAPSHOT &bull; <time class="local-build-time" datetime="{BUILD_ISO}">{BUILD_HUMAN_UTC}</time></div>
            <div style="color:#fff;">BTC <strong>{btc["usd_fmt"]}</strong> ({btc["chg_fmt"]}) &nbsp;|&nbsp; ETH <strong>{eth["usd_fmt"]}</strong> ({eth["chg_fmt"]}) &nbsp;|&nbsp; SOL <strong>{sol["usd_fmt"]}</strong> ({sol["chg_fmt"]})</div>
            <div style="margin-top:4px;">{fng_badge} &nbsp;&bull;&nbsp; <span style="color:#94a3b8;font-size:0.72rem;">Sentiment data by <a href="https://alternative.me/crypto/fear-and-greed-index/" target="_blank" rel="noopener noreferrer" style="color:#38bdf8;">Alternative.me</a></span></div>
            <div style="color:#94a3b8;font-size:0.72rem;margin-top:5px;">Educational only &mdash; Not Financial Advice (UAE VARA/SCA Aligned) | DYOR</div>
        </div>
        {posts_html}
    </div>
    """


# ========================================
# 2. OFFICIAL FOOTBALL-DATA.ORG v4 FREE API
# ========================================
FOOTBALL_LEAGUES = [
    ("CL", "UCL", "UEFA Champions League"),
    ("PL", "EPL", "Premier League"),
    ("PD", "LALIGA", "La Liga"),
    ("SA", "SERIEA", "Serie A"),
    ("BL1", "BUNDES", "Bundesliga"),
    ("FL1", "LIGUE1", "Ligue 1"),
]


def fetch_football_data():
    if not FOOTBALL_DATA_API_KEY:
        return []
    date_from = (BUILD_UTC - timedelta(days=3)).strftime("%Y-%m-%d")
    date_to = (BUILD_UTC + timedelta(days=4)).strftime("%Y-%m-%d")
    code_map = {fd: (ui, name) for fd, ui, name in FOOTBALL_LEAGUES}
    matches, seen = [], set()
    try:
        res = requests.get(
            "https://api.football-data.org/v4/matches",
            params={"competitions": ",".join(code_map.keys()), "dateFrom": date_from, "dateTo": date_to},
            headers={"X-Auth-Token": FOOTBALL_DATA_API_KEY},
            timeout=10,
        )
        if res.status_code == 200:
            for m in res.json().get("matches", []):
                comp_code = m.get("competition", {}).get("code", "")
                if comp_code not in code_map:
                    continue
                ui_code, league_name = code_map[comp_code]
                home = str(m.get("homeTeam", {}).get("shortName") or m.get("homeTeam", {}).get("name") or "").strip()
                away = str(m.get("awayTeam", {}).get("shortName") or m.get("awayTeam", {}).get("name") or "").strip()
                if not home or not away:
                    continue
                raw_st = str(m.get("status", "SCHEDULED")).upper()
                is_live = raw_st in ["IN_PLAY", "PAUSED", "LIVE"]
                st = "LIVE" if is_live else ("FINISHED" if raw_st == "FINISHED" else "SCHEDULED")
                ft = m.get("score", {}).get("fullTime", {})
                score = f"{int(ft['home'])} - {int(ft['away'])}" if (st in ["LIVE", "FINISHED"] and ft.get("home") is not None and ft.get("away") is not None) else "VS"
                kickoff = str(m.get("utcDate", "")).strip()
                dkey = f"{ui_code}:{home}:{away}:{kickoff[:10]}"
                if dkey in seen:
                    continue
                seen.add(dkey)
                matches.append({
                    "home": html_lib.escape(home), "away": html_lib.escape(away),
                    "home_raw": home, "away_raw": away, "score_display": score,
                    "is_live": is_live, "status": st, "kickoff_iso": kickoff,
                    "venue": html_lib.escape(str(m.get("venue") or "").strip()),
                    "clock": "IN PLAY" if raw_st == "IN_PLAY" else ("HT" if raw_st == "PAUSED" else ("FT" if st == "FINISHED" else "Scheduled")),
                    "league": league_name, "league_code": ui_code,
                })
    except Exception:
        pass
    matches.sort(key=lambda x: (0 if x["is_live"] else (1 if x["status"] == "FINISHED" else 2), x["kickoff_iso"]))
    return matches


def render_football_match_card(m):
    if m["is_live"]:
        badge, scol = f'<span class="live-pulse-pill">&#x25CF; LIVE {m["clock"]}</span>', "#ff4757"
    elif m["status"] == "FINISHED":
        badge, scol = '<span class="ft-pill">FT</span>', "#ccff00"
    else:
        badge = f'<time class="local-kickoff kickoff-pill" datetime="{html_lib.escape(m["kickoff_iso"], quote=True)}">Scheduled</time>' if m["kickoff_iso"] else '<span class="kickoff-pill">Scheduled</span>'
        scol = "#94a3b8"
    venue_html = f'<div class="match-venue"><i class="fas fa-map-marker-alt"></i> {m["venue"]}</div>' if m["venue"] else ""
    return (
        f'<div class="sb-match-card" data-league="{m["league_code"]}">'
        f'<div class="sb-match-top"><span class="sb-league-tag">{html_lib.escape(m["league"])}</span>{badge}</div>'
        f'<div class="sb-match-mid"><div class="sb-team-names"><span>{m["home"]}</span><span class="sb-vs">vs</span><span>{m["away"]}</span></div>'
        f'<div class="sb-score-box" style="color:{scol};">{m["score_display"]}</div></div>{venue_html}</div>'
    )


def fetch_football_tables():
    if not FOOTBALL_DATA_API_KEY:
        return (
            '<div style="padding:14px; border:1px dashed rgba(56,189,248,0.45); border-radius:8px; color:#cbd5e1; font-size:0.86rem;">'
            '<strong style="color:#38bdf8;">Official Football-Data.org API Ready:</strong> Add your free registered <code>FOOTBALL_DATA_API_KEY</code> to <code>.env</code> and GitHub Secrets to display 100% approved Premier League, La Liga, Serie A, Bundesliga &amp; Ligue 1 standings (zero unofficial scraping).'
            "</div>"
        )
    tabs, panels, first = [], [], True
    for fd_code, code, lname in [("PL", "EPL", "Premier League"), ("PD", "LALIGA", "La Liga"), ("SA", "SERIEA", "Serie A"), ("BL1", "BUNDES", "Bundesliga"), ("FL1", "LIGUE1", "Ligue 1")]:
        try:
            res = requests.get(f"https://api.football-data.org/v4/competitions/{fd_code}/standings", headers={"X-Auth-Token": FOOTBALL_DATA_API_KEY}, timeout=8)
            if res.status_code != 200:
                continue
            st_list = res.json().get("standings", [])
            tbl = next((s for s in st_list if s.get("type") == "TOTAL"), st_list[0] if st_list else None)
            if not tbl:
                continue
            entries = tbl.get("table", [])[:10]
            if not entries:
                continue
            tabs.append(f'<button type="button" class="sub-pill-btn{" active" if first else ""}" onclick="switchFbStandings(\'{code}\', this)">{lname}</button>')
            rows = []
            for e in entries:
                r = int(e.get("position", 0) or 0)
                tname = html_lib.escape(e.get("team", {}).get("shortName") or e.get("team", {}).get("name", "Unknown"))
                zcol = "#39ff14" if r <= 4 else ("#38bdf8" if r <= 6 else "#94a3b8")
                rows.append(f'<tr><td style="color:{zcol};font-weight:800;">{r}</td><td style="color:#fff;font-weight:700;">{tname}</td><td>{e.get("playedGames",0)}</td><td>{e.get("won",0)}</td><td>{e.get("draw",0)}</td><td>{e.get("lost",0)}</td><td>{e.get("goalDifference",0)}</td><td style="color:#ccff00;font-weight:900;">{e.get("points",0)}</td></tr>')
            panels.append(
                f'<div class="fb-standings-panel" id="fb-st-{code}" style="display:{"block" if first else "none"};">'
                f'<div style="overflow-x:auto;"><table class="data-table"><thead><tr><th>#</th><th>Club</th><th>MP</th><th>W</th><th>D</th><th>L</th><th>GD</th><th>Pts</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
                f'<div style="font-size:0.72rem;color:#94a3b8;margin-top:8px;">Football data provided by the <a href="https://www.football-data.org/" target="_blank" rel="noopener noreferrer" style="color:#38bdf8;">Football-Data.org API</a>.</div></div>'
            )
            first = False
        except Exception:
            pass
    return (f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;">{"".join(tabs)}</div>{"".join(panels)}') if panels else '<div style="color:#94a3b8;font-size:0.86rem;">Standings will update on the next official Football-Data.org sync.</div>'


# ========================================
# 3. OFFICIAL CRICKETDATA.ORG (CRICAPI) FREE API
# ========================================
CRICKET_PRIORITY_KEYWORDS = [
    "india", "australia", "england", "pakistan", "south africa", "new zealand",
    "sri lanka", "bangladesh", "afghanistan", "west indies", "ireland", "zimbabwe",
    "uae", "ipl", "psl", "bbl", "ilt20", "sa20", "wpl", "world cup", "champions trophy", "ashes",
]
RESULT_KEYWORDS = ["won by", "match tied", "tied", "match drawn", "drawn", "no result", "abandoned", "match over", "beat", "defeated"]


def fetch_cricket_data():
    matches, seen = [], set()
    if CRICAPI_KEY:
        try:
            res = requests.get("https://api.cricapi.com/v1/currentMatches", params={"apikey": CRICAPI_KEY, "offset": 0}, timeout=8)
            if res.status_code == 200:
                payload = res.json()
                if payload.get("status") != "failure" and isinstance(payload.get("data"), list):
                    for m in payload["data"][:24]:
                        name = str(m.get("name", "")).strip()
                        if not name:
                            continue
                        st_txt = str(m.get("status", "")).strip()
                        started, ended = bool(m.get("matchStarted")), bool(m.get("matchEnded"))
                        bucket = "RESULT" if (ended or any(rk in st_txt.lower() for rk in RESULT_KEYWORDS)) else ("LIVE" if started else "UPCOMING")
                        scores = [f"{str(sc.get('inning','')).replace(' Inning 1','').strip()}: {sc.get('r',0)}/{sc.get('w',0)} ({sc.get('o',0)} ov)" for sc in (m.get("score") or [])]
                        score_str = " | ".join(scores) if scores else ("In Progress" if bucket == "LIVE" else "Scheduled")
                        low = f"{name} {m.get('matchType','')}".lower()
                        tier, trank = ("MARQUEE", 0) if any(k in low for k in ["ipl", "world cup", "champions trophy", "ashes"]) else (("INTERNATIONAL / T20", 1) if any(k in low for k in CRICKET_PRIORITY_KEYWORDS) else ("DOMESTIC", 2))
                        key = re.sub(r"\W+", "", name.lower())[:36]
                        if key in seen:
                            continue
                        seen.add(key)
                        matches.append({
                            "id": str(m.get("id", key)), "title": name, "score": score_str, "status": st_txt or bucket,
                            "bucket": bucket, "tier": tier, "tier_rank": trank,
                            "venue": str(m.get("venue", "")).strip(), "kickoff_iso": str(m.get("dateTimeGMT", "")).strip(),
                        })
        except Exception:
            pass

    matches.sort(key=lambda x: (x["tier_rank"], {"LIVE": 0, "RESULT": 1, "UPCOMING": 2}.get(x["bucket"], 3)))

    def card(m):
        if m["bucket"] == "LIVE":
            pill, bdr = '<span class="live-pulse-pill">&#x25CF; LIVE</span>', "#39ff14"
        elif m["bucket"] == "RESULT":
            pill, bdr = '<span class="ft-pill">&#x2713; RESULT</span>', "#ccff00"
        else:
            ko = html_lib.escape(m["kickoff_iso"], quote=True)
            pill, bdr = (f'<time class="local-kickoff kickoff-pill" datetime="{ko}">UPCOMING</time>' if ko else '<span class="kickoff-pill">UPCOMING</span>'), "#38bdf8"
        v_html = f'<div class="match-venue"><i class="fas fa-map-marker-alt"></i> {html_lib.escape(m["venue"])}</div>' if m["venue"] else ""
        return (
            f'<div class="sb-match-card" data-tier="{html_lib.escape(m["tier"])}" style="border-left:3px solid {bdr};">'
            f'<div class="sb-match-top"><span class="sb-league-tag">{html_lib.escape(m["tier"])}</span>{pill}</div>'
            f'<div style="color:#fff;font-weight:800;font-size:0.95rem;margin:6px 0 4px 0;">{html_lib.escape(m["title"])}</div>'
            f'<div style="color:#ccff00;font-family:var(--font-display);font-weight:700;font-size:0.86rem;">{html_lib.escape(m["score"])}</div>'
            f'<div style="color:#94a3b8;font-size:0.78rem;margin-top:4px;">{html_lib.escape(m["status"])}</div>{v_html}</div>'
        )

    if not CRICAPI_KEY:
        setup = (
            '<div style="grid-column:1/-1;padding:14px;border:1px dashed rgba(57,255,20,0.45);border-radius:8px;color:#cbd5e1;font-size:0.86rem;">'
            '<strong style="color:#39ff14;">Official CricketData.org API Ready:</strong> Add your free registered <code>CRICAPI_KEY</code> to <code>.env</code> and GitHub Secrets to activate 100% approved, copyright-compliant live cricket scores (runs server-side only: 8 hits/day inside the 100/day free cap).'
            "</div>"
        )
        return setup, setup, setup, [], matches

    live = "".join(card(m) for m in matches if m["bucket"] == "LIVE") or '<div style="color:#94a3b8;font-size:0.88rem;">No matches live right now. Check Recent Results or Upcoming.</div>'
    res_h = "".join(card(m) for m in matches if m["bucket"] == "RESULT") or '<div style="color:#94a3b8;font-size:0.88rem;">Recent results will appear on the next CricketData.org sync.</div>'
    fix = "".join(card(m) for m in matches if m["bucket"] == "UPCOMING") or '<div style="color:#94a3b8;font-size:0.88rem;">Upcoming matches will appear on the next CricketData.org sync.</div>'
    seed = [{"tag": m["tier"], "teams": m["title"][:68], "score": m["score"][:68], "live": m["bucket"] == "LIVE", "ended": m["bucket"] == "RESULT"} for m in matches[:12]]
    return live, res_h, fix, seed, matches


def fetch_bbc_rss(url, sport_label):
    if not ENABLE_BBC_NON_COMMERCIAL_RSS:
        return f'<div style="color:#94a3b8;font-size:0.86rem;">External RSS news disabled in commercial compliance mode. Explore original DailyPost365 {sport_label} videos below.</div>'
    try:
        res = requests.get(url, timeout=6)
        if res.status_code == 200:
            root = ET.fromstring(res.content)
            items = root.findall(".//item")[:5]
            out = ""
            for idx, item in enumerate(items):
                title = html_lib.escape((item.findtext("title") or "").strip())
                desc = html_lib.escape((item.findtext("description") or "").strip())
                link = sanitizer.safe_url(item.findtext("link"))
                pub = html_lib.escape((item.findtext("pubDate") or "").strip()[:22])
                if idx == 0:
                    out += (
                        f'<div style="background:rgba(57,255,20,0.08);padding:16px;border-left:3px solid #39ff14;margin-bottom:12px;border-radius:6px;">'
                        f'<div style="color:#39ff14;font-weight:900;font-size:0.7rem;letter-spacing:0.12em;margin-bottom:5px;">BBC SPORT {sport_label.upper()} &bull; {pub}</div>'
                        f'<div style="color:#fff;font-size:1rem;font-weight:700;margin-bottom:8px;">{title}</div>'
                        f'<div style="color:#94a3b8;font-size:0.83rem;line-height:1.45;">{desc}</div>'
                        f'<a href="{link}" target="_blank" rel="noopener noreferrer" style="color:#39ff14;font-size:0.76rem;text-decoration:none;margin-top:10px;display:inline-block;font-weight:700;">Read Original Article on BBC Sport &rarr;</a></div>'
                    )
                else:
                    out += (
                        f'<div style="padding:10px 4px;border-bottom:1px solid rgba(255,255,255,0.07);display:flex;justify-content:space-between;gap:12px;">'
                        f'<a href="{link}" target="_blank" rel="noopener noreferrer" style="color:#e2e8f0;font-weight:600;font-size:0.86rem;text-decoration:none;">{title}</a>'
                        f'<span style="color:#64748b;font-size:0.7rem;white-space:nowrap;">{pub[:16]}</span></div>'
                    )
            if out:
                return out + '<div style="font-size:0.72rem;color:#94a3b8;margin-top:10px;">Headlines reproduced unaltered from <a href="https://www.bbc.com/sport" target="_blank" rel="noopener noreferrer" style="color:#38bdf8;">BBC Sport RSS</a> strictly under personal non-commercial attribution.</div>'
    except Exception:
        pass
    return f'<div style="color:#94a3b8;font-size:0.86rem;">{sport_label.title()} headlines will refresh on the next sync.</div>'


def build_cricket_tables_html():
    return """
    <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;">
        <button type="button" class="sub-pill-btn active" onclick="switchCrRankings('TEST', this)">ICC Test</button>
        <button type="button" class="sub-pill-btn" onclick="switchCrRankings('ODI', this)">ICC ODI</button>
        <button type="button" class="sub-pill-btn" onclick="switchCrRankings('T20I', this)">ICC T20I</button>
    </div>
    <div class="cr-rank-panel" id="cr-rk-TEST" style="display:block;"><div style="overflow-x:auto;"><table class="data-table"><thead><tr><th>#</th><th>Team</th><th>Format</th><th>Tier</th></tr></thead><tbody>
        <tr><td style="color:#39ff14;font-weight:800;">1</td><td style="color:#fff;font-weight:700;">Australia</td><td>Test</td><td style="color:#ccff00;">Top Ranked</td></tr>
        <tr><td style="color:#39ff14;font-weight:800;">2</td><td style="color:#fff;font-weight:700;">South Africa</td><td>Test</td><td>Contender</td></tr>
        <tr><td style="color:#39ff14;font-weight:800;">3</td><td style="color:#fff;font-weight:700;">India</td><td>Test</td><td>Contender</td></tr>
        <tr><td style="color:#38bdf8;font-weight:800;">4</td><td style="color:#fff;font-weight:700;">England</td><td>Test</td><td>Top 5</td></tr>
        <tr><td style="color:#38bdf8;font-weight:800;">5</td><td style="color:#fff;font-weight:700;">New Zealand</td><td>Test</td><td>Top 5</td></tr>
    </tbody></table></div></div>
    <div class="cr-rank-panel" id="cr-rk-ODI" style="display:none;"><div style="overflow-x:auto;"><table class="data-table"><thead><tr><th>#</th><th>Team</th><th>Format</th><th>Tier</th></tr></thead><tbody>
        <tr><td style="color:#39ff14;font-weight:800;">1</td><td style="color:#fff;font-weight:700;">India</td><td>ODI</td><td style="color:#ccff00;">Top Ranked</td></tr>
        <tr><td style="color:#39ff14;font-weight:800;">2</td><td style="color:#fff;font-weight:700;">Australia</td><td>ODI</td><td>Contender</td></tr>
        <tr><td style="color:#39ff14;font-weight:800;">3</td><td style="color:#fff;font-weight:700;">Pakistan</td><td>ODI</td><td>Contender</td></tr>
        <tr><td style="color:#38bdf8;font-weight:800;">4</td><td style="color:#fff;font-weight:700;">New Zealand</td><td>ODI</td><td>Top 5</td></tr>
        <tr><td style="color:#38bdf8;font-weight:800;">5</td><td style="color:#fff;font-weight:700;">South Africa</td><td>ODI</td><td>Top 5</td></tr>
    </tbody></table></div></div>
    <div class="cr-rank-panel" id="cr-rk-T20I" style="display:none;"><div style="overflow-x:auto;"><table class="data-table"><thead><tr><th>#</th><th>Team</th><th>Format</th><th>Tier</th></tr></thead><tbody>
        <tr><td style="color:#39ff14;font-weight:800;">1</td><td style="color:#fff;font-weight:700;">India</td><td>T20I</td><td style="color:#ccff00;">Top Ranked</td></tr>
        <tr><td style="color:#39ff14;font-weight:800;">2</td><td style="color:#fff;font-weight:700;">Australia</td><td>T20I</td><td>Contender</td></tr>
        <tr><td style="color:#39ff14;font-weight:800;">3</td><td style="color:#fff;font-weight:700;">England</td><td>T20I</td><td>Contender</td></tr>
        <tr><td style="color:#38bdf8;font-weight:800;">4</td><td style="color:#fff;font-weight:700;">West Indies</td><td>T20I</td><td>Top 5</td></tr>
        <tr><td style="color:#38bdf8;font-weight:800;">5</td><td style="color:#fff;font-weight:700;">South Africa</td><td>T20I</td><td>Top 5</td></tr>
    </tbody></table></div></div>
    <div style="font-size:0.72rem;color:#94a3b8;margin-top:10px;">Reference ICC summary &bull; Verify official rating points at icc-cricket.com.</div>
    """


# ========================================
# 4. VIDEO CATALOG (33 OWNER-CREATED VIDEOS, CHRONOLOGICAL ORDER)
# ========================================
def render_yt_card(vid, title, aspect_pct="177.77", accent="#39ff14", badge="", is_short=False):
    st = html_lib.escape(title)
    sb = html_lib.escape(badge)
    yt_url = f"https://www.youtube.com/{'shorts/' if is_short else 'watch?v='}{vid}"
    t1 = f"https://i.ytimg.com/vi/{vid}/sddefault.jpg"
    t2 = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    b_html = f'<span style="position:absolute;top:10px;left:10px;z-index:4;background:rgba(0,0,0,0.84);border:1px solid {accent};color:{accent};font-family:var(--font-display);font-size:0.62rem;font-weight:900;padding:3px 8px;border-radius:4px;letter-spacing:0.08em;text-transform:uppercase;">{sb}</span>' if sb else ""
    return (
        f'<div class="yt-card-shell" style="border-color:{accent}44;">'
        f'<div class="yt-facade" data-yt-id="{vid}" data-yt-title="{st}" style="position:relative;width:100%;padding-bottom:{aspect_pct}%;background:#05080f;cursor:pointer;overflow:hidden;" role="button" tabindex="0" aria-label="Play video: {st}" onclick="loadYtEmbed(this)" onkeydown="if(event.key===\'Enter\'||event.key===\' \'){{event.preventDefault();loadYtEmbed(this);}}">'
        f'<img src="{t1}" onerror="this.onerror=null;this.src=\'{t2}\';" alt="{st}" loading="lazy" decoding="async" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0.88;transition:transform 0.35s ease,opacity 0.25s ease;">'
        f'<div style="position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,0.92) 0%,rgba(0,0,0,0.16) 50%,rgba(0,0,0,0.36) 100%);pointer-events:none;"></div>'
        f"{b_html}"
        f'<div class="yt-play-btn" style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:58px;height:58px;border-radius:50%;background:rgba(0,0,0,0.78);border:2px solid {accent};box-shadow:0 0 22px {accent}66;display:flex;align-items:center;justify-content:center;transition:transform 0.2s ease;">'
        f'<i class="fas fa-play" style="color:{accent};font-size:19px;margin-left:3px;"></i></div>'
        f'<div style="position:absolute;bottom:10px;left:12px;right:12px;pointer-events:none;">'
        f'<div style="color:#fff;font-family:var(--font-display);font-size:0.83rem;font-weight:700;line-height:1.3;text-shadow:0 2px 6px rgba(0,0,0,0.95);">{st}</div></div></div>'
        f'<div class="yt-card-footer">'
        f'<a href="{yt_url}" target="_blank" rel="noopener noreferrer" class="yt-ext-link"><i class="fab fa-youtube" style="color:#ef4444;"></i> YouTube</a>'
        f'<button type="button" class="yt-share-btn" onclick="shareVideo(\'{vid}\', \'{st}\')"><i class="fas fa-share-alt"></i> Share</button></div></div>'
    )


def load_extra_featured_videos(base_dir, catalog):
    """Merge curated most-viewed videos from data/featured_videos.json (0 GB Vercel bandwidth via youtube-nocookie.com)."""
    fp = os.path.join(base_dir, "data", "featured_videos.json")
    if not os.path.exists(fp):
        return catalog
    try:
        with open(fp, "r", encoding="utf-8") as f:
            raw = json.load(f)
        for item in raw.get("most_viewed_highlights", []):
            cat = str(item.get("category", "")).lower().strip()
            vid = str(item.get("id", "")).strip()
            title = str(item.get("title", "")).strip()
            badge = str(item.get("badge", "TOP VIEWED")).strip()
            is_short = bool(item.get("is_short", True))
            if cat in catalog and vid and title:
                existing_ids = {x[0] for x in catalog[cat]}
                if vid not in existing_ids:
                    catalog[cat].insert(0, (vid, title, badge, is_short))
    except Exception:
        pass
    return catalog


def get_video_catalog(base_dir=None):
    catalog = {
        "cricket": [
            ("m1wh61YMfM0", "Virat Kohli's Masterplan for the 2027 ODI World Cup", "CRICKET", True),
            ("wMfrR5AXiBw", "Afghanistan Clinch Series! Rashid Khan Ice Cold Winning Strike", "CRICKET", True),
            ("VgR8eeqpVic", "Axar Patel's Masterclass: India's Tactical Triumph at Edgbaston", "CRICKET", True),
            ("BzsPkMd-LBg", "SL W vs PAK W 3rd ODI Historic Series Win After 24 Years", "CRICKET", True),
        ],
        "football": [
            ("GM8WzxiYrCM", "From Nothing to Everything: The Cristiano Ronaldo Story", "FOOTBALL", True),
            ("7uiqDC103Oo", "Pelé: The King of Football — Only 3-Time World Cup Winner", "FOOTBALL", True),
            ("mQOP-7rJTmY", "David Beckham: The Free Kick King — Man Utd & Real Madrid", "FOOTBALL", True),
            ("OVgxjlWq5Qs", "Portugal's Stoppage Time Triumph: History in Toronto", "FOOTBALL", True),
            ("W3M-CBQx--M", "Beyond the Shadows: The Unsung Hero of Football, Neymar Jr", "FOOTBALL", True),
        ],
        "fpso": [
            ("RkinvA19gAs", "FPSO Systems Anatomy: The Floating Refinery Explained (Part 1)", "FPSO • EP 01", False),
            ("2IiHQvLlXz4", "FPSO Hull Systems & Marine Storage Architecture (Part 2)", "FPSO • EP 02", False),
            ("ZrVcc7S1C0U", "FPSO Mooring & Turret Systems — The Rotating Heart (Part 3)", "FPSO • EP 03", False),
            ("9cw3E4zW6iQ", "FPSO Riser Systems & Subsea Conduits: Dynamic Arteries (Part 4)", "FPSO • EP 04", False),
            ("oyaPNGc2sLA", "Inside an FPSO Refinery: Topside Process Systems (Part 5)", "FPSO • EP 05", False),
            ("fOlhnhsoZeM", "FPSO Safety, Utilities & Automation — Complete Plant (Part 6)", "FPSO • EP 06", False),
        ],
        "flng": [
            ("t69P7iSNl0Q", "FLNG Systems: Anatomy of a Floating Cryogenic Refinery (Part 1)", "FLNG • EP 01", False),
            ("7ceo29b12FA", "FLNG Systems: Pre-Treatment & Acid Gas Removal (Part 2)", "FLNG • EP 02", False),
            ("_6Q3hB7hob0", "FLNG Cryogenic Liquefaction Trains & Phase Change (Part 3)", "FLNG • EP 03", False),
            ("Ri5S91KLTxQ", "FLNG Membrane Storage Tanks & Sloshing Dynamics (Part 4)", "FLNG • EP 04", False),
        ],
        "crypto": [
            ("c_E1oCEPziI", "Ethereum (ETH) Educational Breakdown: Support & ETF Flow", "ETH", True),
            ("kJ99R-D2JS8", "Solana (SOL) Educational Breakdown: RSI & Support Levels", "SOL", True),
            ("nn4BajFLQgg", "BNB Educational Analysis: Range Compression & RSI", "BNB", True),
            ("YTVbmXG2oH4", "XRP Educational Chart: Liquidation Heatmap & Pivots", "XRP", True),
            ("b5FKCRmfy_k", "Sui (SUI) Educational Analysis: Support Defense", "SUI", True),
            ("WbbVzdZthp8", "Chainlink (LINK) Chart Breakdown: Support Squeeze", "LINK", True),
            ("NNLnSn-07f0", "Akash Network (AKT) Breakdown: Liquidity Sweeps", "AKT", True),
            ("P_ZAKdw738w", "Uniswap (UNI) Chart Breakdown: Volume Momentum", "UNI", True),
            ("sl3KUGw9otM", "Hyperliquid Breakdown: $80 Pivot & Heatmap", "HYPE", True),
            ("Yp7e3W7qQDo", "NEAR Protocol (NEAR) Educational Analysis: MACD", "NEAR", True),
        ],
        "studios": [
            ("fAbSDHuLRRU", "The Last Unspoken Word — 8K AI Cinematic Mountain Survival Epic", "8K CINEMA", False),
            ("gJTnOTVKGQM", "Sasha Vane — VENOM Official Visualizer", "MUSIC VISUALIZER", True),
            ("-wzMJXVE4HM", "They told her to give up Then this happened… Part 2", "CINEMATIC SHORT", True),
            ("0n-25fxonkU", "No white flags Only ashes — Sasha Vane VALKYRIE Official Video", "MUSIC VIDEO", True),
        ],
    }
    if base_dir:
        return load_extra_featured_videos(base_dir, catalog)
    return catalog


def play_store_cta(url, app_name, accent="#39ff14"):
    if url:
        return f'<a href="{sanitizer.safe_url(url)}" target="_blank" rel="noopener noreferrer" class="playstore-btn live-play"><i class="fab fa-google-play"></i> Get {html_lib.escape(app_name)} on Google Play</a>'
    return f'<div class="playstore-btn coming-play"><i class="fab fa-google-play" style="color:{accent};"></i><span>Google Play Store &bull; Launching Soon</span></div>'


def render_oil_gas_plant_widget():
    return """
    <div class="plant-3d-shell" id="plant-3d-container">
        <canvas id="oil-gas-plant-canvas" style="position:absolute;inset:0;width:100%;height:100%;cursor:grab;"></canvas>
        <div class="plant-hud-top">
            <div class="plant-hud-controls" role="group" aria-label="5 Distinct 3D Oil and Gas Engineering Models">
                <button type="button" class="plant-preset-btn amber-active active" onclick="setPlantView('full_plant', this)">1. Full Offshore Plant</button>
                <button type="button" class="plant-preset-btn amber-active" onclick="setPlantView('distillation', this)">2. Distillation &amp; Flare</button>
                <button type="button" class="plant-preset-btn amber-active" onclick="setPlantView('lng', this)">3. Cryogenic LNG &amp; Cold Box</button>
                <button type="button" class="plant-preset-btn amber-active" onclick="setPlantView('separator', this)">4. Cutaway 3-Phase Separator</button>
                <button type="button" class="plant-preset-btn amber-active" onclick="setPlantView('control', this)">5. Control, Crane &amp; Helideck</button>
            </div>
            <div style="display:flex;gap:6px;pointer-events:auto;">
                <button type="button" class="plant-preset-btn" onclick="cyclePlantSky(this)" title="Switch Night, Day or Sunset lighting"><i class="fas fa-moon"></i> Night</button>
                <button type="button" id="plant-spin-btn" class="plant-preset-btn active" onclick="togglePlantSpin()"><i class="fas fa-sync-alt"></i> Orbit</button>
            </div>
        </div>
        <div class="plant-hud-bottom">
            <div class="plant-info-box">
                <div id="plant-unit-title" style="color:#f59e0b;font-family:var(--font-display);font-weight:900;font-size:0.9rem;text-transform:uppercase;">1. Full Offshore FPSO / FLNG Facility</div>
                <div id="plant-unit-desc" style="color:#cbd5e1;font-size:0.78rem;line-height:1.45;margin-top:4px;">Select any of the 5 distinct 3D engineering models above. Drag to orbit 360&deg;, scroll to zoom, or toggle Night / Day / Sunset lighting.</div>
            </div>
            <div style="background:rgba(2,6,14,0.86);border:1px solid rgba(255,255,255,0.14);border-radius:8px;padding:7px 12px;font-size:0.68rem;color:#cbd5e1;display:flex;gap:10px;flex-wrap:wrap;">
                <span><span style="color:#f59e0b;">&#x25CF;</span> Crude Oil</span>
                <span><span style="color:#38bdf8;">&#x25CF;</span> Gas / LNG</span>
                <span><span style="color:#22c55e;">&#x25CF;</span> Utility / Water</span>
            </div>
        </div>
    </div>
    """


def render_cricket_3d_widget():
    return """
    <div class="plant-3d-shell turf-stage" id="cricket-3d-container">
        <canvas id="cricket-3d-canvas" style="position:absolute;inset:0;width:100%;height:100%;cursor:grab;"></canvas>
        <div class="plant-hud-top">
            <div class="plant-hud-controls" role="group" aria-label="Cricket Bowler Field-Setting Presets">
                <button type="button" class="plant-preset-btn active" onclick="setCricketField('powerplay', this)">1. Powerplay Pace</button>
                <button type="button" class="plant-preset-btn" onclick="setCricketField('middle_spin', this)">2. Middle Overs Spin</button>
                <button type="button" class="plant-preset-btn" onclick="setCricketField('death_yorker', this)">3. Death Overs Shield</button>
                <button type="button" class="plant-preset-btn" onclick="setCricketField('test_offside', this)">4. Test Off-Side Trap</button>
            </div>
            <button type="button" class="plant-preset-btn" onclick="toggleCricketSky(this)"><i class="fas fa-moon"></i> Floodlights</button>
        </div>
        <div class="plant-hud-bottom">
            <div class="plant-info-box">
                <div id="cr3d-title" style="color:#34d399;font-family:var(--font-display);font-weight:900;font-size:0.9rem;text-transform:uppercase;">Powerplay Pace Attack (2 Fielders Outside 30-Yard Circle)</div>
                <div id="cr3d-desc" style="color:#cbd5e1;font-size:0.78rem;line-height:1.45;margin-top:4px;">Interactive 3D lush-turf cricket stadium previewing bowler field settings from our upcoming Google Play <strong>Cricket Strategy App</strong>. Drag to rotate 360&deg;.</div>
            </div>
            <a href="/apps" class="btn-primary" style="pointer-events:auto;padding:8px 14px;font-size:0.72rem;"><i class="fab fa-google-play"></i> Cricket Strategy App &rarr;</a>
        </div>
    </div>
    """


def render_football_3d_widget():
    return """
    <div class="plant-3d-shell turf-stage" id="football-3d-container">
        <canvas id="football-3d-canvas" style="position:absolute;inset:0;width:100%;height:100%;cursor:grab;"></canvas>
        <div class="plant-hud-top">
            <div class="plant-hud-controls" role="group" aria-label="Football Tactical Formation Presets">
                <button type="button" class="plant-preset-btn active" onclick="setFootballFormation('433', this)">4-3-3 High Press</button>
                <button type="button" class="plant-preset-btn" onclick="setFootballFormation('4231', this)">4-2-3-1 Control</button>
                <button type="button" class="plant-preset-btn" onclick="setFootballFormation('352', this)">3-5-2 Wing-Backs</button>
                <button type="button" class="plant-preset-btn" onclick="setFootballFormation('442', this)">4-4-2 Counter</button>
            </div>
            <button type="button" class="plant-preset-btn" onclick="toggleFootballSky(this)"><i class="fas fa-moon"></i> Floodlights</button>
        </div>
        <div class="plant-hud-bottom">
            <div class="plant-info-box">
                <div id="fb3d-title" style="color:#34d399;font-family:var(--font-display);font-weight:900;font-size:0.9rem;text-transform:uppercase;">4-3-3 High Press (Attacking Width)</div>
                <div id="fb3d-desc" style="color:#cbd5e1;font-size:0.78rem;line-height:1.45;margin-top:4px;">Interactive 3D striped European stadium showing live 11-vs-11 tactical shifts. Click formations above or drag to orbit 360&deg;.</div>
            </div>
            <div style="background:rgba(2,6,14,0.86);border:1px solid rgba(255,255,255,0.14);border-radius:8px;padding:7px 12px;font-size:0.68rem;color:#cbd5e1;display:flex;gap:10px;">
                <span><span style="color:#39ff14;">&#x25CF;</span> Home XI</span>
                <span><span style="color:#38bdf8;">&#x25CF;</span> Away XI</span>
            </div>
        </div>
    </div>
    """


def render_home_3d_switcher():
    return """
    <div class="plant-3d-shell" id="home-3d-container">
        <canvas id="home-3d-canvas" style="position:absolute;inset:0;width:100%;height:100%;cursor:grab;"></canvas>
        <div class="plant-hud-top">
            <div class="plant-hud-controls" role="group" aria-label="Homepage Interactive 3D Lab Switcher">
                <button type="button" class="plant-preset-btn amber-active active" onclick="switchHome3D('oil', this)">1. 3D Oil &amp; Gas Plant</button>
                <button type="button" class="plant-preset-btn" onclick="switchHome3D('cricket', this)">2. 3D Cricket Strategy</button>
                <button type="button" class="plant-preset-btn" onclick="switchHome3D('football', this)">3. 3D Football Tactics</button>
            </div>
            <button type="button" class="plant-preset-btn" onclick="toggleHomeSky(this)"><i class="fas fa-moon"></i> Night</button>
        </div>
        <div class="plant-hud-bottom">
            <div class="plant-info-box">
                <div id="hm3d-title" style="color:#f59e0b;font-family:var(--font-display);font-weight:900;font-size:0.92rem;text-transform:uppercase;">3D Offshore FPSO / FLNG Facility</div>
                <div id="hm3d-desc" style="color:#cbd5e1;font-size:0.78rem;line-height:1.45;margin-top:4px;">Switch between Oil &amp; Gas, Cricket, and Football 3D models right here—or open each full interactive lab. Drag to rotate 360&deg;.</div>
            </div>
            <a id="hm3d-link" href="/energy" class="btn-primary" style="pointer-events:auto;padding:8px 14px;font-size:0.72rem;">Open All 5 Oil &amp; Gas 3D Units &rarr;</a>
        </div>
    </div>
    """


# ========================================
# 5. SHARED PAGE LAYOUT SHELL (ZERO TAILWIND CDN!)
# ========================================
NAV_ITEMS = [
    ("home", "/", "Home"),
    ("cricket", "/cricket", "Cricket"),
    ("football", "/football", "Football"),
    ("energy", "/energy", "3D Oil & Gas"),
    ("crypto", "/crypto", "Crypto"),
    ("studios", "/studios", "Studios"),
    ("apps", "/apps", "Play Store Apps"),
    ("about", "/about", "Founder"),
    ("legal", "/legal", "UAE Legal"),
]


def render_page(slug, route_path, title, description, og_image, body_html, json_ld_dict, crypto_seed, ticker_html, include_three=False, include_tv=False):
    canonical = f"{SITE_URL}{route_path}"
    nav_links_html = "".join(
        f'<a href="{href}" class="nav-link{" active" if key == slug else ""}">{label}</a>'
        for key, href, label in NAV_ITEMS
    )
    drawer_links_html = "".join(
        f'<a href="{href}" onclick="toggleMobileDrawer()" class="nav-link{" active" if key == slug else ""}" style="font-size:0.95rem;padding:10px 12px;">{label}</a>'
        for key, href, label in NAV_ITEMS
    )
    coins_html = "".join(
        f'<div class="coin-chip"><span class="coin-sym">{c["symbol"]}</span><span class="coin-val" id="val-{k}">{c["usd_fmt"]}</span><span class="chg-pill {c["chg_cls"]}" id="chg-{k}">{c["chg_fmt"]}</span></div>'
        for k, c in crypto_seed.items()
    )
    ld_json = json.dumps(json_ld_dict, ensure_ascii=True).replace("</", "<\\/")
    crypto_json = json.dumps(crypto_seed, ensure_ascii=True).replace("</", "<\\/")
    three_tag = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js" defer></script>\n    <script src="/assets/dp365_3d.js" defer></script>' if include_three else ""
    tv_tag = '<script src="https://s3.tradingview.com/tv.js" defer></script>' if include_tv else ""

    return f"""<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html_lib.escape(title)}</title>
    <meta name="description" content="{html_lib.escape(description)}">
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
    <link rel="canonical" href="{canonical}">
    <link rel="manifest" href="/manifest.json">
    <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
    <meta property="og:site_name" content="DailyPost365">
    <meta property="og:locale" content="en_US">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{html_lib.escape(title)}">
    <meta property="og:description" content="{html_lib.escape(description)}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:image" content="{og_image}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{html_lib.escape(title)}">
    <meta name="twitter:description" content="{html_lib.escape(description)}">
    <meta name="twitter:image" content="{og_image}">
    <meta name="theme-color" content="#010409">
    <script type="application/ld+json">{ld_json}</script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700;900&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link rel="stylesheet" href="/assets/dp365.css">
</head>
<body>
    <a href="#main-content" class="skip-link">Skip to main content</a>
    {'<canvas id="vortex-canvas" aria-hidden="true"></canvas>' if include_three else ''}

    <!-- TOP LIVE CRICKET TICKER -->
    <div class="ct-bar" id="ct-bar" role="region" aria-label="Cricket Scoreboard Ticker">
        <div class="ct-label"><span class="ct-status-dot"></span><span>CRICKET</span></div>
        <div class="ct-track"><div id="ct-belt">{ticker_html}</div></div>
        <button type="button" class="ct-pause-btn" id="ct-pause-btn" onclick="toggleTickerPause()" aria-label="Pause or resume ticker"><i class="fas fa-pause"></i></button>
    </div>

    <!-- LIVE CRYPTO STRIP (USD / AED TOGGLE) -->
    <div class="crypto-ribbon" aria-label="Live Cryptocurrency Market Strip">
        <div class="crypto-ribbon-inner">
            <div class="crypto-coins-row">{coins_html}</div>
            <button type="button" id="curr-toggle-btn" class="curr-toggle" onclick="toggleCurrency()">USD &rarr; AED</button>
        </div>
    </div>

    <!-- PRIMARY STICKY NAVBAR -->
    <header class="site-nav">
        <div class="site-nav-inner">
            <a href="/" class="brand-link">
                <div class="brand-icon">DP</div>
                <div class="brand-text">
                    <span class="brand-name">DAILYPOST365</span>
                    <span class="brand-sub">Sports &bull; 3D Energy &bull; Apps</span>
                </div>
            </a>
            <nav class="nav-links" aria-label="Primary Navigation">{nav_links_html}</nav>
            <div class="nav-actions">
                <button type="button" class="btn-ghost" onclick="openSearchModal()" aria-label="Search DailyPost365"><i class="fas fa-search" style="color:#39ff14;"></i> <span>Search</span></button>
                <button type="button" class="btn-ghost" onclick="toggleZenithTheme()" aria-label="Switch Night, Day or Gold theme"><i id="theme-switch-icon" class="fas fa-moon"></i> <span id="theme-switch-label">Night</span></button>
                <button type="button" class="btn-ghost mobile-menu-toggle" onclick="toggleMobileDrawer()" aria-label="Open menu"><i class="fas fa-bars"></i></button>
            </div>
        </div>
    </header>

    <!-- MOBILE NAVIGATION DRAWER -->
    <div id="mobile-drawer" class="mobile-drawer" aria-label="Mobile Navigation">
        <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:12px;border-bottom:1px solid rgba(255,255,255,0.1);">
            <span class="font-display" style="font-weight:900;font-size:1rem;">DAILYPOST365</span>
            <button type="button" class="btn-ghost" onclick="toggleMobileDrawer()"><i class="fas fa-times"></i> Close</button>
        </div>
        {drawer_links_html}
    </div>

    <!-- ON-SITE SEARCH MODAL (Ctrl+K) -->
    <div id="search-modal" class="modal-backdrop" role="dialog" aria-modal="true" aria-label="Search DailyPost365">
        <div class="modal-panel">
            <div style="display:flex;align-items:center;gap:10px;padding:14px 16px;border-bottom:1px solid rgba(255,255,255,0.08);">
                <i class="fas fa-search" style="color:#39ff14;"></i>
                <input id="dp-search-input" type="search" placeholder="Search Cricket, Football, 3D Plant, FPSO, FLNG, Crypto, Studios, Cricket Strategy App..." autocomplete="off" style="flex:1;background:transparent;border:none;outline:none;color:#fff;font-size:0.94rem;">
                <button type="button" class="btn-ghost" onclick="closeSearchModal()" style="padding:4px 10px;">ESC</button>
            </div>
            <div id="dp-search-results"></div>
        </div>
    </div>

    <!-- ON-DEMAND FULL UAE LEGAL DISCLAIMER MODAL -->
    <div id="legal-disclaimer-modal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="legal-modal-title">
        <div class="modal-panel" style="padding:26px;border-color:rgba(255,215,0,0.5);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
                <h2 id="legal-modal-title" style="color:#facc15;font-size:1.15rem;margin:0;"><i class="fas fa-balance-scale"></i> UAE Legal Disclaimer &amp; Policies</h2>
                <button type="button" class="btn-ghost" onclick="closeLegalDisclaimer()" aria-label="Close">&times;</button>
            </div>
            <div style="color:#cbd5e1;font-size:0.86rem;line-height:1.65;display:flex;flex-direction:column;gap:10px;">
                <p style="margin:0;"><strong>1. Independent Educational Portal (UAE Media Law No. 55 of 2023):</strong> Founded solo by <strong>Sumesh Mullath</strong> for independent educational, informational, and creative studio utility—not a licensed commercial UAE broadcaster.</p>
                <p style="margin:0;"><strong>2. Virtual Asset Risk Warning (Dubai VARA &amp; UAE SCA Aligned):</strong> Crypto prices, charts, and educational videos are strictly objective education only—never financial/investment/trading advice or promotion. Virtual assets are highly volatile and may lose all value.</p>
                <p style="margin:0;"><strong>3. Copyright &amp; Official API Attributions (UAE Copyright Law No. 38 of 2021):</strong> 100% original copyright-free 3D visuals, graphics &amp; studio videos. External data is strictly sourced from official approved free APIs (<strong>CricketData.org</strong>, <strong>Football-Data.org</strong>, <strong>CoinGecko</strong>, <strong>Binance Public API</strong>, <strong>TradingView</strong>, official <strong>YouTube</strong> embeds). Zero scraped feeds or broadcast clips.</p>
                <p style="margin:0;"><strong>4. Data Privacy (UAE PDPL No. 45 of 2021):</strong> Zero personal data harvesting or tracking cookies; uses privacy-enhanced <code>youtube-nocookie.com</code>.</p>
                <p style="margin:0;"><strong>5. Anti-Misinformation &amp; Independence (UAE Cybercrimes Law No. 34 of 2021):</strong> Unaffiliated with ICC, BCCI, IPL, FIFA, UEFA, or any sports league. 3D Oil &amp; Gas models are conceptual educational models (not ASME/ASTM/API certified engineering design).</p>
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-top:18px;flex-wrap:wrap;gap:10px;">
                <a href="/legal" class="btn-ghost" style="color:#facc15;border-color:rgba(250,204,21,0.45);">Open Full Legal &amp; Privacy Page &rarr;</a>
                <button type="button" class="btn-primary" onclick="closeLegalDisclaimer()">Understood</button>
            </div>
        </div>
    </div>

    <main class="page-shell" id="main-content">
        {body_html}
    </main>

    <footer class="site-footer">
        <div class="footer-inner">
            <div class="footer-links">
                <a href="/">Home</a>
                <a href="/cricket">Cricket</a>
                <a href="/football">Football</a>
                <a href="/energy">3D Oil &amp; Gas Plant</a>
                <a href="/crypto">Crypto Education</a>
                <a href="/studios">Studios</a>
                <a href="/apps">Play Store Apps</a>
                <a href="/about">Founder: Sumesh Mullath</a>
                <a href="/legal">UAE Legal &amp; Privacy</a>
            </div>
            <div class="footer-socials">
                <a href="{X_PROFILE_URL}" target="_blank" rel="noopener noreferrer" aria-label="DailyPost365Telemetry on X ({X_HANDLE})" title="X: DailyPost365Telemetry ({X_HANDLE})"><i class="fab fa-twitter"></i></a>
                <a href="https://www.youtube.com/@DailyPost365Telemetry" target="_blank" rel="noopener noreferrer" aria-label="DailyPost365Telemetry YouTube" title="YouTube: @DailyPost365Telemetry"><i class="fab fa-youtube"></i></a>
                <a href="https://www.youtube.com/@dailypost365cricketfootball" target="_blank" rel="noopener noreferrer" aria-label="Sports YouTube" title="YouTube: @dailypost365cricketfootball"><i class="fas fa-futbol"></i></a>
                <a href="https://www.youtube.com/@oilandgasDailyPost365" target="_blank" rel="noopener noreferrer" aria-label="Oil and Gas YouTube" title="YouTube: @oilandgasDailyPost365"><i class="fas fa-industry"></i></a>
                <a href="https://www.youtube.com/@dailyposteducationalnews" target="_blank" rel="noopener noreferrer" aria-label="Crypto Education YouTube" title="YouTube: @dailyposteducationalnews"><i class="fas fa-chart-line"></i></a>
                <a href="https://www.youtube.com/@DailyPost365Studios" target="_blank" rel="noopener noreferrer" aria-label="DailyPost365 Studios YouTube" title="YouTube: @DailyPost365Studios"><i class="fas fa-film"></i></a>
                <a href="https://www.tiktok.com/@dailypost0365" target="_blank" rel="noopener noreferrer" aria-label="TikTok" title="TikTok: @dailypost0365"><i class="fab fa-tiktok"></i></a>
                <a href="https://www.instagram.com/dailypost365cricketfootball/reels/" target="_blank" rel="noopener noreferrer" aria-label="Instagram" title="Instagram"><i class="fab fa-instagram"></i></a>
                <a href="https://www.linkedin.com/in/sumesh-mullath-prince2%C2%AE-9b163644/" target="_blank" rel="noopener noreferrer" aria-label="Founder Sumesh Mullath LinkedIn" title="Founder: Sumesh Mullath"><i class="fab fa-linkedin"></i></a>
            </div>
            <div class="legal-shield">
                &copy; 2026 <strong>DailyPost365</strong> &mdash; Founded &amp; Built Independently by <strong>Sumesh Mullath</strong>. 100% original copyright-free visuals &amp; official free-tier APIs (CricketData.org, Football-Data.org, CoinGecko, TradingView).
                Strictly educational &amp; informational utility aligned with UAE Media Law (55/2023), UAE Copyright Law (38/2021), UAE PDPL (45/2021), UAE Cybercrimes Law (34/2021) &amp; VARA/SCA non-advisory guidelines.
                <div style="margin-top:12px;display:flex;justify-content:center;gap:10px;flex-wrap:wrap;">
                    <button type="button" class="btn-ghost" onclick="openLegalDisclaimer()" style="color:#facc15;border-color:rgba(250,204,21,0.45);">Quick Legal Notice</button>
                    <a href="/legal" class="btn-ghost">Full Disclaimers &amp; Privacy Policy</a>
                </div>
            </div>
        </div>
    </footer>

    <a href="https://aistudio.instagram.com/ai/1203426195244577/" target="_blank" rel="noopener noreferrer" id="meta-ai-fab" aria-label="Chat with DP365 AI">
        <i class="fas fa-robot"></i><span>DP365 AI</span>
    </a>

    <script>window.__DP365_CRYPTO_SEED__ = {crypto_json};</script>
    {tv_tag}
    {three_tag}
    <script src="/assets/dp365.js" defer></script>
</body>
</html>
"""


# ========================================
# 6. BUILD ALL 9 PAGES, SITEMAPS & SEARCH INDEX
# ========================================
def generate_all_pages():
    print(f"[START] {ENGINE_VERSION} Multi-Page Build ({BUILD_HUMAN_UTC})...")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    crypto_seed = fetch_crypto_seed()
    fng_data = fetch_fear_and_greed()
    x_feed = load_x_feed(base_dir)
    x_telemetry_html = render_x_telemetry_widget(crypto_seed, fng_data, x_feed)
    fb_matches = fetch_football_data()
    fb_tables = fetch_football_tables()
    fb_news = fetch_bbc_rss("https://feeds.bbci.co.uk/sport/football/rss.xml", "Football")
    cr_live, cr_results, cr_fixtures, cr_seed, cr_matches = fetch_cricket_data()
    cr_news = fetch_bbc_rss("https://feeds.bbci.co.uk/sport/cricket/rss.xml", "Cricket")
    cr_tables = build_cricket_tables_html()
    videos = get_video_catalog(base_dir)

    ticker_html = "".join(
        f'<span class="ct-entry">{"<span class=ct-livepip>&#x25CF; LIVE</span>" if e["live"] else ("<span class=ct-endpip>&#x2713; RESULT</span>" if e["ended"] else "")}'
        f'<span class="ct-tag">{html_lib.escape(e["tag"])}</span><span class="ct-sep">&rsaquo;</span>'
        f'<span class="ct-teams">{html_lib.escape(e["teams"])}</span><span class="ct-sep">|</span>'
        f'<span class="ct-score">{html_lib.escape(e["score"])}</span></span>'
        for e in cr_seed
    )
    ticker_html = (ticker_html + ticker_html) if ticker_html else '<span class="ct-entry"><span class="ct-tag">CRICKET</span><span class="ct-sep">&rsaquo;</span><span class="ct-teams">DailyPost365 Official Cricket Hub &mdash; 100% Approved Free-Tier API Ready</span></span>'

    if not FOOTBALL_DATA_API_KEY:
        fb_setup = '<div style="grid-column:1/-1;padding:14px;border:1px dashed rgba(56,189,248,0.45);border-radius:8px;color:#cbd5e1;font-size:0.86rem;"><strong style="color:#38bdf8;">Official Football-Data.org API Ready:</strong> Add your free registered <code>FOOTBALL_DATA_API_KEY</code> to <code>.env</code> and GitHub Secrets to activate 100% licensed UCL, Premier League, La Liga, Serie A, Bundesliga &amp; Ligue 1 live scores and fixtures.</div>'
        fb_live_html, fb_fix_html = fb_setup, fb_setup
    else:
        fb_live_html = "".join(render_football_match_card(m) for m in fb_matches if m["is_live"] or m["status"] == "FINISHED") or '<div style="color:#94a3b8;font-size:0.88rem;">No live or recent matches verified in the past 72h. Check Upcoming Fixtures.</div>'
        fb_fix_html = "".join(render_football_match_card(m) for m in fb_matches if m["status"] not in ["LIVE", "FINISHED"]) or '<div style="color:#94a3b8;font-size:0.88rem;">No upcoming fixtures in the next 4 days.</div>'

    cr_cards_html = "".join(render_yt_card(v, t, "177.77", "#39ff14", b, sh) for v, t, b, sh in videos["cricket"])
    fb_cards_html = "".join(render_yt_card(v, t, "177.77", "#ccff00", b, sh) for v, t, b, sh in videos["football"])
    fpso_cards_html = "".join(render_yt_card(v, t, "56.25", "#38bdf8", b, sh) for v, t, b, sh in videos["fpso"])
    flng_cards_html = "".join(render_yt_card(v, t, "56.25", "#00d2ff", b, sh) for v, t, b, sh in videos["flng"])
    crypto_cards_html = "".join(render_yt_card(v, t, "177.77", "#39ff14", f"CRYPTO • {b}", sh) for v, t, b, sh in videos["crypto"])
    st_flagship_html = render_yt_card(*videos["studios"][0][:2], "56.25", "#c084fc", videos["studios"][0][2], False)
    st_shorts_html = "".join(render_yt_card(v, t, "177.77", "#c084fc", b, sh) for v, t, b, sh in videos["studios"][1:])

    org_node = {
        "@type": "NewsMediaOrganization", "@id": f"{SITE_URL}/#organization", "name": "DailyPost365", "alternateName": "DP365", "url": f"{SITE_URL}/",
        "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/assets/favicon.svg"},
        "founder": {"@id": f"{SITE_URL}/#founder"},
        "sameAs": [
            X_PROFILE_URL,
            "https://www.youtube.com/@DailyPost365Telemetry",
            "https://www.youtube.com/@dailypost365cricketfootball", "https://www.youtube.com/@oilandgasDailyPost365",
            "https://www.youtube.com/@dailyposteducationalnews", "https://www.youtube.com/@DailyPost365Studios",
            "https://www.tiktok.com/@dailypost0365", "https://www.instagram.com/dailypost365cricketfootball/reels/",
            "https://www.linkedin.com/in/sumesh-mullath-prince2%C2%AE-9b163644/",
        ],
    }
    founder_node = {
        "@type": "Person", "@id": f"{SITE_URL}/#founder", "name": "Sumesh Mullath", "jobTitle": "Founder", "url": f"{SITE_URL}/about",
        "sameAs": ["https://www.linkedin.com/in/sumesh-mullath-prince2%C2%AE-9b163644/"],
    }

    def breadcrumb_ld(name, path):
        return {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": name, "item": f"{SITE_URL}{path}"},
            ],
        }

    def video_list_ld(vlist, category):
        return {
            "@type": "ItemList",
            "name": f"DailyPost365 {category} Videos",
            "itemListElement": [
                {
                    "@type": "ListItem", "position": i + 1,
                    "item": {
                        "@type": "VideoObject", "name": t, "description": f"{t} — Original {category} video by DailyPost365.",
                        "thumbnailUrl": [f"https://i.ytimg.com/vi/{v}/sddefault.jpg", f"https://i.ytimg.com/vi/{v}/hqdefault.jpg"],
                        "uploadDate": BUILD_ISO, "embedUrl": f"https://www.youtube-nocookie.com/embed/{v}",
                        "contentUrl": f"https://www.youtube.com/{'shorts/' if sh else 'watch?v='}{v}",
                        "publisher": {"@id": f"{SITE_URL}/#organization"},
                    },
                }
                for i, (v, t, _, sh) in enumerate(vlist)
            ],
        }

    # --- PAGE 1: HOME (/) ---
    home_body = f"""
    <section class="hero-banner">
        <img src="/assets/webp/cricket.webp" alt="DailyPost365 Global Sports, 3D Engineering and Studios Hub" fetchpriority="high" decoding="async">
        <div class="hero-scrim"></div>
        <div class="hero-content">
            <span class="eyebrow"><i class="fas fa-bolt"></i> INDEPENDENT GLOBAL MEDIA, EDUCATION &amp; APP LAB</span>
            <h1 class="hero-title">Verified Sports, Interactive 3D Oil &amp; Gas Plant, Crypto Education &amp; Play Store Apps</h1>
            <p class="hero-desc">Founded and built independently by <strong>Sumesh Mullath</strong>. Explore clean, dedicated hubs powered strictly by official free-tier APIs, 100% copyright-free visuals, and UAE legal transparency.</p>
            <div class="hero-cta-row">
                <a href="/cricket" class="btn-primary"><i class="fas fa-baseball-ball"></i> Cricket Hub</a>
                <a href="/football" class="btn-ghost"><i class="fas fa-futbol" style="color:#ccff00;"></i> Football Hub</a>
                <a href="/energy" class="btn-ghost"><i class="fas fa-cube" style="color:#f59e0b;"></i> 3D Oil &amp; Gas Plant</a>
                <a href="/apps" class="btn-ghost"><i class="fab fa-google-play" style="color:#39ff14;"></i> Play Store Apps</a>
            </div>
        </div>
    </section>

    <section class="section-block">
        <div class="section-head">
            <div><span class="eyebrow">STRUCTURED PORTAL HUBS</span><h2 class="section-title">Explore All 6 DailyPost365 Divisions</h2></div>
            <span style="font-size:0.76rem;color:#94a3b8;">Last Verified: <time class="local-build-time" datetime="{BUILD_ISO}">{BUILD_HUMAN_UTC}</time></span>
        </div>
        <div class="grid-3">
            <a href="/cricket" class="card card-link">
                <span class="eyebrow"><i class="fas fa-baseball-ball"></i> DIVISION 01</span>
                <h3 style="margin:0 0 8px 0;">Cricket Match Center</h3>
                <p style="font-size:0.84rem;color:#94a3b8;margin:0;">Official CricketData.org live scores, Recent Results, Upcoming schedules, ICC Test/ODI/T20I rankings &amp; viral Shorts.</p>
            </a>
            <a href="/football" class="card card-link">
                <span class="eyebrow" style="color:#ccff00;"><i class="fas fa-futbol"></i> DIVISION 02</span>
                <h3 style="margin:0 0 8px 0;">Football Match Center</h3>
                <p style="font-size:0.84rem;color:#94a3b8;margin:0;">Official Football-Data.org coverage for UCL, Premier League, La Liga, Serie A, Bundesliga &amp; Ligue 1 with local kickoffs.</p>
            </a>
            <a href="/energy" class="card card-link">
                <span class="eyebrow" style="color:#f59e0b;"><i class="fas fa-industry"></i> DIVISION 03</span>
                <h3 style="margin:0 0 8px 0;">Oil &amp; Gas 3D Academy</h3>
                <p style="font-size:0.84rem;color:#94a3b8;margin:0;">Interactive 3D offshore FPSO/FLNG process plant plus chronological Part 1&rarr;6 FPSO &amp; Part 1&rarr;4 FLNG engineering courses.</p>
            </a>
            <a href="/crypto" class="card card-link">
                <span class="eyebrow" style="color:#39ff14;"><i class="fas fa-chart-line"></i> DIVISION 04</span>
                <h3 style="margin:0 0 8px 0;">Crypto Education Terminal</h3>
                <p style="font-size:0.84rem;color:#94a3b8;margin:0;">Live USD/AED market pulse, TradingView BTC/USDT chart, VARA/SCA risk warnings &amp; 10 educational chart breakdowns.</p>
            </a>
            <a href="/studios" class="card card-link">
                <span class="eyebrow" style="color:#c084fc;"><i class="fas fa-film"></i> DIVISION 05</span>
                <h3 style="margin:0 0 8px 0;">DailyPost365 Studios</h3>
                <p style="font-size:0.84rem;color:#94a3b8;margin:0;">100% copyright-free 8K AI cinematic survival epics, original Sasha Vane music albums &amp; dramatic vertical Shorts.</p>
            </a>
            <a href="/apps" class="card card-link" style="border-color:rgba(57,255,20,0.4);">
                <span class="eyebrow" style="color:#38bdf8;"><i class="fab fa-google-play"></i> DIVISION 06</span>
                <h3 style="margin:0 0 8px 0;">Play Store Apps &amp; Roadmap</h3>
                <p style="font-size:0.84rem;color:#94a3b8;margin:0;">Launching soon on Google Play: Cricket Strategy &amp; Field-Setting App for bowlers, Cricket Gaming App &amp; upcoming programs.</p>
            </a>
        </div>
    </section>

    <section class="section-block">
        <div class="section-head">
            <div><span class="eyebrow" style="color:#f59e0b;"><i class="fas fa-cube"></i> INTERACTIVE 3D LAB SHOWCASE</span><h2 class="section-title">Explore 3D Oil &amp; Gas, Cricket &amp; Football Labs</h2></div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <a href="/energy" class="btn-ghost">Oil &amp; Gas 3D &rarr;</a>
                <a href="/cricket" class="btn-ghost">Cricket 3D &rarr;</a>
                <a href="/football" class="btn-ghost">Football 3D &rarr;</a>
            </div>
        </div>
        {render_home_3d_switcher()}
    </section>

    <section class="section-block">
        {x_telemetry_html}
    </section>

    <section class="section-block">
        <div class="grid-2">
            <div class="card" style="border:2px solid rgba(57,255,20,0.45);">
                <span class="eyebrow"><i class="fab fa-google-play"></i> GOOGLE PLAY LAUNCH SLOT</span>
                <h2 style="font-size:1.35rem;margin:0 0 10px 0;">Cricket Strategy &amp; Field-Setting App</h2>
                <p style="font-size:0.88rem;color:#cbd5e1;margin:0 0 16px 0;">Built independently for <strong>bowlers, captains, and coaches</strong> to configure tactical field placements, powerplay/death-over setups, and bowling plans right on Android. Official Play Store download link activates here at launch.</p>
                <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">{play_store_cta(PLAY_STORE_CRICKET_STRATEGY_URL, "Cricket Strategy App")}<a href="/apps" class="btn-ghost">Full App Roadmap &rarr;</a></div>
            </div>
            <div class="card">
                <span class="eyebrow" style="color:#38bdf8;"><i class="fas fa-user-shield"></i> FOUNDER SPOTLIGHT</span>
                <h2 style="font-size:1.35rem;margin:0 0 10px 0;">Founded Solo by Sumesh Mullath</h2>
                <p style="font-size:0.88rem;color:#cbd5e1;margin:0 0 16px 0;">Every video course, verified scoreboard, 3D engineering model, AI film, and upcoming mobile app under DailyPost365 is conceived and built independently by <strong>Sumesh Mullath</strong>—with 100% copyright-free assets and UAE legal compliance.</p>
                <div style="display:flex;flex-wrap:wrap;gap:10px;"><a href="/about" class="btn-ghost">Read Founder &amp; Mission &rarr;</a><a href="/legal" class="btn-ghost" style="color:#facc15;">UAE Legal &amp; Privacy &rarr;</a></div>
            </div>
        </div>
    </section>

    <section class="section-block">
        <div class="risk-banner">
            <strong>Overall Website Legal Notice (UAE Compliant):</strong> DailyPost365 is an independent educational &amp; informational platform by <strong>Sumesh Mullath</strong> (UAE Media Law 55/2023, Copyright Law 38/2021, PDPL 45/2021, Cybercrimes Law 34/2021). Crypto information is strictly educational (not VARA/SCA licensed financial advice). 3D Oil &amp; Gas models are conceptual visuals (not ASME/ASTM engineering advice). <a href="/legal" style="color:#fff;font-weight:800;text-decoration:underline;">Read Full Disclaimers &rarr;</a>
        </div>
    </section>
    """

    # --- PAGE 2: CRICKET (/cricket) ---
    cricket_body = f"""
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Cricket Match Center</span></nav>
    <section class="hero-banner" style="min-height:240px;">
        <img src="/assets/webp/cricket.webp" alt="DailyPost365 Cricket Scoreboard and Tactical Highlights" fetchpriority="high">
        <div class="hero-scrim"></div>
        <div class="hero-content">
            <span class="eyebrow"><i class="fas fa-baseball-ball"></i> OFFICIAL CRICKETDATA.ORG API HUB</span>
            <h1 class="hero-title">Cricket Scoreboard, ICC Rankings &amp; Highlights</h1>
            <p class="hero-desc">Verified Live, Recent Results, Upcoming schedules (local timezone), ICC Test/ODI/T20I rankings, and original copyright-free cricket analysis videos.</p>
        </div>
    </section>
    <section class="section-block">
        <div class="section-head">
            <div><span class="eyebrow"><i class="fas fa-cube"></i> 3D TACTICAL FIELD-SETTING LAB</span><h2 class="section-title">Interactive 3D Cricket Stadium &amp; Bowler Presets</h2></div>
            <a href="/apps" class="btn-ghost" style="color:#10b981;border-color:rgba(16,185,129,0.45);"><i class="fab fa-google-play"></i> Full App Launching Soon &rarr;</a>
        </div>
        {render_cricket_3d_widget()}
    </section>
    <section class="section-block">
        <div class="section-head">
            <h2 class="section-title">Live &amp; Recent Cricket Scoreboard</h2>
            <span style="font-size:0.76rem;color:#94a3b8;">Last Verified: <time class="local-build-time" datetime="{BUILD_ISO}">{BUILD_HUMAN_UTC}</time></span>
        </div>
        <div class="tab-bar" role="tablist">
            <button type="button" role="tab" aria-selected="true" class="tab-btn cr-tab-btn active" onclick="switchCrTab('live', this)">Live Now</button>
            <button type="button" role="tab" aria-selected="false" class="tab-btn cr-tab-btn" onclick="switchCrTab('results', this)">Recent Results</button>
            <button type="button" role="tab" aria-selected="false" class="tab-btn cr-tab-btn" onclick="switchCrTab('fixtures', this)">Upcoming</button>
            <button type="button" role="tab" aria-selected="false" class="tab-btn cr-tab-btn" onclick="switchCrTab('tables', this)">ICC Rankings</button>
            <button type="button" role="tab" aria-selected="false" class="tab-btn cr-tab-btn" onclick="switchCrTab('news', this)">Latest News</button>
        </div>
        <div class="scoreboard-box">
            <div id="cr-live-tab" class="sb-grid" style="display:grid;">{cr_live}</div>
            <div id="cr-results-tab" class="sb-grid" style="display:none;">{cr_results}</div>
            <div id="cr-fixtures-tab" class="sb-grid" style="display:none;">{cr_fixtures}</div>
            <div id="cr-tables-tab" style="display:none;">{cr_tables}</div>
            <div id="cr-news-tab" style="display:none;">{cr_news}</div>
        </div>
    </section>
    <section class="section-block">
        <div class="section-head">
            <h2 class="section-title">Cricket Analysis Shorts (@dailypost365cricketfootball)</h2>
            <a href="/apps" class="btn-ghost" style="color:#39ff14;border-color:rgba(57,255,20,0.45);"><i class="fab fa-google-play"></i> Cricket Strategy App &rarr;</a>
        </div>
        <div class="grid-4">{cr_cards_html}</div>
    </section>
    """

    # --- PAGE 3: FOOTBALL (/football) ---
    football_body = f"""
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Football Match Center</span></nav>
    <section class="hero-banner" style="min-height:240px;">
        <img src="/assets/webp/football.webp" alt="DailyPost365 Global Football Match Center" fetchpriority="high">
        <div class="hero-scrim"></div>
        <div class="hero-content">
            <span class="eyebrow" style="color:#ccff00;"><i class="fas fa-futbol"></i> OFFICIAL FOOTBALL-DATA.ORG v4 API</span>
            <h1 class="hero-title">Football Scoreboard, Standings &amp; Stories</h1>
            <p class="hero-desc">100% approved coverage across UEFA Champions League, Premier League, La Liga, Serie A, Bundesliga &amp; Ligue 1—with automatic local kickoff times.</p>
        </div>
    </section>
    <section class="section-block">
        <div class="section-head">
            <div><span class="eyebrow" style="color:#22c55e;"><i class="fas fa-cube"></i> 3D TACTICAL PITCH LAB</span><h2 class="section-title">Interactive 3D Football Stadium &amp; Formations</h2></div>
            <span style="font-size:0.76rem;color:#94a3b8;">Click Formations &bull; Drag to Rotate 360&deg;</span>
        </div>
        {render_football_3d_widget()}
    </section>
    <section class="section-block">
        <div class="section-head">
            <h2 class="section-title">Global Football Scoreboard</h2>
            <span style="font-size:0.76rem;color:#94a3b8;">Verified: <time class="local-build-time" datetime="{BUILD_ISO}">{BUILD_HUMAN_UTC}</time></span>
        </div>
        <div class="tab-bar" role="tablist">
            <button type="button" role="tab" aria-selected="true" class="tab-btn fb-tab-btn active" onclick="switchFbTab('live', this)">Live &amp; Recent Results</button>
            <button type="button" role="tab" aria-selected="false" class="tab-btn fb-tab-btn" onclick="switchFbTab('fixtures', this)">Upcoming Fixtures</button>
            <button type="button" role="tab" aria-selected="false" class="tab-btn fb-tab-btn" onclick="switchFbTab('tables', this)">League Tables</button>
            <button type="button" role="tab" aria-selected="false" class="tab-btn fb-tab-btn" onclick="switchFbTab('news', this)">Latest News</button>
        </div>
        <div id="fb-league-filters" style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;">
            <button type="button" class="sub-pill-btn active" onclick="filterFbLeague('ALL', this)">All Leagues</button>
            <button type="button" class="sub-pill-btn" onclick="filterFbLeague('UCL', this)">UCL</button>
            <button type="button" class="sub-pill-btn" onclick="filterFbLeague('EPL', this)">Premier League</button>
            <button type="button" class="sub-pill-btn" onclick="filterFbLeague('LALIGA', this)">La Liga</button>
            <button type="button" class="sub-pill-btn" onclick="filterFbLeague('SERIEA', this)">Serie A</button>
            <button type="button" class="sub-pill-btn" onclick="filterFbLeague('BUNDES', this)">Bundesliga</button>
            <button type="button" class="sub-pill-btn" onclick="filterFbLeague('LIGUE1', this)">Ligue 1</button>
        </div>
        <div class="scoreboard-box">
            <div id="fb-live-tab" class="sb-grid" style="display:grid;">{fb_live_html}</div>
            <div id="fb-fixtures-tab" class="sb-grid" style="display:none;">{fb_fix_html}</div>
            <div id="fb-tables-tab" style="display:none;">{fb_tables}</div>
            <div id="fb-news-tab" style="display:none;">{fb_news}</div>
        </div>
    </section>
    <section class="section-block">
        <h2 class="section-title" style="margin-bottom:18px;">Football Stories &amp; Player Profiles</h2>
        <div class="grid-5">{fb_cards_html}</div>
    </section>
    """

    # --- PAGE 4: 3D OIL & GAS (/energy) ---
    energy_body = f"""
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Oil &amp; Gas 3D Academy</span></nav>
    <section class="section-head">
        <div>
            <span class="eyebrow" style="color:#f59e0b;"><i class="fas fa-industry"></i> INTERACTIVE 3D PROCESS PLANT &amp; VIDEO COURSES</span>
            <h1 class="section-title">Oil &amp; Gas Engineering: 3D Offshore Process Plant, FPSO &amp; FLNG</h1>
            <p class="section-sub">Explore our procedural 3D FPSO/FLNG process plant (100% original copyright-free Three.js visualization) and watch the complete step-by-step FPSO (Part 1&rarr;6) and FLNG (Part 1&rarr;4) engineering courses.</p>
        </div>
        <a href="https://www.youtube.com/@oilandgasDailyPost365" target="_blank" rel="noopener noreferrer" class="btn-ghost"><i class="fab fa-youtube" style="color:#ef4444;"></i> @oilandgasDailyPost365</a>
    </section>
    {render_oil_gas_plant_widget()}
    <section class="section-block">
        <h2 class="section-title" style="margin-bottom:16px;">FPSO Systems — Floating Refinery Complete Series (Part 1 &rarr; 6)</h2>
        <div class="grid-3">{fpso_cards_html}</div>
    </section>
    <section class="section-block">
        <h2 class="section-title" style="margin-bottom:16px;">FLNG Systems — Floating Cryogenic Refinery (Part 1 &rarr; 4)</h2>
        <div class="grid-4">{flng_cards_html}</div>
    </section>
    <section class="section-block">
        <div class="risk-banner"><strong>Engineering Education Disclaimer:</strong> All 3D plant models and FPSO/FLNG educational videos are conceptual learning materials only and do not constitute licensed engineering design, safety certification, or ASME/ASTM/API/ISO regulatory compliance advice.</div>
    </section>
    """

    # --- PAGE 5: CRYPTO EDUCATION (/crypto) ---
    crypto_body = f"""
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Crypto Education Terminal</span></nav>
    <section class="risk-banner" style="margin-bottom:22px;">
        <strong><i class="fas fa-exclamation-triangle"></i> Mandatory Virtual Asset Educational Risk Warning (UAE VARA &amp; SCA Aligned):</strong>
        All cryptocurrency market prices, TradingView charts, and educational videos on DailyPost365 are strictly objective educational content only—<strong>not</strong> financial, investment, or trading advice, and <strong>not</strong> a solicitation to buy, sell, or hold any virtual asset. Digital assets are highly volatile and carry risk of total capital loss. Market data powered by <a href="https://www.coingecko.com/" target="_blank" rel="noopener noreferrer" style="color:#39ff14;">CoinGecko</a> &amp; Binance Public Market APIs.
    </section>
    <section class="section-head">
        <div>
            <span class="eyebrow"><i class="fas fa-chart-line"></i> CRYPTO EDUCATIONAL HUB</span>
            <h1 class="section-title">Live BTC/USDT Chart &amp; Educational Technical Breakdowns</h1>
            <p class="section-sub">Toggle USD / AED in the top market strip and explore 10 bite-sized educational chart tutorials from @dailyposteducationalnews.</p>
        </div>
        <a href="https://www.youtube.com/@dailyposteducationalnews" target="_blank" rel="noopener noreferrer" class="btn-ghost"><i class="fab fa-youtube" style="color:#ef4444;"></i> @dailyposteducationalnews</a>
    </section>
    <section class="section-block" style="margin-top:0;margin-bottom:28px;">
        {x_telemetry_html}
    </section>
    <div class="card" style="padding:6px;margin-bottom:36px;">
        <div style="position:relative;width:100%;aspect-ratio:16/9;min-height:380px;border-radius:10px;overflow:hidden;">
            <div id="whale-master-terminal" style="width:100%;height:100%;"></div>
        </div>
    </div>
    <section class="section-block">
        <h2 class="section-title" style="margin-bottom:18px;">Crypto Educational Video Library</h2>
        <div class="grid-5">{crypto_cards_html}</div>
    </section>
    """

    # --- PAGE 6: STUDIOS (/studios) ---
    studios_body = f"""
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>DailyPost365 Studios</span></nav>
    <section class="section-head">
        <div>
            <span class="eyebrow" style="color:#c084fc;"><i class="fas fa-film"></i> 100% ORIGINAL 8K AI CINEMA &amp; MUSIC</span>
            <h1 class="section-title">DailyPost365 Studios (@DailyPost365Studios)</h1>
            <p class="section-sub">Independent widescreen survival epics, original Sasha Vane music albums, and vertical cinematic shorts—created 100% copyright-free.</p>
        </div>
        <a href="https://www.youtube.com/@DailyPost365Studios" target="_blank" rel="noopener noreferrer" class="btn-primary"><i class="fab fa-youtube"></i> Subscribe on YouTube</a>
    </section>
    <section class="section-block" style="margin-top:24px;">
        <h2 class="section-title" style="font-size:1.4rem;margin-bottom:14px;">Flagship Feature: The Last Unspoken Word (8K AI Cinema)</h2>
        {st_flagship_html}
    </section>
    <section class="section-block">
        <h2 class="section-title" style="font-size:1.4rem;margin-bottom:16px;">Original Music Visualizers &amp; Dramatic Shorts</h2>
        <div class="grid-3">{st_shorts_html}</div>
    </section>
    """

    # --- PAGE 7: PLAY STORE APPS & ROADMAP (/apps) ---
    apps_body = f"""
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Play Store Apps &amp; Roadmap</span></nav>
    <section class="section-head">
        <div>
            <span class="eyebrow"><i class="fab fa-google-play"></i> INDEPENDENT MOBILE APP LAB</span>
            <h1 class="section-title">Google Play Apps &amp; Future Programs</h1>
            <p class="section-sub">DailyPost365 is launching a suite of independent Android apps built by Founder <strong>Sumesh Mullath</strong>—starting with our flagship tactical Cricket Strategy App for bowlers and captains.</p>
        </div>
    </section>
    <div class="grid-2" style="margin-bottom:28px;">
        <div class="card" style="border:2px solid rgba(57,255,20,0.55);">
            <span class="eyebrow">FLAGSHIP GOOGLE PLAY LAUNCH</span>
            <h2 style="margin:0 0 10px 0;">Cricket Strategy &amp; Field-Setting App</h2>
            <p style="font-size:0.9rem;color:#cbd5e1;margin:0 0 14px 0;">Purpose-built for <strong>bowlers, captains, and coaches</strong> to plan exact field placements, powerplay &amp; death-over presets, line-and-length matchups, and bowling tactics directly on Android.</p>
            <ul style="font-size:0.84rem;color:#cbd5e1;padding-left:18px;margin:0 0 18px 0;line-height:1.7;">
                <li>Interactive cricket ground field-setting canvas with customizable fielder positions</li>
                <li>Attacking, ring, spin, pace &amp; death-over tactical presets</li>
                <li>Official Google Play Store download link activates right here on launch day</li>
            </ul>
            {play_store_cta(PLAY_STORE_CRICKET_STRATEGY_URL, "Cricket Strategy App", "#39ff14")}
        </div>
        <div class="card" style="border:1px solid rgba(56,189,248,0.45);">
            <span class="eyebrow" style="color:#38bdf8;">IN DEVELOPMENT &bull; MOBILE GAMING</span>
            <h2 style="margin:0 0 10px 0;">DailyPost365 Cricket Gaming App</h2>
            <p style="font-size:0.9rem;color:#cbd5e1;margin:0 0 14px 0;">An engaging, fast-paced interactive cricket game built for mobile fans—blending tactical shot/bowling decisions with accessible arcade sessions.</p>
            <ul style="font-size:0.84rem;color:#cbd5e1;padding-left:18px;margin:0 0 18px 0;line-height:1.7;">
                <li>Tactical crunch-over match scenarios inspired by international &amp; T20 cricket</li>
                <li>Optimized for smooth performance across mid-range and flagship Android phones</li>
                <li>Direct Play Store download button activates automatically upon release</li>
            </ul>
            {play_store_cta(PLAY_STORE_CRICKET_GAMING_URL, "Cricket Gaming App", "#38bdf8")}
        </div>
    </div>
    <h2 class="section-title" style="font-size:1.35rem;margin-bottom:16px;">Upcoming Multi-Program Pipeline</h2>
    <div class="grid-4">
        <div class="card"><span class="eyebrow">PROGRAM 01</span><h3 style="margin:0 0 6px 0;font-size:1rem;">DailyPost365 Companion App</h3><p style="font-size:0.82rem;color:#94a3b8;margin:0;">Unified Android hub for verified scoreboards, sports news &amp; educational playlists.</p></div>
        <div class="card"><span class="eyebrow" style="color:#f59e0b;">PROGRAM 02</span><h3 style="margin:0 0 6px 0;font-size:1rem;">Offshore Engineering Guide</h3><p style="font-size:0.82rem;color:#94a3b8;margin:0;">Interactive pocket reference, diagrams &amp; technical quizzes for FPSO/FLNG learners.</p></div>
        <div class="card"><span class="eyebrow" style="color:#38bdf8;">PROGRAM 03</span><h3 style="margin:0 0 6px 0;font-size:1rem;">Bowler Analytics Tracker</h3><p style="font-size:0.82rem;color:#94a3b8;margin:0;">Spell &amp; economy tracker helping club bowlers map line, length &amp; wicket zones.</p></div>
        <div class="card"><span class="eyebrow" style="color:#c084fc;">PROGRAM 04</span><h3 style="margin:0 0 6px 0;font-size:1rem;">Crypto Literacy Toolkit</h3><p style="font-size:0.82rem;color:#94a3b8;margin:0;">Educational terminology &amp; market risk fundamentals (strictly non-advisory).</p></div>
    </div>
    """

    # --- PAGE 8: ABOUT & FOUNDER (/about) ---
    about_body = f"""
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>About &amp; Founder</span></nav>
    <section class="card" style="margin-bottom:28px;">
        <span class="eyebrow">ABOUT DAILYPOST365 &bull; INDEPENDENT SOLO INITIATIVE</span>
        <h1 class="hero-title" style="font-size:clamp(1.6rem,3vw,2.3rem);margin-bottom:14px;">Founded &amp; Built Independently by Sumesh Mullath</h1>
        <p style="font-size:0.95rem;color:#cbd5e1;line-height:1.75;"><strong>DailyPost365</strong> (<code>dailypost365.com</code>) is an independent digital media studio, educational knowledge hub, and mobile application lab founded and operated solo by <strong>Sumesh Mullath</strong>. Every video series, interactive 3D engineering visualization, verified sports scoreboard, 8K AI cinematic production, and upcoming Google Play application is conceived and built independently from the ground up.</p>
        <p style="font-size:0.95rem;color:#cbd5e1;line-height:1.75;margin-bottom:0;">Our mission is straightforward: combine structured engineering clarity, modern AI creativity, strict 15-Stage Fact Verification, and 100% copyright-free production standards to deliver trustworthy sports, energy, crypto education, cinema, and mobile tools free to audiences worldwide.</p>
    </section>
    <div class="grid-3" style="margin-bottom:28px;">
        <div class="card"><span class="eyebrow">PILLAR 01</span><h2 style="font-size:1.15rem;margin:0 0 8px 0;">15-Stage Quality Governance</h2><p style="font-size:0.84rem;color:#94a3b8;margin:0;">Multi-phase verification checking real-world match facts, full-time accuracy, copyright safe-harbor compliance, and transparent source attribution.</p></div>
        <div class="card"><span class="eyebrow" style="color:#38bdf8;">PILLAR 02</span><h2 style="font-size:1.15rem;margin:0 0 8px 0;">100% Copyright-Free Standard</h2><p style="font-size:0.84rem;color:#94a3b8;margin:0;">Zero unauthorized broadcast clips, zero scraped endpoints. Every 3D plant visualization, studio film, and educational course is original and royalty-free.</p></div>
        <div class="card"><span class="eyebrow" style="color:#f59e0b;">PILLAR 03</span><h2 style="font-size:1.15rem;margin:0 0 8px 0;">Official Free-Tier Ecosystem</h2><p style="font-size:0.84rem;color:#94a3b8;margin:0;">Built cleanly on approved free-tier APIs (CricketData.org, Football-Data.org, CoinGecko, TradingView) and zero-bloat static architecture.</p></div>
    </div>
    """

    # --- PAGE 9: UAE LEGAL, DISCLAIMERS & PRIVACY (/legal) ---
    legal_body = """
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>UAE Legal Disclaimers &amp; Privacy Policy</span></nav>
    <section class="card" style="display:flex;flex-direction:column;gap:18px;">
        <div>
            <span class="eyebrow" style="color:#facc15;"><i class="fas fa-balance-scale"></i> UAE REGULATORY &amp; COPYRIGHT TRANSPARENCY</span>
            <h1 class="section-title">Overall Website Disclaimers, Copyright Safe-Harbor &amp; UAE PDPL Privacy Policy</h1>
            <p class="section-sub">Applicable across all DailyPost365 web pages, interactive 3D visualizations, educational videos, and upcoming mobile apps founded independently by <strong>Sumesh Mullath</strong>.</p>
        </div>
        <div>
            <h2 style="font-size:1.15rem;color:#facc15;margin-bottom:6px;">1. Independent Educational &amp; Non-Commercial Notice (UAE Media Regulation Law No. 55 of 2023)</h2>
            <p style="font-size:0.88rem;color:#cbd5e1;margin:0;">DailyPost365 operates as an independent personal educational, informational, and creative studio portal founded solo by Sumesh Mullath. It does not operate as a licensed commercial media broadcaster, news agency, or regulated business entity within the UAE mainland or free zones.</p>
        </div>
        <div>
            <h2 style="font-size:1.15rem;color:#facc15;margin-bottom:6px;">2. Mandatory Virtual Asset Risk Warning (Dubai VARA &amp; UAE SCA Aligned)</h2>
            <p style="font-size:0.88rem;color:#cbd5e1;margin:0;">All cryptocurrency prices, TradingView charts, and educational videos are published strictly for objective educational awareness. Nothing on DailyPost365 constitutes financial, investment, trading, brokerage, or regulated virtual-asset advice, nor a promotion or solicitation to buy, sell, or hold any digital asset. Virtual assets are highly volatile and may result in total loss of capital. Always consult a licensed advisor.</p>
        </div>
        <div>
            <h2 style="font-size:1.15rem;color:#facc15;margin-bottom:6px;">3. Copyright Compliance &amp; Official API Attributions (UAE Copyright Law No. 38 of 2021)</h2>
            <p style="font-size:0.88rem;color:#cbd5e1;margin:0;">All 3D Oil &amp; Gas plant models, graphics, educational courses, and @DailyPost365Studios productions are 100% original, copyright-free assets. External data is strictly sourced from official, approved free-tier APIs with full attribution: <strong>CricketData.org</strong> (cricket), <strong>Football-Data.org</strong> (football), <strong>CoinGecko</strong> &amp; <strong>Binance Public Market API</strong> (crypto), <strong>TradingView</strong> (charts), and official <strong>YouTube</strong> embeds of founder-owned channels. Zero unauthorized scraping or broadcast footage is used.</p>
        </div>
        <div>
            <h2 style="font-size:1.15rem;color:#facc15;margin-bottom:6px;">4. Personal Data Protection &amp; Zero-Tracking Policy (UAE PDPL — Federal Decree-Law No. 45 of 2021)</h2>
            <p style="font-size:0.88rem;color:#cbd5e1;margin:0;">DailyPost365 does not harvest, store, sell, or profile visitor personal data. Embedded YouTube videos use privacy-enhanced <code>youtube-nocookie.com</code> mode. Only optional display preferences (Cyber/Gold theme selection) are stored locally in your own browser storage.</p>
        </div>
        <div>
            <h2 style="font-size:1.15rem;color:#facc15;margin-bottom:6px;">5. Anti-Misinformation, Sports Independence &amp; Conceptual Engineering (UAE Law No. 34 of 2021)</h2>
            <p style="font-size:0.88rem;color:#cbd5e1;margin:0;">All live/recent scoreboards carry explicit verification timestamps and are unaffiliated with ICC, BCCI, IPL, FIFA, UEFA, or any sports federation or club. All Oil &amp; Gas 3D plant models and FPSO/FLNG tutorials are conceptual educational models only and do not constitute ASME/ASTM/API/ISO licensed engineering design or safety certification. Upcoming Google Play Store apps are pre-launch previews subject to change prior to official release.</p>
        </div>
    </section>
    """

    pages_spec = [
        ("home", "/", "index.html", "DailyPost365 | Live Cricket & Football, 3D Oil & Gas Plant, Crypto Education & Apps", "Independent sports scoreboards, interactive 3D Oil & Gas FPSO/FLNG plant, Crypto education, 8K AI Studios & upcoming Cricket Strategy App founded by Sumesh Mullath.", f"{SITE_URL}/assets/webp/cricket.webp", home_body, {"@context": "https://schema.org", "@graph": [org_node, founder_node, {"@type": "WebSite", "@id": f"{SITE_URL}/#website", "name": "DailyPost365", "url": f"{SITE_URL}/", "publisher": {"@id": f"{SITE_URL}/#organization"}, "potentialAction": {"@type": "SearchAction", "target": f"{SITE_URL}/?q={{search_term_string}}", "query-input": "required name=search_term_string"}}]}, True, False),
        ("cricket", "/cricket", "cricket/index.html", "Cricket Scoreboard, 3D Field Strategy & Highlights | DailyPost365", "Verified live cricket scores via official CricketData.org API, interactive 3D stadium bowler field-setting visualizer, ICC rankings & Shorts.", f"{SITE_URL}/assets/webp/cricket.webp", cricket_body, {"@context": "https://schema.org", "@graph": [org_node, breadcrumb_ld("Cricket", "/cricket"), video_list_ld(videos["cricket"], "Cricket")]}, True, False),
        ("football", "/football", "football/index.html", "Football Scoreboard, 3D Tactical Pitch & League Tables | DailyPost365", "Official Football-Data.org live scores, interactive 3D tactical formation pitch (4-3-3, 4-2-3-1, 3-5-2), and Top-10 standings for Europe's top 6 leagues.", f"{SITE_URL}/assets/webp/football.webp", football_body, {"@context": "https://schema.org", "@graph": [org_node, breadcrumb_ld("Football", "/football"), video_list_ld(videos["football"], "Football")]}, True, False),
        ("energy", "/energy", "energy/index.html", "Interactive 3D Oil & Gas Process Plant, FPSO & FLNG Courses | DailyPost365", "Explore a live interactive 3D offshore FPSO/FLNG process plant and complete Part 1-6 FPSO & Part 1-4 FLNG engineering video courses.", f"{SITE_URL}/assets/webp/oil_gas.webp", energy_body, {"@context": "https://schema.org", "@graph": [org_node, breadcrumb_ld("3D Oil & Gas", "/energy"), video_list_ld(videos["fpso"] + videos["flng"], "Oil & Gas Engineering")]}, True, False),
        ("crypto", "/crypto", "crypto/index.html", "Crypto Education Terminal & Live USD/AED Market Pulse | DailyPost365", "Live BTC/USDT TradingView chart, USD/AED crypto tracker, UAE VARA/SCA risk notice, and 10 educational technical breakdown Shorts.", f"{SITE_URL}/assets/webp/btc.webp", crypto_body, {"@context": "https://schema.org", "@graph": [org_node, breadcrumb_ld("Crypto Education", "/crypto"), video_list_ld(videos["crypto"], "Crypto Education")]}, False, True),
        ("studios", "/studios", "studios/index.html", "DailyPost365 Studios — 8K AI Cinema & Original Music Albums", "Watch 100% copyright-free 8K AI cinematic survival epics, Sasha Vane official music visualizers, and dramatic vertical Shorts.", f"{SITE_URL}/assets/webp/btc.webp", studios_body, {"@context": "https://schema.org", "@graph": [org_node, breadcrumb_ld("Studios", "/studios"), video_list_ld(videos["studios"], "DailyPost365 Studios")]}, False, False),
        ("apps", "/apps", "apps/index.html", "Cricket Strategy App (Google Play) & Future Apps Roadmap | DailyPost365", "Upcoming independent Android apps by Sumesh Mullath: Cricket Strategy & Field-Setting App for bowlers, Cricket Gaming App, and multi-program roadmap.", f"{SITE_URL}/assets/webp/cricket.webp", apps_body, {"@context": "https://schema.org", "@graph": [org_node, founder_node, breadcrumb_ld("Apps & Roadmap", "/apps"), {"@type": "SoftwareApplication", "name": "DailyPost365 Cricket Strategy & Field-Setting App", "operatingSystem": "Android", "applicationCategory": "SportsApplication", "author": {"@id": f"{SITE_URL}/#founder"}, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}]}, False, False),
        ("about", "/about", "about/index.html", "About DailyPost365 & Founder Sumesh Mullath", "Founded and built independently by Sumesh Mullath — learn about DailyPost365's 15-Stage Quality Governance Audit and 100% copyright-free commitment.", f"{SITE_URL}/assets/webp/btc.webp", about_body, {"@context": "https://schema.org", "@graph": [org_node, founder_node, breadcrumb_ld("About & Founder", "/about")]}, False, False),
        ("legal", "/legal", "legal/index.html", "UAE Legal Disclaimers, Copyright Safe-Harbor & PDPL Privacy Policy | DailyPost365", "Full UAE legal compliance notice (Media Law 55/2023, Copyright Law 38/2021, PDPL 45/2021, Cybercrimes Law 34/2021, VARA/SCA risk warnings) and official API attributions.", f"{SITE_URL}/assets/webp/btc.webp", legal_body, {"@context": "https://schema.org", "@graph": [org_node, breadcrumb_ld("UAE Legal & Privacy", "/legal")]}, False, False),
    ]

    generated_files = {}

    for slug, route_path, rel_file, title, desc, og_img, body, ld, inc_three, inc_tv in pages_spec:
        html_out = render_page(slug, route_path, title, desc, og_img, body, ld, crypto_seed, ticker_html, include_three=inc_three, include_tv=inc_tv)
        if re.findall(r"\{\{[A-Z0-9_]+\}\}", html_out):
            raise RuntimeError(f"Unreplaced token in {rel_file}")
        full_path = os.path.join(base_dir, *rel_file.split("/"))
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(html_out)
        generated_files[rel_file] = html_out
        print(f"[OK] Built {rel_file} ({len(html_out):,} bytes)")

    # Build dynamic sitemap.xml (ALL 9 clean URLs + UTC lastmod)
    sm_urls = "\n".join(
        f"  <url>\n    <loc>{SITE_URL}{rp}</loc>\n    <lastmod>{BUILD_ISO}</lastmod>\n    <changefreq>{'hourly' if sl in ['home','cricket','football','crypto'] else 'weekly'}</changefreq>\n    <priority>{'1.0' if sl == 'home' else '0.85'}</priority>\n  </url>"
        for sl, rp, *_ in pages_spec
    )
    sitemap_xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm_urls}\n</urlset>\n'
    with open(os.path.join(base_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap_xml)
    generated_files["sitemap.xml"] = sitemap_xml

    # Build dynamic video-sitemap.xml (ALL 33 YouTube videos!)
    cat_route = {"cricket": "/cricket", "football": "/football", "fpso": "/energy", "flng": "/energy", "crypto": "/crypto", "studios": "/studios"}
    v_entries = []
    for cat, vlist in videos.items():
        loc = f"{SITE_URL}{cat_route[cat]}"
        v_blocks = "".join(
            f"    <video:video>\n"
            f"      <video:thumbnail_loc>https://i.ytimg.com/vi/{vid}/sddefault.jpg</video:thumbnail_loc>\n"
            f"      <video:title>{html_lib.escape(t)}</video:title>\n"
            f"      <video:description>{html_lib.escape(t)} — Original DailyPost365 video.</video:description>\n"
            f"      <video:player_loc>https://www.youtube-nocookie.com/embed/{vid}</video:player_loc>\n"
            f"    </video:video>\n"
            for vid, t, _, _ in vlist
        )
        v_entries.append(f"  <url>\n    <loc>{loc}</loc>\n{v_blocks}  </url>")
    video_sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n'
        + "\n".join(v_entries)
        + "\n</urlset>\n"
    )
    with open(os.path.join(base_dir, "video-sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(video_sitemap_xml)
    generated_files["video-sitemap.xml"] = video_sitemap_xml

    # Build unified search_index.json
    search_items = [
        {"title": "Cricket Match Center & Live Scoreboard", "category": "Hub • Cricket", "href": "/cricket", "tags": "cricket scores icc rankings ipl"},
        {"title": "Football Match Center (UCL, Premier League, La Liga)", "category": "Hub • Football", "href": "/football", "tags": "football soccer standings tables"},
        {"title": "Interactive 3D Oil & Gas Offshore Process Plant", "category": "3D Engineering", "href": "/energy", "tags": "oil gas 3d plant fpso flng refinery flare lng"},
        {"title": "DailyPost365Telemetry on X (@DailyPostW92945) — Daily Crypto Briefings & Fear & Greed", "category": "X • Crypto Telemetry", "href": "/crypto", "tags": "x twitter dailypostw92945 fear greed btc eth sol wrap"},
        {"title": "Crypto Education Terminal (USD / AED + TradingView)", "category": "Hub • Crypto", "href": "/crypto", "tags": "bitcoin btc eth sol sui bnb aed vara"},
        {"title": "DailyPost365 Studios (8K AI Cinema & Music Albums)", "category": "Hub • Studios", "href": "/studios", "tags": "8k cinema sasha vane music movies"},
        {"title": "Cricket Strategy & Field-Setting App (Google Play — Launching Soon)", "category": "Apps • Play Store", "href": "/apps", "tags": "bowler field setting strategy android play store"},
        {"title": "DailyPost365 Cricket Gaming App (In Development)", "category": "Apps • Play Store", "href": "/apps", "tags": "cricket game mobile android"},
        {"title": "About DailyPost365 & Founder Sumesh Mullath", "category": "Founder & Mission", "href": "/about", "tags": "sumesh mullath founder independent 15 stage audit"},
        {"title": "UAE Legal Disclaimers, Copyright & PDPL Privacy Policy", "category": "Legal & Privacy", "href": "/legal", "tags": "uae law vara pdpl copyright disclaimer privacy"},
    ]
    for m in cr_matches[:12]:
        search_items.append({"title": m["title"], "category": f"Cricket • {m['bucket']}", "href": "/cricket", "tags": m["status"]})
    for m in fb_matches[:12]:
        search_items.append({"title": f"{m['home_raw']} vs {m['away_raw']}", "category": f"Football • {m['league']}", "href": "/football", "tags": m["status"]})
    for cat, vlist in videos.items():
        for _, t, b, _ in vlist:
            search_items.append({"title": t, "category": f"Video • {b}", "href": cat_route[cat], "tags": f"{cat} youtube"})

    os.makedirs(os.path.join(base_dir, "data"), exist_ok=True)
    search_json = json.dumps({"updated_utc": BUILD_ISO, "items": search_items}, indent=2)
    with open(os.path.join(base_dir, "data", "search_index.json"), "w", encoding="utf-8") as f:
        f.write(search_json)
    generated_files["data/search_index.json"] = search_json

    return generated_files, base_dir


def compute_git_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("utf-8")
    return hashlib.sha1(header + data).hexdigest()


def sync_text_file(repo_obj, remote_path, content_str, commit_msg):
    local_sha = compute_git_sha(content_str.encode("utf-8"))
    try:
        remote_file = repo_obj.get_contents(remote_path, ref="main")
        if remote_file.sha != local_sha:
            repo_obj.update_file(remote_path, commit_msg, content_str, remote_file.sha)
            print(f"[OK] {remote_path} updated on GitHub.")
        else:
            print(f"[SKIP] {remote_path} unchanged.")
    except github.GithubException as ge:
        if ge.status == 404:
            repo_obj.create_file(remote_path, commit_msg, content_str)
            print(f"[OK] {remote_path} created on GitHub.")
        else:
            print(f"[WARN] Could not sync {remote_path}: {ge}")
    except Exception as exc:
        print(f"[WARN] Could not sync {remote_path}: {exc}")


def push_atomic_commit(repo_obj, file_map, commit_msg):
    """Push ALL changed files in 1 single atomic git commit (protects Vercel 100 deploys/day free limit!)."""
    ref = repo_obj.get_git_ref("heads/main")
    latest_sha = ref.object.sha
    base_commit = repo_obj.get_git_commit(latest_sha)
    base_tree = repo_obj.get_git_tree(base_commit.tree.sha, recursive=True)
    remote_shas = {item.path: item.sha for item in base_tree.tree if item.type == "blob"}

    tree_elements = []
    changed_paths = []
    for rel_path, content_str in file_map.items():
        local_sha = compute_git_sha(content_str.encode("utf-8"))
        if remote_shas.get(rel_path) != local_sha:
            blob = repo_obj.create_git_blob(content_str, "utf-8")
            tree_elements.append(
                github.InputGitTreeElement(path=rel_path, mode="100644", type="blob", sha=blob.sha)
            )
            changed_paths.append(rel_path)

    if not tree_elements:
        print("[SKIP] All files unchanged on GitHub — saved a Vercel rebuild!")
        return

    new_tree = repo_obj.create_git_tree(tree_elements, base_tree)
    new_commit = repo_obj.create_git_commit(commit_msg, new_tree, [base_commit])
    ref.edit(new_commit.sha)
    print(f"[OK] Atomic commit pushed ({len(changed_paths)} files in 1 deploy): {', '.join(changed_paths[:6])}{'...' if len(changed_paths) > 6 else ''}")


if __name__ == "__main__":
    generated_files, base_dir = generate_all_pages()

    if not TOKEN:
        print("[INFO] GITHUB_TOKEN not set in environment or local .env — all 9 pages & sitemaps built cleanly locally.")
    else:
        try:
            g = github.Github(auth=Auth.Token(TOKEN), timeout=60)
            repo = g.get_repo(REPO_NAME)
            skip_ci_deploy = False
            if os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("FORCE_DEPLOY") != "true":
                try:
                    latest_commits = list(repo.get_commits(path="index.html")[:1])
                    if latest_commits:
                        last_dt = latest_commits[0].commit.author.date
                        if last_dt.tzinfo is None:
                            last_dt = last_dt.replace(tzinfo=timezone.utc)
                        elapsed_mins = (datetime.now(timezone.utc) - last_dt).total_seconds() / 60.0
                        if elapsed_mins < 150:
                            print(f"[FREE-TIER GUARD] Last deploy was {elapsed_mins:.1f}m ago (<150m). Skipping commit.")
                            skip_ci_deploy = True
                except Exception:
                    pass

            if not skip_ci_deploy:
                all_to_sync = dict(generated_files)
                for static_rel in ["assets/dp365.css", "assets/dp365.js", "assets/dp365_3d.js", "assets/favicon.svg", "manifest.json", "vercel.json", ".vercelignore", "robots.txt", "data/x_feed.json", "data/featured_videos.json"]:
                    fp = os.path.join(base_dir, *static_rel.split("/"))
                    if os.path.exists(fp):
                        with open(fp, "r", encoding="utf-8") as sf:
                            all_to_sync[static_rel] = sf.read()
                push_atomic_commit(
                    repo,
                    all_to_sync,
                    "V113.0: 5 Distinct 3D Oil & Gas Models + 3D Cricket Field-Setting + 3D Football Formations + Day/Night/Gold Themes",
                )
        except Exception as e:
            print(f"[WARN] Remote GitHub sync skipped/failed: {type(e).__name__}: {getattr(e, 'status', '')}")

    print("[DONE] DailyPost365 V112.0 9-page static architecture complete.")
