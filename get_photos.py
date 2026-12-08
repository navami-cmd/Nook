"""
Downloads real room photos from Unsplash into the images/ folder for the Nook site.

1. Make a free Unsplash developer account: https://unsplash.com/developers
2. Create an app and copy its "Access Key".
3. Paste it below, then run in the nook folder:   python get_photos.py

The free demo key allows 50 requests per hour (each photo uses 2), so about 25 photos
per hour. If the limit is hit, the script stops. Run it again later: it skips photos
it already has. It downloads the six generic room photos first, then one per theme.
Photo credits are saved in images/CREDITS.txt (please keep them).
"""
import os, sys, json, time, urllib.request, urllib.parse, urllib.error

KEY = "VH32XdF84XGAN6nzQ5fEVycXAbYVQCIjD36yYWNZ6LE"

ROOMS = {"living-room": "living room", "dining": "dining room", "kitchen": "kitchen",
         "bedroom": "bedroom", "hall": "entryway hallway", "balcony": "apartment balcony"}
THEMES = {"japandi": "japandi", "quiet-luxury": "quiet luxury", "parisian": "parisian apartment",
          "royal-classic": "classic luxury", "art-deco": "art deco", "coastal": "coastal",
          "scandinavian": "scandinavian", "boho": "boho", "modern-minimal": "minimalist modern",
          "mid-century": "mid century modern", "industrial": "industrial", "farmhouse": "farmhouse",
          "mediterranean": "mediterranean", "maximalist": "maximalist"}

def call(url):
    req = urllib.request.Request(url, headers={"Authorization": "Client-ID " + KEY, "Accept-Version": "v1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def grab(query, path):
    if os.path.exists(path):
        return
    q = urllib.parse.urlencode({"query": query, "per_page": 1, "orientation": "landscape"})
    data = call("https://api.unsplash.com/search/photos?" + q)
    if not data.get("results"):
        print("  no result for:", query); return
    p = data["results"][0]
    try:
        call(p["links"]["download_location"])  # required by Unsplash guidelines
    except Exception:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    urllib.request.urlretrieve(p["urls"]["regular"], path)
    with open("images/CREDITS.txt", "a", encoding="utf-8") as f:
        f.write("%s - %s (%s) via Unsplash\n" % (path, p["user"]["name"], p["links"]["html"]))
    print("saved", path)
    time.sleep(1)

if KEY.startswith("PASTE"):
    sys.exit("Open get_photos.py and paste your Unsplash Access Key first.")
os.makedirs("images", exist_ok=True)
jobs = [("modern %s interior" % q, "images/%s.jpg" % r) for r, q in ROOMS.items()]
jobs += [("%s %s interior" % (tq, q), "images/%s/%s.jpg" % (t, r))
         for t, tq in THEMES.items() for r, q in ROOMS.items()]
try:
    for query, path in jobs:
        grab(query, path)
except urllib.error.HTTPError as e:
    if e.code in (403, 429):
        print("\nHourly limit reached. Run the script again in an hour; it will carry on.")
    else:
        raise
print("Done for now.")
