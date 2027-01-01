"""Update data/videos.json from YouTube. Read only on YouTube's side.

Needs one of these in the environment: YOUTUBE_API_KEY, or YOUTUBE_ACCESS_TOKEN.
Shorts are told apart by YouTube's own "UUSH" list for the channel.
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "videos.json"
CHANNEL = "FOepk6eib88zfjkOc0NKVg"  # the channel id without its leading UC
API = "https://www.googleapis.com/youtube/v3/"


def get(path, **params):
    headers = {}
    if os.environ.get("YOUTUBE_ACCESS_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["YOUTUBE_ACCESS_TOKEN"]
    else:
        params["key"] = os.environ["YOUTUBE_API_KEY"]
    req = urllib.request.Request(API + path + "?" + urllib.parse.urlencode(params), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:  # never print the address: it can hold the key
        sys.exit(f"YouTube answered {e.code} for {path}")


def playlist(prefix):
    ids, page = [], ""
    while True:
        r = get("playlistItems", part="contentDetails", playlistId=prefix + CHANNEL, maxResults=50, pageToken=page)
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        page = r.get("nextPageToken")
        if not page:
            return ids


def seconds(text):
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", text or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def fetch(known):
    """YouTube's paged lists repeat some videos and skip others, so several are joined with the ids
    already saved. A saved video goes only when YouTube itself no longer shows it as public."""
    with ThreadPoolExecutor(4) as pool:
        found, short, long_, live = pool.map(playlist, ("UU", "UUSH", "UULF", "UULV"))
    shorts = set(short) | {v["id"] for v in known if v.get("short")}
    ids, out = sorted(set(found + long_ + live) | shorts | {v["id"] for v in known}), []
    for i in range(0, len(ids), 50):
        r = get("videos", part="snippet,contentDetails,status", id=",".join(ids[i:i + 50]))
        for v in r["items"]:
            s = v["snippet"]
            if v["status"]["privacyStatus"] != "public" or s.get("liveBroadcastContent") != "none":
                continue
            out.append({"id": v["id"], "title": " ".join(s["title"].split()), "date": s["publishedAt"][:10],
                        "seconds": seconds(v["contentDetails"].get("duration")), "short": v["id"] in shorts})
    return sorted(out, key=lambda v: (v["date"], v["id"]), reverse=True)


def main():
    if not (os.environ.get("YOUTUBE_API_KEY") or os.environ.get("YOUTUBE_ACCESS_TOKEN")):
        sys.exit("No YOUTUBE_API_KEY or YOUTUBE_ACCESS_TOKEN set. Nothing changed.")
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
    new = fetch(old)
    if len(new) < 0.9 * len(old) and "--allow-drop" not in sys.argv:
        sys.exit(f"Only {len(new)} videos came back, {len(old)} are saved. Nothing changed; check, then use --allow-drop.")
    a, b = {v["id"] for v in old}, {v["id"] for v in new}
    OUT.write_text("[\n" + ",\n".join(json.dumps(v, ensure_ascii=False) for v in new) + "\n]\n", encoding="utf-8", newline="\n")
    print(f"{len(new)} videos. New: {sorted(b - a) if old else 'all'}. Gone: {sorted(a - b)}")


if __name__ == "__main__":
    main()
