import json
import re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, urlencode, urlsplit
from urllib.request import urlopen

PUBLIC = Path(__file__).resolve().parent / "public"
SEARCH_URL = "https://api.bsky.app/xrpc/app.bsky.feed.searchPosts"

RESPONSES = (
    (r"\b(grief|passed away|lost my (?:mom|dad|mother|father|parent)|bereave\w*)\b",
     "Sensitive context", "I'm sorry for your loss. Thank you for sharing this. Wishing you and your family support in the days ahead."),
    (r"\b(newborn|new baby|welcomed (?:our|a) baby|became a (?:mom|dad|parent))\b",
     "New baby", "Congratulations on welcoming your baby! I hope everyone is getting a little time to rest and settle in."),
    (r"\b(saving for|save for|hoping to buy|looking to buy)\b.{0,45}\b(first home|house)\b",
     "Home planning", "Saving for a place can be a long process. What's helped you figure out what to prioritize so far?"),
    (r"\b(bought (?:a|our|my|the) (?:first )?(?:house|home)|closed on (?:my|our|a|the) (?:first )?(?:house|home)|got the keys)\b",
     "Home purchase", "Congratulations on the purchase! What are you most looking forward to about the new place?"),
    (r"\b(first home|new home|firsthome)\b",
     "Home ownership", "Thanks for sharing this. What do you wish more people knew about this part of the home-buying process?"),
    (r"\b(starting a business|started (?:a|my|our) business|launched (?:my|our) business|small business)\b",
     "Business", "Thanks for sharing your experience with building a business. What's been the most rewarding part so far?"),
)


def suggest(text, match):
    for pattern, topic, draft in RESPONSES:
        if re.search(pattern, text, re.IGNORECASE):
            return {"topic": topic, "draft": draft}
    return {
        "topic": "General",
        "draft": f"Thanks for sharing this. You mentioned “{match}” — what prompted you to bring it up?",
    }


def search(terms):
    results = {}
    for term in terms:
        phrase = " ".join(term.split()).strip('"')
        upstream_query = f'"{phrase}"' if " " in phrase else phrase
        pattern = r"(?<!\w)" + r"\s+".join(map(re.escape, phrase.split())) + r"(?!\w)"
        params = urlencode({"q": upstream_query, "limit": 25, "sort": "latest", "lang": "en"})
        with urlopen(f"{SEARCH_URL}?{params}", timeout=6) as response:
            posts = json.load(response)["posts"]
        accepted = 0
        for post in posts:
            author = post["author"]
            did = author["did"]
            text = post["record"].get("text", "").strip()
            key = post["uri"].rsplit("/", 1)[-1]
            match = re.search(pattern, text, re.IGNORECASE) if phrase else None
            if not match or did in results:
                continue
            results[did] = {
                "name": author.get("displayName") or author["handle"],
                "handle": author["handle"],
                "text": text,
                "url": f"https://bsky.app/profile/{quote(did, safe=':')}/post/{quote(key, safe='')}",
                "term": term,
                **suggest(text, match.group()),
            }
            accepted += 1
            if accepted == 10:
                break
    return list(results.values())


class Handler(SimpleHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        request = urlsplit(self.path)
        if request.path != "/api/search":
            return super().do_GET()
        query = parse_qs(request.query).get("q", [""])[0]
        terms = list(dict.fromkeys(term.strip() for term in query.split(",") if term.strip()))
        if not 1 <= len(terms) <= 3 or any(len(term) > 80 for term in terms):
            return self.send_json(400, {"error": "Enter 1–3 comma-separated terms, up to 80 characters each."})
        try:
            results = search(terms)
        except HTTPError as error:
            self.log_error("Bluesky returned HTTP %s", error.code)
            message = "Bluesky reached its rate limit. Try again shortly." if error.code == 429 else "Bluesky search is temporarily unavailable. Please retry."
            return self.send_json(503, {"error": message})
        except (URLError, TimeoutError, ValueError, KeyError, TypeError) as error:
            self.log_error("Bluesky request failed (%s)", type(error).__name__)
            return self.send_json(502, {"error": "Could not load posts from Bluesky. Please retry."})
        self.send_json(200, {"results": results})


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3000)
    options = parser.parse_args()
    handler = partial(Handler, directory=str(PUBLIC))
    with ThreadingHTTPServer((options.host, options.port), handler) as server:
        print(f"Listening on http://{options.host}:{options.port}", flush=True)
        server.serve_forever()
