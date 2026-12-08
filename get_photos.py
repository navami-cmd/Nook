"""
Downloads real room photos from Unsplash into the images/ folder for the Nook site.

1. Paste your Unsplash Access Key below.
2. In PowerShell, go into the nook folder (the one with index.html) and run:
       python get_photos.py
The free key allows about 25 photos per hour. Run it again later to continue.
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
    req = urllib.request.Request(url, headers={"Authorization": "Client-ID " + KEY.strip(),
                                               "Accept-Version": "v1", "User-Agent": "nook-site"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def grab(query, path):
    if os.path.exists(path):
        print("have ", path); return
    q = urllib.parse.urlencode({"query": query, "per_page": 1, "orientation": "landscape"})
    data = call("https://api.unsplash.com/search/photos?" + q)
    if not data.get("results"):
        print("no result for:", query); return
    p = data["results"][0]
    try:
        call(p["links"]["download_location"])
    except Exception:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(p["urls"]["regular"], headers={"User-Agent": "nook-site"})
    with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
        f.write(r.read())
    with open(os.path.join("images", "CREDITS.txt"), "a", encoding="utf-8") as f:
        f.write("%s - %s (%s) via Unsplash\n" % (path, p["user"]["name"], p["links"]["html"]))
    print("saved", path)
    time.sleep(1)

if KEY.startswith("PASTE"):
    sys.exit("Open get_photos.py and paste your Unsplash Access Key between the quotes first.")

print("Working in:", os.getcwd())
if not os.path.exists("index.html"):
    sys.exit("index.html is not in this folder. Open PowerShell inside your nook folder and run again.")
os.makedirs("images", exist_ok=True)

try:
    call("https://api.unsplash.com/photos/random")
    print("Key works.")
except urllib.error.HTTPError as e:
    if e.code == 401:
        sys.exit("Unsplash says the key is invalid (401). Copy the ACCESS key, not the secret key.")
    if e.code in (403, 429):
        sys.exit("Rate limit reached (403/429). Wait an hour and run again.")
    sys.exit("Unsplash error %s. Check the key." % e.code)
except Exception as e:
    sys.exit("Could not reach Unsplash: %s" % e)

jobs = [("modern %s interior" % q, os.path.join("images", "%s.jpg" % r)) for r, q in ROOMS.items()]
jobs += [("%s %s interior" % (tq, q), os.path.join("images", t, "%s.jpg" % r))
         for t, tq in THEMES.items() for r, q in ROOMS.items()]
try:
    for query, path in jobs:
        grab(query, path)
except urllib.error.HTTPError as e:
    if e.code in (403, 429):
        print("\nHourly limit reached. Run the script again in an hour; it will continue.")
    else:
        print("\nUnsplash error:", e.code)
except Exception as e:
    print("\nStopped:", e)
n = sum(len(fs) for _, _, fs in os.walk("images") if True)
print("Photos folder:", os.path.abspath("images"), "| files:", n)
print("Now refresh the page with Ctrl+F5.")
