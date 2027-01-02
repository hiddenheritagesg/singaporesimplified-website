#!/usr/bin/env python3
"""
Singapore Simplified: Daily Explore Data & Live Events Refresher
Zero external dependencies (Python 3 stdlib only).
Runs locally or automatically every morning at 6:00 AM SGT via GitHub Actions.

Sources (all free / public / open data):
- Singapore Gov Open Data (Data.gov.sg): NEA Hawker Centres, NHB Monuments,
  NHB Historic Sites, STB Tourist Attractions, NParks Parks, NLB Libraries
- OpenStreetMap Overpass API: Arts & Galleries, Sports & Climbing, Independent Cafes,
  Bookshops, Hobbies & Craft
- Public Schema.org Event JSON-LD feeds (Singapore): Live time-bound events
  (On Today, This Weekend, Ending Soon, Free)
- Optional STB TIH API (when STB_TIH_API_KEY env var is configured in GitHub Secrets)
"""

import concurrent.futures
import datetime
import html
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPLORE_DIR = os.path.join(ROOT, "explore")
CACHE_DIR = os.path.join(ROOT, ".cache_gov")
os.makedirs(EXPLORE_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

SGT = datetime.timezone(datetime.timedelta(hours=8))
NOW_SGT = datetime.datetime.now(SGT)
TODAY_STR = NOW_SGT.strftime("%Y-%m-%d")

# 104 Singapore MRT Stations
MRT_STATIONS = [
    {"name": "Raffles Place", "lat": 1.2839, "lng": 103.8515, "lines": "NSL · EWL"},
    {"name": "City Hall", "lat": 1.2932, "lng": 103.8522, "lines": "NSL · EWL"},
    {"name": "Dhoby Ghaut", "lat": 1.2990, "lng": 103.8457, "lines": "NSL · NEL · CCL"},
    {"name": "Orchard", "lat": 1.3044, "lng": 103.8318, "lines": "NSL · TEL"},
    {"name": "Somerset", "lat": 1.3005, "lng": 103.8390, "lines": "NSL"},
    {"name": "Marina Bay", "lat": 1.2764, "lng": 103.8546, "lines": "NSL · CCL · TEL"},
    {"name": "Bayfront", "lat": 1.2819, "lng": 103.8590, "lines": "CCL · DTL"},
    {"name": "Promenade", "lat": 1.2932, "lng": 103.8610, "lines": "CCL · DTL"},
    {"name": "Esplanade", "lat": 1.2936, "lng": 103.8554, "lines": "CCL"},
    {"name": "Bras Basah", "lat": 1.2969, "lng": 103.8507, "lines": "CCL"},
    {"name": "Bugis", "lat": 1.3005, "lng": 103.8560, "lines": "EWL · DTL"},
    {"name": "Lavender", "lat": 1.3074, "lng": 103.8630, "lines": "EWL"},
    {"name": "Kallang", "lat": 1.3115, "lng": 103.8714, "lines": "EWL"},
    {"name": "Aljunied", "lat": 1.3164, "lng": 103.8829, "lines": "EWL"},
    {"name": "Paya Lebar", "lat": 1.3177, "lng": 103.8926, "lines": "EWL · CCL"},
    {"name": "Eunos", "lat": 1.3198, "lng": 103.9032, "lines": "EWL"},
    {"name": "Bedok", "lat": 1.3240, "lng": 103.9300, "lines": "EWL"},
    {"name": "Tanah Merah", "lat": 1.3272, "lng": 103.9463, "lines": "EWL"},
    {"name": "Tampines", "lat": 1.3540, "lng": 103.9452, "lines": "EWL · DTL"},
    {"name": "Pasir Ris", "lat": 1.3730, "lng": 103.9493, "lines": "EWL"},
    {"name": "Changi Airport", "lat": 1.3574, "lng": 103.9885, "lines": "EWL"},
    {"name": "Expo", "lat": 1.3354, "lng": 103.9615, "lines": "EWL · DTL"},
    {"name": "Tanjong Pagar", "lat": 1.2765, "lng": 103.8457, "lines": "EWL"},
    {"name": "Outram Park", "lat": 1.2802, "lng": 103.8395, "lines": "EWL · NEL · TEL"},
    {"name": "Tiong Bahru", "lat": 1.2862, "lng": 103.8270, "lines": "EWL"},
    {"name": "Redhill", "lat": 1.2896, "lng": 103.8168, "lines": "EWL"},
    {"name": "Queenstown", "lat": 1.2945, "lng": 103.8061, "lines": "EWL"},
    {"name": "Commonwealth", "lat": 1.3025, "lng": 103.7983, "lines": "EWL"},
    {"name": "Buona Vista", "lat": 1.3072, "lng": 103.7902, "lines": "EWL · CCL"},
    {"name": "Clementi", "lat": 1.3151, "lng": 103.7652, "lines": "EWL"},
    {"name": "Jurong East", "lat": 1.3332, "lng": 103.7423, "lines": "NSL · EWL"},
    {"name": "Lakeside", "lat": 1.3443, "lng": 103.7209, "lines": "EWL"},
    {"name": "Boon Lay", "lat": 1.3386, "lng": 103.7061, "lines": "EWL"},
    {"name": "Pioneer", "lat": 1.3376, "lng": 103.6973, "lines": "EWL"},
    {"name": "Chinatown", "lat": 1.2844, "lng": 103.8435, "lines": "NEL · DTL"},
    {"name": "Maxwell", "lat": 1.2805, "lng": 103.8439, "lines": "TEL"},
    {"name": "Telok Ayer", "lat": 1.2821, "lng": 103.8486, "lines": "DTL"},
    {"name": "Downtown", "lat": 1.2794, "lng": 103.8528, "lines": "DTL"},
    {"name": "Clarke Quay", "lat": 1.2884, "lng": 103.8465, "lines": "NEL"},
    {"name": "Fort Canning", "lat": 1.2925, "lng": 103.8443, "lines": "DTL"},
    {"name": "Little India", "lat": 1.3068, "lng": 103.8492, "lines": "NEL · DTL"},
    {"name": "Rochor", "lat": 1.3038, "lng": 103.8528, "lines": "DTL"},
    {"name": "Jalan Besar", "lat": 1.3052, "lng": 103.8553, "lines": "DTL"},
    {"name": "Farrer Park", "lat": 1.3124, "lng": 103.8542, "lines": "NEL"},
    {"name": "Boon Keng", "lat": 1.3193, "lng": 103.8616, "lines": "NEL"},
    {"name": "Potong Pasir", "lat": 1.3314, "lng": 103.8690, "lines": "NEL"},
    {"name": "Serangoon", "lat": 1.3497, "lng": 103.8736, "lines": "NEL · CCL"},
    {"name": "Kovan", "lat": 1.3602, "lng": 103.8850, "lines": "NEL"},
    {"name": "Hougang", "lat": 1.3713, "lng": 103.8924, "lines": "NEL"},
    {"name": "Buangkok", "lat": 1.3829, "lng": 103.8931, "lines": "NEL"},
    {"name": "Sengkang", "lat": 1.3917, "lng": 103.8955, "lines": "NEL"},
    {"name": "Punggol", "lat": 1.4052, "lng": 103.9024, "lines": "NEL"},
    {"name": "HarbourFront", "lat": 1.2654, "lng": 103.8214, "lines": "NEL · CCL"},
    {"name": "Telok Blangah", "lat": 1.2707, "lng": 103.8098, "lines": "CCL"},
    {"name": "Labrador Park", "lat": 1.2723, "lng": 103.8026, "lines": "CCL"},
    {"name": "Pasir Panjang", "lat": 1.2762, "lng": 103.7914, "lines": "CCL"},
    {"name": "Haw Par Villa", "lat": 1.2825, "lng": 103.7818, "lines": "CCL"},
    {"name": "Kent Ridge", "lat": 1.2935, "lng": 103.7846, "lines": "CCL"},
    {"name": "Holland Village", "lat": 1.3122, "lng": 103.7964, "lines": "CCL"},
    {"name": "Botanic Gardens", "lat": 1.3224, "lng": 103.8150, "lines": "CCL · DTL"},
    {"name": "Caldecott", "lat": 1.3377, "lng": 103.8395, "lines": "CCL · TEL"},
    {"name": "Marymount", "lat": 1.3487, "lng": 103.8394, "lines": "CCL"},
    {"name": "Bishan", "lat": 1.3513, "lng": 103.8492, "lines": "NSL · CCL"},
    {"name": "Lorong Chuan", "lat": 1.3516, "lng": 103.8641, "lines": "CCL"},
    {"name": "Tai Seng", "lat": 1.3358, "lng": 103.8884, "lines": "CCL"},
    {"name": "MacPherson", "lat": 1.3267, "lng": 103.8893, "lines": "CCL · DTL"},
    {"name": "Dakota", "lat": 1.3085, "lng": 103.8883, "lines": "CCL"},
    {"name": "Mountbatten", "lat": 1.3062, "lng": 103.8825, "lines": "CCL"},
    {"name": "Stadium", "lat": 1.3028, "lng": 103.8753, "lines": "CCL"},
    {"name": "Nicoll Highway", "lat": 1.2998, "lng": 103.8636, "lines": "CCL"},
    {"name": "Newton", "lat": 1.3130, "lng": 103.8380, "lines": "NSL · DTL"},
    {"name": "Novena", "lat": 1.3204, "lng": 103.8438, "lines": "NSL"},
    {"name": "Toa Payoh", "lat": 1.3327, "lng": 103.8475, "lines": "NSL"},
    {"name": "Braddell", "lat": 1.3405, "lng": 103.8468, "lines": "NSL"},
    {"name": "Ang Mo Kio", "lat": 1.3700, "lng": 103.8496, "lines": "NSL"},
    {"name": "Yio Chu Kang", "lat": 1.3818, "lng": 103.8449, "lines": "NSL"},
    {"name": "Khatib", "lat": 1.4174, "lng": 103.8330, "lines": "NSL"},
    {"name": "Yishun", "lat": 1.4294, "lng": 103.8350, "lines": "NSL"},
    {"name": "Sembawang", "lat": 1.4491, "lng": 103.8200, "lines": "NSL"},
    {"name": "Admiralty", "lat": 1.4406, "lng": 103.8010, "lines": "NSL"},
    {"name": "Woodlands", "lat": 1.4370, "lng": 103.7865, "lines": "NSL · TEL"},
    {"name": "Marsiling", "lat": 1.4326, "lng": 103.7741, "lines": "NSL"},
    {"name": "Kranji", "lat": 1.4251, "lng": 103.7621, "lines": "NSL"},
    {"name": "Yew Tee", "lat": 1.3975, "lng": 103.7474, "lines": "NSL"},
    {"name": "Choa Chu Kang", "lat": 1.3854, "lng": 103.7443, "lines": "NSL"},
    {"name": "Bukit Gombak", "lat": 1.3586, "lng": 103.7518, "lines": "NSL"},
    {"name": "Bukit Batok", "lat": 1.3490, "lng": 103.7496, "lines": "NSL"},
    {"name": "Beauty World", "lat": 1.3412, "lng": 103.7758, "lines": "DTL"},
    {"name": "King Albert Park", "lat": 1.3357, "lng": 103.7834, "lines": "DTL"},
    {"name": "Sixth Avenue", "lat": 1.3309, "lng": 103.7970, "lines": "DTL"},
    {"name": "Hillview", "lat": 1.3623, "lng": 103.7674, "lines": "DTL"},
    {"name": "Cashew", "lat": 1.3698, "lng": 103.7644, "lines": "DTL"},
    {"name": "Bukit Panjang", "lat": 1.3790, "lng": 103.7615, "lines": "DTL"},
    {"name": "Stevens", "lat": 1.3201, "lng": 103.8260, "lines": "DTL · TEL"},
    {"name": "Gardens by the Bay", "lat": 1.2785, "lng": 103.8675, "lines": "TEL"},
    {"name": "Tanjong Rhu", "lat": 1.2974, "lng": 103.8739, "lines": "TEL"},
    {"name": "Katong Park", "lat": 1.2978, "lng": 103.8861, "lines": "TEL"},
    {"name": "Marine Parade", "lat": 1.3026, "lng": 103.9050, "lines": "TEL"},
    {"name": "Marine Terrace", "lat": 1.3067, "lng": 103.9151, "lines": "TEL"},
    {"name": "Siglap", "lat": 1.3100, "lng": 103.9300, "lines": "TEL"},
    {"name": "Bayshore", "lat": 1.3131, "lng": 103.9423, "lines": "TEL"},
    {"name": "Upper Thomson", "lat": 1.3544, "lng": 103.8329, "lines": "TEL"},
    {"name": "Bright Hill", "lat": 1.3633, "lng": 103.8329, "lines": "TEL"},
    {"name": "Lentor", "lat": 1.3855, "lng": 103.8357, "lines": "TEL"},
    {"name": "Springleaf", "lat": 1.3976, "lng": 103.8179, "lines": "TEL"},
    {"name": "Great World", "lat": 1.2939, "lng": 103.8339, "lines": "TEL"},
    {"name": "Havelock", "lat": 1.2885, "lng": 103.8336, "lines": "TEL"},
    {"name": "Shenton Way", "lat": 1.2777, "lng": 103.8504, "lines": "TEL"},
]

CHAIN_CAFE_BLOCKLIST = [
    "starbucks", "coffee bean", "ya kun", "toast box", "luckin", "mccafe", "mcdonald",
    "dunkin", "tim hortons", "fun toast", "killiney", "old chang kee", "paris baguette",
    "breadtalk", "four leaves", "delifrance", "subway", "kfc", "burger king", "kopitiam",
    "food republic", "koufu", "chagee", "liho", "gong cha", "koi", "boost juice",
    "zus coffee", "flash coffee", "huggs", "cbtl", "mr bean", "jollibean", "polar puffs"
]

def haversine_m(lat1, lng1, lat2, lng2):
    R = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return int(round(2 * R * math.asin(math.sqrt(a))))

def nearest_mrt(lat, lng):
    best, best_d = "Raffles Place", 10**9
    for st in MRT_STATIONS:
        d = haversine_m(lat, lng, st["lat"], st["lng"])
        if d < best_d:
            best_d, best = d, st["name"]
    return best, best_d

def clean_text(s):
    if not s or str(s).strip() in ("None", "null", "NULL"):
        return ""
    s = str(s)
    if "â€" in s or "Ã" in s or "Â" in s:
        try:
            s = s.encode("latin1").decode("utf-8")
        except Exception:
            pass
    s = html.unescape(s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("\u2014", ", ").replace("\u2013", " to ").replace(" -- ", ", ").replace("--", ", ")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+,", ",", s)
    return s

def smart_title(s):
    s = clean_text(s)
    if not s:
        return ""
    if s.isupper() or s.islower():
        words = s.title().split()
        small = {"Of", "And", "The", "At", "In", "On", "To", "By", "For", "De", "Di"}
        acronyms = {"Hdb": "HDB", "Mrt": "MRT", "Nlb": "NLB", "Smu": "SMU", "Nus": "NUS", "Ntu": "NTU", "Chijmes": "CHIJMES", "Wwii": "WWII", "Sgh": "SGH", "Cbd": "CBD", "Pcn": "PCN", "Activesg": "ActiveSG"}
        return " ".join(acronyms.get(w, w.lower() if (i > 0 and w in small) else w) for i, w in enumerate(words))
    return s

def truncate(s, n=185):
    s = clean_text(s)
    if len(s) <= n:
        return s
    return s[:n].rsplit(" ", 1)[0].rstrip(",;:") + "..."

def norm_key(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())

def infer_tour(name, cat, lat, lng):
    nl = name.lower()
    if "buangkok" in nl or "kampong lorong" in nl:
        return "SS-T002"
    if any(k in nl for k in ["hdb", "toa payoh", "tiong bahru", "pinnacle", "duxton", "dawson", "queenstown"]):
        return "SS-T001"
    if cat == "food":
        return "SS-T009"
    if any(k in nl for k in ["chinatown", "little india", "kampong gelam", "kampong glam", "sultan mosque", "tekka", "sri mariamman", "thian hock", "buddha tooth", "arab street", "haji lane"]):
        return "SS-T008"
    if any(k in nl for k in ["gardens by the bay", "supertree", "marina barrage", "lau pa sat", "satay", "helix", "merlion", "marina bay sands", "spectra"]):
        return "SS-T010"
    if haversine_m(lat, lng, 1.2885, 103.8515) < 900:
        return "SS-F001"
    if haversine_m(lat, lng, 1.2835, 103.8440) < 600 or haversine_m(lat, lng, 1.3065, 103.8515) < 600 or haversine_m(lat, lng, 1.3020, 103.8595) < 480:
        return "SS-T008"
    return ""

def load_gov_geojson(ds_id, fname):
    # Check local scratch or repo cache first (if < 7 days old), else download from Data.gov.sg
    scratch_path = os.path.join("/Users/homestudio/.gemini/antigravity/brain/f4bd7311-db3f-442f-93be-1eb1b3b7561b/scratch/sgdata", fname)
    cache_path = os.path.join(CACHE_DIR, fname)
    for p in (cache_path, scratch_path):
        if os.path.exists(p) and (time.time() - os.path.getmtime(p) < 7 * 86400):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    time.sleep(2.5)
    url = f"https://api-open.data.gov.sg/v1/public/api/datasets/{ds_id}/poll-download"
    req = urllib.request.Request(url, headers={"User-Agent": "SingaporeSimplified/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        dl_url = json.loads(r.read().decode()).get("data", {}).get("url")
    req2 = urllib.request.Request(dl_url, headers={"User-Agent": "SingaporeSimplified/1.0"})
    with urllib.request.urlopen(req2, timeout=20) as r2:
        raw = r2.read()
    with open(cache_path, "wb") as f:
        f.write(raw)
    return json.loads(raw.decode("utf-8"))

# 1. Hand-Curated Editorial Picks + Singapore Social Enterprises & Meaningful Spots
CURATED_PLACES = [
    {"id": "ed-maxwell", "name": "Maxwell Food Centre", "cat": "food", "lat": 1.2804, "lng": 103.8447, "mrt": "Maxwell", "mrtExit": "Exit 1 (1 min walk)", "mrtDist": 80, "area": "Chinatown", "free": True, "hiddenGem": False, "rainyDay": True, "editorial": True, "photo": "../images/tour-food.jpg", "bestTime": "11:00 AM before lunch rush, or 5:30 PM", "summary": "Chinatown's flagship open-air hawker hall with over 100 stalls, famous for Tian Tian Hainanese Chicken Rice, Zhen Zhen Porridge, and traditional kopi.", "tip": "Bring small cash notes (S$2 to S$10) and spot an empty table before queuing. Return your tray after eating.", "tour": "SS-T009", "source": "Singapore Simplified Pick"},
    {"id": "ed-chinatown-complex", "name": "Chinatown Complex Food Centre", "cat": "food", "lat": 1.2825, "lng": 103.8431, "mrt": "Chinatown", "mrtExit": "Exit A (3 min walk)", "mrtDist": 220, "area": "Chinatown", "free": True, "hiddenGem": True, "rainyDay": True, "editorial": True, "photo": "../images/tour-food.jpg", "bestTime": "9:30 AM to 1:30 PM", "summary": "Singapore's largest hawker centre with 260 cooked food stalls upstairs and a lively traditional wet market below. Colour-coded zones make navigating easier.", "tip": "Head to Level 2 for claypot rice, old-school char kway teow, and craft beer stalls tucked beside traditional kopi counters.", "tour": "SS-T009", "source": "Singapore Simplified Pick"},
    {"id": "ed-kampong-buangkok", "name": "Kampong Lorong Buangkok", "cat": "heritage", "lat": 1.3832, "lng": 103.8794, "mrt": "Buangkok", "mrtExit": "Exit A + short bus via Gerald Drive", "mrtDist": 1520, "area": "Buangkok", "free": True, "hiddenGem": True, "rainyDay": False, "editorial": True, "photo": "../images/tour-kampong.jpg", "bestTime": "8:30 AM to 10:30 AM", "summary": "Mainland Singapore's last surviving traditional kampong, with zinc-roofed timber houses and fruit trees sitting directly beneath modern HDB high-rises.", "tip": "Real residential village where families still live. Keep voices low, stay on public paths, and never step into yards.", "tour": "SS-T002", "source": "Singapore Simplified Pick"},
    {"id": "ed-boat-quay", "name": "Boat Quay & Singapore River Promenade", "cat": "heritage", "lat": 1.2873, "lng": 103.8498, "mrt": "Raffles Place", "mrtExit": "Exit H (2 min walk)", "mrtDist": 260, "area": "Civic District", "free": True, "hiddenGem": False, "rainyDay": False, "editorial": True, "photo": "../images/hero-singapore.jpg", "bestTime": "8:30 AM for sunlit shophouses, or 6:30 PM at dusk", "summary": "The curved belly of the Singapore River where 19th-century lightermen unloaded spice and rubber into conserved shophouses now framed by the CBD skyline.", "tip": "Cross Cavenagh Bridge to the Asian Civilisations Museum side for the clearest view of Boat Quay.", "tour": "SS-F001", "source": "Singapore Simplified Pick"},
    {"id": "ed-sultan-mosque", "name": "Sultan Mosque & Kampong Gelam", "cat": "heritage", "lat": 1.3023, "lng": 103.8590, "mrt": "Bugis", "mrtExit": "Exit B (6 min walk)", "mrtDist": 390, "area": "Kampong Gelam", "free": True, "hiddenGem": False, "rainyDay": True, "editorial": True, "photo": "../images/tour-101.jpg", "bestTime": "10:00 AM to 12:00 PM", "summary": "Historic seat of Malay royalty in Singapore. Look closely at the base of the golden domes: the black rings are made from glass soy-sauce bottle ends donated by villagers.", "tip": "Walk Bussorah Street, Arab Street textile shops, and Haji Lane murals in one compact 45-minute loop.", "tour": "SS-T008", "source": "Singapore Simplified Pick"},
    {"id": "ed-tekka", "name": "Tekka Centre & Little India Arcade", "cat": "food", "lat": 1.3062, "lng": 103.8507, "mrt": "Little India", "mrtExit": "Exit C (1 min walk)", "mrtDist": 170, "area": "Little India", "free": True, "hiddenGem": False, "rainyDay": True, "editorial": True, "photo": "../images/tour-101.jpg", "bestTime": "9:00 AM to 11:30 AM", "summary": "A bustling triple-decker hub with a legendary Indian, Malay, and Chinese hawker centre, a huge wet market, and traditional South Asian tailoring upstairs.", "tip": "Try dum briyani, thosai, or teh tarik downstairs, then walk 2 minutes to Campbell Lane for flower garlands.", "tour": "SS-T008", "source": "Singapore Simplified Pick"},
    {"id": "ed-pinnacle-duxton", "name": "The Pinnacle@Duxton (50th-Floor Skybridge)", "cat": "attractions", "lat": 1.2770, "lng": 103.8414, "mrt": "Outram Park", "mrtExit": "Exit H (5 min walk)", "mrtDist": 410, "area": "Tanjong Pagar", "free": False, "hiddenGem": True, "rainyDay": False, "editorial": True, "photo": "../images/tour-hdb.jpg", "bestTime": "5:30 PM to 7:00 PM for sunset", "summary": "The world's tallest public housing project, linking seven 50-storey HDB towers with a public skygarden offering 360-degree skyline views for S$6.", "tip": "Tap a contactless card at Block 1G Level 1 (S$6 entry). Daily visitor cap applies.", "tour": "SS-T001", "source": "Singapore Simplified Pick"},
    {"id": "ed-tiong-bahru", "name": "Tiong Bahru Art Deco Estate & Market", "cat": "heritage", "lat": 1.2849, "lng": 103.8323, "mrt": "Tiong Bahru", "mrtExit": "Exit B (7 min walk)", "mrtDist": 430, "area": "Tiong Bahru", "free": True, "hiddenGem": True, "rainyDay": True, "editorial": True, "photo": "../images/tour-hdb.jpg", "bestTime": "8:00 AM to 11:00 AM", "summary": "Singapore's oldest public housing estate from the 1930s, built in streamlined Art Deco curves with a top-tier hawker centre and indie bakeries.", "tip": "Look for the external spiral staircases, round porthole windows, and the pre-war air-raid shelter at Block 78 Guan Chuan Street.", "tour": "SS-T001", "source": "Singapore Simplified Pick"},
    {"id": "ed-toa-payoh-dragon", "name": "Toa Payoh Dragon Playground & HDB Hub", "cat": "heritage", "lat": 1.3316, "lng": 103.8548, "mrt": "Toa Payoh", "mrtExit": "Exit A + 8 min walk to Lorong 6", "mrtDist": 820, "area": "Toa Payoh", "free": True, "hiddenGem": True, "rainyDay": False, "editorial": True, "photo": "../images/tour-hdb.jpg", "bestTime": "9:00 AM or late afternoon", "summary": "One of the last original sand-pit mosaic dragon playgrounds designed by HDB in 1979, right inside Singapore's first self-contained HDB satellite town.", "tip": "Pair it with the free air-conditioned HDB Hub Gallery right above Toa Payoh MRT.", "tour": "SS-T001", "source": "Singapore Simplified Pick"},
    {"id": "ed-marina-barrage", "name": "Marina Barrage Green Roof & Sustainable Gallery", "cat": "parks", "lat": 1.2806, "lng": 103.8711, "mrt": "Gardens by the Bay", "mrtExit": "Exit 1 (6 min walk)", "mrtDist": 460, "area": "Marina Bay", "free": True, "hiddenGem": False, "rainyDay": True, "editorial": True, "photo": "../images/tour-sustainability.jpg", "bestTime": "5:30 PM to 7:30 PM", "summary": "A working freshwater reservoir dam, flood barrier, and wide grassy rooftop park with uninterrupted views of Marina Bay Sands and the Singapore Flyer.", "tip": "Step inside the free Sustainable Singapore Gallery downstairs if it rains.", "tour": "SS-T010", "source": "Singapore Simplified Pick"},
    {"id": "ed-supertrees", "name": "Supertree Grove (Gardens by the Bay)", "cat": "attractions", "lat": 1.2820, "lng": 103.8639, "mrt": "Bayfront", "mrtExit": "Exit B (underground linkway)", "mrtDist": 550, "area": "Marina Bay", "free": True, "hiddenGem": False, "rainyDay": False, "editorial": True, "photo": "../images/tour-sustainability.jpg", "bestTime": "7:45 PM or 8:45 PM for the free light show", "summary": "18 vertical-garden towers up to 50 metres tall that harvest solar power, collect rainwater, and vent warm air from the cooled glass conservatories.", "tip": "Outdoor gardens and the nightly 7:45 PM and 8:45 PM light show are 100% free.", "tour": "SS-T010", "source": "Singapore Simplified Pick"},
    {"id": "ed-lau-pa-sat", "name": "Lau Pa Sat & Boon Tat Satay Street", "cat": "food", "lat": 1.2806, "lng": 103.8504, "mrt": "Telok Ayer", "mrtExit": "Exit A (3 min walk)", "mrtDist": 260, "area": "CBD / Marina Bay", "free": True, "hiddenGem": False, "rainyDay": True, "editorial": True, "photo": "../images/tour-food.jpg", "bestTime": "7:00 PM onwards for outdoor satay grills", "summary": "A Victorian cast-iron octagonal market gazetted as a National Monument, famous for its nightly open-air satay street right beneath downtown skyscrapers.", "tip": "Satay stalls 7 and 8 are the busiest; order a mixed bundle with ketupat rice cakes.", "tour": "SS-T010", "source": "Singapore Simplified Pick"},
    {"id": "ed-thow-kwang", "name": "Thow Kwang Pottery Jungle (Last Dragon Kiln)", "cat": "hobbies", "lat": 1.3458, "lng": 103.6927, "mrt": "Boon Lay", "mrtExit": "Exit E + Bus 172/405 or 8 min Grab", "mrtDist": 1680, "area": "Jurong West", "free": True, "hiddenGem": True, "rainyDay": True, "editorial": True, "photo": "../images/tour-crafts.jpg", "bestTime": "9:30 AM to 4:00 PM", "summary": "Home to one of Singapore's last surviving wood-fired dragon kilns built in 1940, tucked down a leafy lane with handmade Peranakan and ceramic ware.", "tip": "Walk around the brick kiln tunnel freely and check their hands-on pottery workshops.", "tour": "", "source": "Singapore Simplified Pick"},
    {"id": "ed-haw-par-villa", "name": "Haw Par Villa", "cat": "attractions", "lat": 1.2836, "lng": 103.7824, "mrt": "Haw Par Villa", "mrtExit": "Exit A (1 min walk)", "mrtDist": 130, "area": "Pasir Panjang", "free": True, "hiddenGem": True, "rainyDay": False, "editorial": True, "photo": "../images/tour-crafts.jpg", "bestTime": "9:00 AM to 11:00 AM or 4:30 PM onwards", "summary": "A surreal 1937 hillside folklore park built by the Tiger Balm brothers, packed with over 1,000 statues depicting Chinese mythology and moral fables.", "tip": "Outdoor park entry is free; Hell's Museum inside is a separate air-conditioned ticket.", "tour": "", "source": "Singapore Simplified Pick"},
    {"id": "ed-henderson-waves", "name": "Henderson Waves & Southern Ridges", "cat": "parks", "lat": 1.2761, "lng": 103.8153, "mrt": "HarbourFront", "mrtExit": "Exit D + Marang Trail up Mount Faber", "mrtDist": 1370, "area": "Mount Faber", "free": True, "hiddenGem": True, "rainyDay": False, "editorial": True, "photo": "../images/tour-sustainability.jpg", "bestTime": "7:30 AM to 9:30 AM or 6:30 PM", "summary": "Singapore's highest pedestrian bridge (36 metres above Henderson Road), linking Mount Faber to Telok Blangah Hill through a shaded canopy walk.", "tip": "Start from HarbourFront MRT via Marang Trail and finish downhill at HortPark.", "tour": "", "source": "Singapore Simplified Pick"},
    {"id": "ed-nlb-victoria", "name": "National Library Building (Victoria Street)", "cat": "learning", "lat": 1.2974, "lng": 103.8543, "mrt": "Bugis", "mrtExit": "Exit C (4 min walk)", "mrtDist": 380, "area": "Bugis / Bras Basah", "free": True, "hiddenGem": True, "rainyDay": True, "editorial": True, "photo": "../images/hero-singapore.jpg", "bestTime": "10:00 AM to 9:00 PM daily", "summary": "A 16-storey landmark with free Singapore history exhibitions, sky gardens, air-conditioned reading rooms, and rare Southeast Asian archives.", "tip": "Take the lift to Level 11 for the Singapore & Southeast Asia Collection.", "tour": "SS-F001", "source": "Singapore Simplified Pick"},
    {"id": "ed-old-airport-road", "name": "Old Airport Road Food Centre", "cat": "food", "lat": 1.3081, "lng": 103.8858, "mrt": "Dakota", "mrtExit": "Exit A (4 min walk)", "mrtDist": 280, "area": "Kallang / Dakota", "free": True, "hiddenGem": False, "rainyDay": True, "editorial": True, "photo": "../images/tour-food.jpg", "bestTime": "11:00 AM or 6:00 PM", "summary": "Built in 1973 on the site of Singapore's former Kallang Airport, famous for Hokkien mee, lor mee, rojak, and soya beancurd.", "tip": "Go with a group of 2 to 4 so you can split five dishes.", "tour": "SS-T009", "source": "Singapore Simplified Pick"},
    {"id": "ed-national-gallery", "name": "National Gallery Singapore", "cat": "arts", "lat": 1.2902, "lng": 103.8515, "mrt": "City Hall", "mrtExit": "Exit B (4 min walk)", "mrtDist": 340, "area": "Civic District", "free": False, "hiddenGem": False, "rainyDay": True, "editorial": True, "photo": "../images/hero-singapore.jpg", "bestTime": "10:00 AM to 7:00 PM daily", "summary": "The former Supreme Court and City Hall fused into Southeast Asia's largest modern art museum. Free for Singaporeans/PRs; S$20 for foreign visitors.", "tip": "Even without a gallery ticket, explore the grand rotunda, Padang Atrium, and rooftop views.", "tour": "SS-F001", "source": "Singapore Simplified Pick"},
    # Community & Social Enterprises (meaningful SG hangout spots!)
    {"id": "soc-dignity-kitchen", "name": "Dignity Kitchen (Social Enterprise Food Court)", "cat": "community", "lat": 1.3204, "lng": 103.8648, "mrt": "Boon Keng", "mrtExit": "Exit B (5 min walk to Boon Keng Rd)", "mrtDist": 380, "area": "Kallang / Boon Keng", "free": True, "hiddenGem": True, "rainyDay": True, "editorial": True, "photo": "../images/tour-food.jpg", "bestTime": "8:00 AM to 3:00 PM (Mon to Sat)", "summary": "Singapore's first hawker training school and food court run by people with disabilities and disadvantaged backgrounds. Great claypot rice, laksa, and rojak.", "tip": "Try the claypot dishes or pay-it-forward meal vouchers to sponsor a lunch for elderly residents.", "tour": "SS-T009", "source": "Singapore Simplified Pick"},
    {"id": "soc-enabling-village", "name": "Enabling Village", "cat": "community", "lat": 1.2879, "lng": 103.8147, "mrt": "Redhill", "mrtExit": "Exit B (5 min walk)", "mrtDist": 290, "area": "Redhill", "free": True, "hiddenGem": True, "rainyDay": True, "editorial": True, "photo": "../images/tour-crafts.jpg", "bestTime": "9:00 AM to 6:00 PM", "summary": "An inclusive community hub in a repurposed former vocational institute housing The Art Faculty gallery, Foreword Coffee, adaptive sports, and leafy courtyards.", "tip": "Grab a coffee at Foreword Coffee Roasters and browse artworks by neurodivergent Singaporean artists at The Art Faculty.", "tour": "", "source": "Singapore Simplified Pick"},
    {"id": "soc-gui", "name": "Ground-Up Initiative (Kampung Kampus)", "cat": "community", "lat": 1.4165, "lng": 103.8384, "mrt": "Khatib", "mrtExit": "Exit A (10 min walk via Chencharu)", "mrtDist": 610, "area": "Yishun / Khatib", "free": True, "hiddenGem": True, "rainyDay": False, "editorial": True, "photo": "../images/tour-kampong.jpg", "bestTime": "Saturday mornings (Balik Kampung volunteer sessions)", "summary": "A volunteer-built community farm and woodworking campus in northern Singapore promoting low-waste living, urban farming, and gotong royong spirit.", "tip": "Sign up on their site for weekend farming or craft workshops, or drop by on open days.", "tour": "", "source": "Singapore Simplified Pick"},
    {"id": "soc-gillman", "name": "Gillman Barracks Contemporary Art Cluster", "cat": "arts", "lat": 1.2757, "lng": 103.8034, "mrt": "Labrador Park", "mrtExit": "Exit A (7 min walk)", "mrtDist": 430, "area": "Alexandra / Labrador", "free": True, "hiddenGem": True, "rainyDay": True, "editorial": True, "photo": "../images/tour-crafts.jpg", "bestTime": "11:00 AM to 7:00 PM (Tue to Sun; most galleries closed Mon)", "summary": "Former 1936 colonial military barracks set in lush greenery, now housing contemporary Southeast Asian art galleries and relaxed dining spots.", "tip": "Entry to all galleries is free; combine with a walk along nearby Labrador Nature Reserve.", "tour": "", "source": "Singapore Simplified Pick"},
    {"id": "soc-esplanade", "name": "Esplanade (Theatres on the Bay & Free Roof Terrace)", "cat": "arts", "lat": 1.2898, "lng": 103.8558, "mrt": "Esplanade", "mrtExit": "Exit D (sheltered underpass)", "mrtDist": 430, "area": "Marina Bay", "free": True, "hiddenGem": False, "rainyDay": True, "editorial": True, "photo": "../images/hero-singapore.jpg", "bestTime": "6:30 PM to 9:30 PM (free live music at Concourse & Waterfront)", "summary": "Singapore's iconic durian-shaped performing arts centre with hundreds of free live concerts every year, an arts library, and a breezy free rooftop terrace.", "tip": "Head up to the Level 4 Roof Terrace at sunset for unobstructed Marina Bay views without paying observation-deck fees.", "tour": "SS-F001", "source": "Singapore Simplified Pick"},
    {"id": "soc-books-beyond", "name": "Books Beyond Borders (Social Enterprise Bookshop)", "cat": "community", "lat": 1.2782, "lng": 103.8444, "mrt": "Tanjong Pagar", "mrtExit": "Exit A (4 min walk to Erskine Rd)", "mrtDist": 240, "area": "Tanjong Pagar", "free": True, "hiddenGem": True, "rainyDay": True, "editorial": True, "photo": "../images/tour-crafts.jpg", "bestTime": "11:00 AM to 7:00 PM (Tue to Sun)", "summary": "A cosy secondhand bookstore whose proceeds fund girls' education and rural libraries in Nepal. Great curated fiction, history, and Singapore titles.", "tip": "Right across from Maxwell Food Centre, making it an easy air-conditioned stop after lunch.", "tour": "SS-T009", "source": "Singapore Simplified Pick"},
]

# 2. Iconic Recurring Free Singapore Events (always active, computed dynamically for TODAY_STR)
RECURRING_EVENTS = [
    {
        "id": "ev-garden-rhapsody",
        "name": "Garden Rhapsody: Nightly Supertree Light & Sound Show",
        "venue": "Supertree Grove, Gardens by the Bay",
        "lat": 1.2820, "lng": 103.8639,
        "startDate": TODAY_STR, "endDate": (NOW_SGT + datetime.timedelta(days=30)).strftime("%Y-%m-%d"),
        "timeNote": "Nightly · 7:45 PM & 8:45 PM",
        "free": True, "rainyDay": False, "cat": "arts", "recurring": True,
        "summary": "Free 15-minute choreographed light and music show beneath the 50-metre Supertrees. Lie back on the lawn for the best view.",
        "url": "https://www.gardensbythebay.com.sg/en/things-to-do/calendar-of-events/garden-rhapsody.html",
        "source": "Singapore Simplified Events",
        "tour": "SS-T010"
    },
    {
        "id": "ev-spectra",
        "name": "Spectra: Marina Bay Light & Water Show",
        "venue": "Event Plaza, Marina Bay Sands Waterfront",
        "lat": 1.2839, "lng": 103.8586,
        "startDate": TODAY_STR, "endDate": (NOW_SGT + datetime.timedelta(days=30)).strftime("%Y-%m-%d"),
        "timeNote": "Sun to Thu 8:00 & 9:00 PM · Fri & Sat +10:00 PM",
        "free": True, "rainyDay": False, "cat": "arts", "recurring": True,
        "summary": "Free 15-minute outdoor fountain, laser, and orchestral projection show across Marina Bay. Pairs easily with Garden Rhapsody.",
        "url": "https://www.marinabaysands.com/attractions/spectra.html",
        "source": "Singapore Simplified Events",
        "tour": "SS-T010"
    },
    {
        "id": "ev-esplanade-free",
        "name": "Esplanade Free Live Music (Concourse & Outdoor Theatre)",
        "venue": "Esplanade, Theatres on the Bay",
        "lat": 1.2898, "lng": 103.8558,
        "startDate": TODAY_STR, "endDate": (NOW_SGT + datetime.timedelta(days=14)).strftime("%Y-%m-%d"),
        "timeNote": "Daily indoor Concourse · Fri to Sun waterfront sets",
        "free": True, "rainyDay": True, "cat": "arts", "recurring": True,
        "summary": "Free acoustic sets, indie bands, jazz, and traditional music by local and regional musicians right by Marina Bay.",
        "url": "https://www.esplanade.com/whats-on/free-programmes",
        "source": "Singapore Simplified Events",
        "tour": "SS-F001"
    },
    {
        "id": "ev-jewel-light",
        "name": "Jewel Rain Vortex Light & Music Showcase",
        "venue": "Jewel Changi Airport (Forest Valley)",
        "lat": 1.3602, "lng": 103.9898,
        "startDate": TODAY_STR, "endDate": (NOW_SGT + datetime.timedelta(days=30)).strftime("%Y-%m-%d"),
        "timeNote": "Nightly · 8:00 PM & 9:00 PM (Fri to Sun +10:00 PM)",
        "free": True, "rainyDay": True, "cat": "attractions", "recurring": True,
        "summary": "Free indoor projection show on the world's tallest indoor waterfall inside Changi's air-conditioned terraced forest.",
        "url": "https://www.jewelchangiairport.com/",
        "source": "Singapore Simplified Events",
        "tour": ""
    },
]

def fetch_live_events():
    feeds = [
        ("Free", "https://www.eventbrite.sg/d/singapore--singapore/free--events/", True, "community"),
        ("This Weekend", "https://www.eventbrite.sg/d/singapore--singapore/events--this-weekend/", False, "community"),
        ("Today", "https://www.eventbrite.sg/d/singapore--singapore/events--today/", False, "community"),
        ("Arts", "https://www.eventbrite.sg/d/singapore--singapore/arts--events/", False, "arts"),
        ("Music", "https://www.eventbrite.sg/d/singapore--singapore/music--events/", False, "arts"),
        ("Food", "https://www.eventbrite.sg/d/singapore--singapore/food-and-drink--events/", False, "food"),
        ("Sports", "https://www.eventbrite.sg/d/singapore--singapore/sports-and-fitness--events/", False, "sports"),
        ("Hobbies", "https://www.eventbrite.sg/d/singapore--singapore/hobbies--events/", False, "hobbies"),
    ]

    events = list(RECURRING_EVENTS)
    for ev in events:
        mrt, dist = nearest_mrt(ev["lat"], ev["lng"])
        ev["mrt"], ev["mrtDist"] = mrt, dist

    seen = {norm_key(e["name"]) for e in events}
    spam_words = ["crypto", "forex", "trading masterclass", "webinar", "online event", "zoom", "property investment", "real estate seminar", "wealth mastery", "dropshipping", "ai agency"]

    def grab_feed(item):
        label, url, is_free_feed, default_cat = item
        out = []
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"})
            with urllib.request.urlopen(req, timeout=12) as r:
                body = r.read().decode("utf-8", errors="ignore")
            blocks = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', body, re.S)
            for b in blocks:
                try:
                    obj = json.loads(b.strip())
                except Exception:
                    continue
                candidates = []
                if isinstance(obj, dict) and obj.get("@type") == "ItemList":
                    candidates = [it.get("item", {}) for it in obj.get("itemListElement", [])]
                elif isinstance(obj, list):
                    candidates = obj
                elif isinstance(obj, dict):
                    candidates = [obj]
                for ev in candidates:
                    if not isinstance(ev, dict) or not ev.get("name"):
                        continue
                    loc = ev.get("location") or {}
                    geo = loc.get("geo") or {}
                    try:
                        lat = float(geo.get("latitude", 0))
                        lng = float(geo.get("longitude", 0))
                    except Exception:
                        continue
                    if not (1.15 < lat < 1.50 and 103.55 < lng < 104.10):
                        continue
                    out.append((ev, is_free_feed, default_cat, label))
        except Exception as e:
            print(f"Event feed {label} skipped: {e}")
        return out

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for batch in ex.map(grab_feed, feeds):
            for ev, is_free_feed, default_cat, label in batch:
                name = clean_text(ev.get("name"))
                if not name or norm_key(name) in seen:
                    continue
                desc = clean_text(ev.get("description") or "")
                low = (name + " " + desc).lower()
                if any(w in low for w in spam_words):
                    continue
                start = clean_text(ev.get("startDate"))[:10]
                end = clean_text(ev.get("endDate"))[:10] or start
                if not re.match(r"^\d{4}-\d{2}-\d{2}$", start):
                    continue
                if end < TODAY_STR:
                    continue
                seen.add(norm_key(name))
                loc = ev.get("location") or {}
                venue = clean_text(loc.get("name") or "")
                geo = loc.get("geo") or {}
                lat, lng = round(float(geo["latitude"]), 5), round(float(geo["longitude"]), 5)
                mrt, dist = nearest_mrt(lat, lng)
                offers = ev.get("offers") or {}
                if isinstance(offers, list) and offers:
                    offers = offers[0]
                price_val = str(offers.get("lowPrice", offers.get("price", ""))).strip() if isinstance(offers, dict) else ""
                is_free = is_free_feed or price_val in ("0", "0.00", "Free") or "free" in low[:80]
                cat = default_cat
                if any(k in low for k in ["concert", "jazz", "music", "comedy", "theatre", "art", "exhibition", "gallery", "film"]):
                    cat = "arts"
                elif any(k in low for k in ["food", "tasting", "coffee", "tea", "wine", "hawker", "bake", "dinner"]):
                    cat = "food"
                elif any(k in low for k in ["run", "yoga", "hike", "climb", "pilates", "fitness", "cycling", "kayak", "badminton"]):
                    cat = "sports"
                elif any(k in low for k in ["pottery", "craft", "workshop", "board game", "book", "paint", "knit", "ceramic"]):
                    cat = "hobbies"
                events.append({
                    "id": f"ev-{abs(hash(name + start)) % 10000000}",
                    "name": name,
                    "venue": venue or f"Near {mrt} MRT",
                    "lat": lat, "lng": lng,
                    "mrt": mrt, "mrtDist": dist,
                    "startDate": start, "endDate": end,
                    "free": is_free,
                    "rainyDay": any(k in low for k in ["indoor", "museum", "gallery", "studio", "theatre", "hotel", "centre", "center", "library"]),
                    "cat": cat,
                    "summary": truncate(desc or f"Live event in Singapore at {venue or mrt}.", 180),
                    "url": clean_text(ev.get("url")),
                    "source": "Live SG Events",
                    "tour": infer_tour(name + " " + venue, cat, lat, lng)
                })

    # Optional STB Tourism Information & Services Hub (TIH) API hook (auto-activates when secret is set)
    tih_key = os.environ.get("STB_TIH_API_KEY", "").strip()
    if tih_key:
        try:
            tih_url = "https://api.stb.gov.sg/content/events/v2/search?limit=40"
            req = urllib.request.Request(tih_url, headers={"X-API-Key": tih_key, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                tih_data = json.loads(r.read().decode()).get("data", [])
            for item in tih_data:
                name = clean_text(item.get("name"))
                if not name or norm_key(name) in seen:
                    continue
                loc = item.get("location") or {}
                lat, lng = float(loc.get("latitude", 0)), float(loc.get("longitude", 0))
                if not (1.15 < lat < 1.50 and 103.55 < lng < 104.10):
                    continue
                start = clean_text(item.get("startDate"))[:10] or TODAY_STR
                end = clean_text(item.get("endDate"))[:10] or start
                if end < TODAY_STR:
                    continue
                seen.add(norm_key(name))
                mrt, dist = nearest_mrt(lat, lng)
                events.append({
                    "id": f"tih-{item.get('uuid', len(events))[:12]}",
                    "name": name,
                    "venue": clean_text((item.get("address") or {}).get("buildingName") or mrt),
                    "lat": round(lat, 5), "lng": round(lng, 5),
                    "mrt": mrt, "mrtDist": dist,
                    "startDate": start, "endDate": end,
                    "free": "free" in clean_text(item.get("pricing", "")).lower(),
                    "rainyDay": True,
                    "cat": "arts",
                    "summary": truncate(item.get("description") or item.get("body") or "", 185),
                    "url": clean_text(item.get("officialWebsite")),
                    "source": "STB TIH Official",
                    "tour": infer_tour(name, "arts", lat, lng)
                })
        except Exception as e:
            print("STB TIH fetch warning:", e)

    # Sort: recurring/on-today first, then soonest startDate
    events.sort(key=lambda e: (0 if e.get("recurring") else 1, e.get("startDate", "9999")))
    return events

def fetch_osm_lifestyle(seen_names):
    """Fetch curated non-chain Singapore lifestyle spots from OpenStreetMap Overpass API."""
    query = """
    [out:json][timeout:25];
    (
      node["tourism"="gallery"]["name"](1.21,103.62,1.47,104.04);
      way["tourism"="gallery"]["name"](1.21,103.62,1.47,104.04);
      node["amenity"="arts_centre"]["name"](1.21,103.62,1.47,104.04);
      way["amenity"="arts_centre"]["name"](1.21,103.62,1.47,104.04);
      node["amenity"="theatre"]["name"](1.21,103.62,1.47,104.04);
      node["sport"="climbing"]["name"](1.21,103.62,1.47,104.04);
      way["sport"="climbing"]["name"](1.21,103.62,1.47,104.04);
      node["leisure"="bowling_alley"]["name"](1.21,103.62,1.47,104.04);
      node["leisure"="sports_centre"]["name"](1.21,103.62,1.47,104.04);
      node["leisure"="escape_game"]["name"](1.21,103.62,1.47,104.04);
      node["shop"="books"]["name"](1.21,103.62,1.47,104.04);
      node["shop"="craft"]["name"](1.21,103.62,1.47,104.04);
      node["shop"="music"]["name"](1.21,103.62,1.47,104.04);
      node["shop"="games"]["name"](1.21,103.62,1.47,104.04);
      node["amenity"="cafe"]["name"]["website"](1.21,103.62,1.47,104.04);
      node["amenity"="cafe"]["name"]["cuisine"="coffee_shop"](1.21,103.62,1.47,104.04);
    );
    out center;
    """
    added = []
    try:
        req = urllib.request.Request(
            "https://overpass-api.de/api/interpreter",
            data=("data=" + urllib.parse.quote(query)).encode("utf-8"),
            headers={"User-Agent": "SingaporeSimplified/1.0"}
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            els = json.loads(r.read().decode("utf-8")).get("elements", [])
    except Exception as e:
        print("Overpass lifestyle skipped:", e)
        return added

    counts = {"arts": 0, "sports": 0, "cafes": 0, "hobbies": 0}
    caps = {"arts": 140, "sports": 120, "cafes": 160, "hobbies": 120}

    for el in els:
        tags = el.get("tags") or {}
        name = clean_text(tags.get("name"))
        if not name or len(name) < 3 or norm_key(name) in seen_names:
            continue
        nl = name.lower()
        lat = el.get("lat") or (el.get("center") or {}).get("lat")
        lng = el.get("lon") or (el.get("center") or {}).get("lon")
        if not lat or not lng or not (1.18 < float(lat) < 1.48 and 103.60 < float(lng) < 104.05):
            continue
        lat, lng = round(float(lat), 5), round(float(lng), 5)

        cat = None
        summary = ""
        is_free = False
        rainy = True

        if tags.get("tourism") == "gallery" or tags.get("amenity") in ("arts_centre", "theatre"):
            cat = "arts"
            kind = "art gallery" if tags.get("tourism") == "gallery" else ("performing arts venue" if tags.get("amenity") == "theatre" else "arts centre")
            is_free = tags.get("tourism") == "gallery"
            summary = f"Singapore {kind}"
        elif tags.get("sport") == "climbing" or tags.get("leisure") in ("bowling_alley", "sports_centre"):
            cat = "sports"
            kind = "climbing and bouldering gym" if tags.get("sport") == "climbing" else ("bowling alley" if tags.get("leisure") == "bowling_alley" else "sports centre")
            summary = f"Active hangout: {kind}"
        elif tags.get("shop") in ("books", "craft", "music", "games") or tags.get("leisure") == "escape_game":
            if any(b in nl for b in ["popular bookstore", "popular ", "mph", "times bookstore"]):
                continue
            cat = "hobbies"
            kind_map = {"books": "bookshop", "craft": "craft and maker supply shop", "music": "music and vinyl shop", "games": "board game and hobby shop"}
            kind = "escape room experience" if tags.get("leisure") == "escape_game" else kind_map.get(tags.get("shop"), "hobby spot")
            is_free = tags.get("shop") in ("books", "craft", "music", "games")
            summary = f"Local {kind}"
        elif tags.get("amenity") == "cafe":
            if any(ch in nl for ch in CHAIN_CAFE_BLOCKLIST):
                continue
            cat = "cafes"
            summary = "Independent Singapore cafe and coffee spot"

        if not cat or counts[cat] >= caps[cat]:
            continue

        seen_names.add(norm_key(name))
        counts[cat] += 1
        mrt, dist = nearest_mrt(lat, lng)
        street = clean_text(tags.get("addr:street"))
        url = clean_text(tags.get("website") or tags.get("contact:website"))
        if url and not url.startswith("http"):
            url = "https://" + url
        desc = clean_text(tags.get("description"))
        full_summary = desc if desc else f"{summary} near {mrt} MRT" + (f" along {street}." if street else ".")

        added.append({
            "id": f"osm-{el.get('id', len(added))}",
            "name": name,
            "cat": cat,
            "lat": lat, "lng": lng,
            "mrt": mrt, "mrtDist": dist,
            "area": street or mrt,
            "free": is_free,
            "hiddenGem": cat in ("arts", "hobbies", "cafes") and dist > 250,
            "rainyDay": rainy,
            "editorial": False,
            "summary": truncate(full_summary, 180),
            "address": street,
            "url": url,
            "tour": infer_tour(name, cat, lat, lng),
            "source": "OpenStreetMap SG"
        })

    print("OSM lifestyle added:", counts)
    return added

def load_lta_bus_stops(api_key):
    cache_path = os.path.join(CACHE_DIR, "lta_bus_stops.json")
    if os.path.exists(cache_path) and (time.time() - os.path.getmtime(cache_path) < 7 * 86400):
        with open(cache_path, encoding="utf-8") as f:
            return json.load(f)
    stops = []
    skip = 0
    try:
        while True:
            url = f"https://datamall2.mytransport.sg/ltaodataservice/BusStops?$skip={skip}" if skip else "https://datamall2.mytransport.sg/ltaodataservice/BusStops"
            req = urllib.request.Request(url, headers={"AccountKey": api_key, "Accept": "application/json", "User-Agent": "SingaporeSimplified/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                batch = json.loads(r.read().decode("utf-8")).get("value", [])
            if not batch:
                break
            for s in batch:
                lat, lng = float(s.get("Latitude", 0)), float(s.get("Longitude", 0))
                if 1.15 < lat < 1.50 and 103.55 < lng < 104.10:
                    stops.append({
                        "code": str(s.get("BusStopCode", "")),
                        "name": clean_text(s.get("Description", "")),
                        "road": clean_text(s.get("RoadName", "")),
                        "lat": lat,
                        "lng": lng,
                    })
            if len(batch) < 500:
                break
            skip += 500
        if stops:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(stops, f, ensure_ascii=False)
            print(f"LTA DataMall BusStops loaded: {len(stops)} stops")
    except Exception as e:
        print(f"LTA DataMall BusStops skipped: {e}")
        return []
    return stops

def enrich_nearest_bus_stops(items, bus_stops):
    for item in items:
        lat, lng = item["lat"], item["lng"]
        best = None
        best_d = 10**9
        for bs in bus_stops:
            if abs(bs["lat"] - lat) > 0.015 or abs(bs["lng"] - lng) > 0.015:
                continue
            d = haversine_m(lat, lng, bs["lat"], bs["lng"])
            if d < best_d:
                best_d = d
                best = bs
        if best:
            item["busCode"] = best["code"]
            item["busName"] = best["name"]
            item["busDist"] = best_d

def build_all():
    places = []
    seen = set()

    for c in CURATED_PLACES:
        places.append(c)
        seen.add(norm_key(c["name"]))

    # Official Gov Open Data layers
    gov_specs = [
        ("d_4a086da0a5553be1d89383cd90d07ecd", "hawker_centres.geojson", "nea"),
        ("d_0f2f47515425404e6c9d2a040dd87354", "tourist_attractions.geojson", "stb"),
        ("d_b29c230ec6b609e29ed42f71ca9a8767", "monuments.geojson", "mon"),
        ("d_31e16b12809e66673e90d8b04fdee1b2", "historic_sites.geojson", "his"),
        ("d_0542d48f0991541706b58059381a6eca", "parks.geojson", "npk"),
        ("d_27b8dae65d9ca1539e14d09578b17cbf", "libraries.geojson", "nlb"),
    ]

    for ds_id, fname, kind in gov_specs:
        try:
            gj = load_gov_geojson(ds_id, fname)
        except Exception as e:
            print(f"Gov layer {fname} warning: {e}")
            continue
        for idx, feat in enumerate(gj.get("features", [])):
            p = feat.get("properties", {})
            coords = (feat.get("geometry") or {}).get("coordinates") or []
            if len(coords) < 2:
                continue
            lng, lat = float(coords[0]), float(coords[1])
            if not (1.15 < lat < 1.50 and 103.55 < lng < 104.10):
                continue

            if kind == "nea":
                name = smart_title(p.get("NAME") or p.get("ADDRESSBUILDINGNAME") or "")
                if not name or norm_key(name) in seen:
                    continue
                if str(p.get("STATUS", "")).lower() not in ("existing", "existing (new)", "existing (replacement)", ""):
                    continue
                seen.add(norm_key(name))
                stalls = clean_text(p.get("NUMBER_OF_COOKED_FOOD_STALLS"))
                yr = clean_text(p.get("EST_ORIGINAL_COMPLETION_DATE"))
                addr = clean_text(p.get("ADDRESS_MYENV") or p.get("ADDRESSSTREETNAME"))
                mrt, dist = nearest_mrt(lat, lng)
                parts = ["Government-managed Singapore hawker centre"]
                if stalls.isdigit() and int(stalls) > 0:
                    parts.append(f"with {stalls} cooked food stalls")
                if yr.isdigit():
                    parts.append(f"(opened {yr})")
                places.append({"id": f"nea-{p.get('OBJECTID', idx)}", "name": name, "cat": "food", "lat": round(lat, 5), "lng": round(lng, 5), "mrt": mrt, "mrtDist": dist, "area": clean_text(p.get("ADDRESSSTREETNAME")) or mrt, "free": True, "hiddenGem": dist > 450, "rainyDay": True, "editorial": False, "summary": truncate(" ".join(parts) + (f". Located at {addr}." if addr else "."), 185), "address": addr, "tour": infer_tour(name, "food", lat, lng), "source": "NEA Open Data"})

            elif kind == "stb":
                name = clean_text(p.get("PAGETITLE") or "")
                if not name or norm_key(name) in seen:
                    continue
                seen.add(norm_key(name))
                overview = truncate(p.get("OVERVIEW") or p.get("META_DESCRIPTION") or "", 190)
                addr = clean_text(p.get("ADDRESS"))
                link = clean_text(p.get("EXTERNAL_LINK"))
                if link and not link.startswith("http"):
                    link = "https://" + link
                nl = (name + " " + overview).lower()
                cat = "attractions"
                if any(k in nl for k in ["museum", "gallery", "art", "theatre"]):
                    cat = "arts" if "art" in nl or "gallery" in nl or "theatre" in nl else "learning"
                elif any(k in nl for k in ["temple", "mosque", "church", "heritage", "clan", "monument", "chinatown", "little india", "kampong"]):
                    cat = "heritage"
                elif any(k in nl for k in ["park", "garden", "reservoir", "beach", "trail", "wetland", "island", "ubin", "botanic"]):
                    cat = "parks"
                elif any(k in nl for k in ["hawker", "food centre", "market", "satay"]):
                    cat = "food"
                mrt, dist = nearest_mrt(lat, lng)
                places.append({"id": f"stb-{p.get('OBJECTID_1', idx)}", "name": name, "cat": cat, "lat": round(lat, 5), "lng": round(lng, 5), "mrt": mrt, "mrtDist": dist, "area": addr.split(",")[0][:32] if addr else mrt, "free": any(k in nl for k in ["free", "park", "temple", "mosque", "church", "beach", "trail", "street", "walk"]), "hiddenGem": False, "rainyDay": any(k in nl for k in ["museum", "gallery", "mall", "indoor", "centre", "center", "temple", "mosque", "church"]), "editorial": False, "summary": overview or f"Singapore landmark near {mrt} MRT.", "address": addr, "url": link, "tour": infer_tour(name, cat, lat, lng), "source": "STB Open Data"})

            elif kind in ("mon", "his"):
                name = clean_text(p.get("NAME") or "")
                if not name or norm_key(name) in seen:
                    continue
                seen.add(norm_key(name))
                desc = truncate(p.get("DESCRIPTION") or "", 190)
                street = clean_text(p.get("ADDRESSSTREETNAME"))
                mrt, dist = nearest_mrt(lat, lng)
                label = "NHB National Monuments" if kind == "mon" else "NHB Historic Sites"
                places.append({"id": f"{kind}-{p.get('OBJECTID', p.get('OBJECTID_1', idx))}", "name": name, "cat": "heritage", "lat": round(lat, 5), "lng": round(lng, 5), "mrt": mrt, "mrtDist": dist, "area": street or mrt, "free": True, "hiddenGem": True, "rainyDay": kind == "mon", "editorial": False, "summary": desc or f"{label} landmark near {mrt} MRT.", "address": street, "url": clean_text(p.get("HYPERLINK")), "tour": infer_tour(name, "heritage", lat, lng), "source": label})

            elif kind == "npk":
                name = smart_title(p.get("NAME") or "")
                if not name or norm_key(name) in seen:
                    continue
                seen.add(norm_key(name))
                mrt, dist = nearest_mrt(lat, lng)
                nl = name.lower()
                pk_type = "nature reserve and trails" if "reserve" in nl else ("coastal park and sea breeze paths" if any(k in nl for k in ["coast", "beach", "changi", "pasir ris", "labrador", "sembawang"]) else "public green space by NParks")
                places.append({"id": f"npk-{p.get('OBJECTID', idx)}", "name": name, "cat": "parks", "lat": round(lat, 5), "lng": round(lng, 5), "mrt": mrt, "mrtDist": dist, "area": mrt, "free": True, "hiddenGem": dist > 700, "rainyDay": False, "editorial": False, "summary": f"Free {pk_type}, about {dist}m from {mrt} MRT.", "tour": infer_tour(name, "parks", lat, lng), "source": "NParks Open Data"})

            elif kind == "nlb":
                kv = dict(re.findall(r"<th>([^<]+)</th>\s*<td>([^<]*)</td>", p.get("Description", "")))
                name = clean_text(kv.get("NAME") or "")
                if not name or norm_key(name) in seen:
                    continue
                seen.add(norm_key(name))
                bldg = clean_text(kv.get("ADDRESSBUILDINGNAME"))
                street = clean_text(kv.get("ADDRESSSTREETNAME"))
                addr = ", ".join(x for x in (bldg, street) if x)
                mrt, dist = nearest_mrt(lat, lng)
                places.append({"id": f"nlb-{idx+1}", "name": name, "cat": "learning", "lat": round(lat, 5), "lng": round(lng, 5), "mrt": mrt, "mrtDist": dist, "area": bldg or mrt, "free": True, "hiddenGem": False, "rainyDay": True, "editorial": False, "summary": f"Free air-conditioned NLB public library with quiet reading zones and Wi-Fi" + (f" at {addr}." if addr else "."), "address": addr, "url": clean_text(kv.get("HYPERLINK")), "tour": infer_tour(name, "learning", lat, lng), "source": "NLB Open Data"})

    # Add OpenStreetMap Singapore lifestyle layers (Arts, Sports, Independent Cafes, Hobbies)
    places.extend(fetch_osm_lifestyle(seen))

    # Fetch live Singapore time-bound events
    events = fetch_live_events()

    # Optional LTA DataMall BusStops enrichment (auto-activates when LTA_DATAMALL_API_KEY is active)
    lta_key = os.environ.get("LTA_DATAMALL_API_KEY", "").strip()
    if lta_key:
        bus_stops = load_lta_bus_stops(lta_key)
        if bus_stops:
            enrich_nearest_bus_stops(places + events, bus_stops)

    payload = {
        "updatedAt": NOW_SGT.strftime("%Y-%m-%d %H:%M SGT"),
        "today": TODAY_STR,
        "mrt": MRT_STATIONS,
        "events": events,
        "places": places
    }
    out_js = "window.EXPLORE_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    assert "\u2014" not in out_js, "Em-dash detected in output!"

    out_path = os.path.join(EXPLORE_DIR, "data.js")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out_js)

    from collections import Counter
    print(f"SUCCESS: {len(places)} places + {len(events)} live events -> {out_path} ({len(out_js)/1024:.1f} KB)")
    print("Places by cat:", dict(Counter(x["cat"] for x in places)))
    print("Events by cat:", dict(Counter(x["cat"] for x in events)))

if __name__ == "__main__":
    build_all()
