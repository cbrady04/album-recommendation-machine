"""A small local web server: the page in web/, plus a JSON API for it to call."""

import json
import math
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from album_machine.catalogue import Catalogue
from album_machine.moodmap import MOODS
from album_machine.recommender import Filters, Recommender

WEB = (Path(__file__).parent / "web").resolve()
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".woff2": "font/woff2",
}


class BadRequest(Exception):
    pass


class Api:
    """Turns a path and its query into something to send back as JSON."""

    def __init__(self, machine):
        self.machine = machine
        self.routes = {
            "/api/catalogue": self.catalogue,
            "/api/near": self.near,
            "/api/match": self.match,
            "/api/like": self.like,
            "/api/journey": self.journey,
            "/api/surprise": self.surprise,
        }

    def catalogue(self, query):
        catalogue = self.machine.catalogue
        return {
            "albums": [
                {
                    "number": album.number,
                    "title": album.title,
                    "artist": album.artist,
                    "year": album.year,
                    "genre": album.genre,
                    "moods": album.moods,
                    "place": self.machine.places[album.number],
                }
                for album in catalogue.albums
            ],
            "moods": MOODS,
            "genres": catalogue.genres,
            "decades": catalogue.decades,
        }

    def near(self, query):
        return picks_json(self.machine.near(point(query, "at"), filters=filters(query)))

    def match(self, query):
        moods = query.get("mood", [])
        for mood in moods:
            if mood not in MOODS:
                raise BadRequest(f"Unknown mood: {mood}")
        return picks_json(self.machine.match(moods, filters=filters(query)))

    def like(self, query):
        album = self.machine.catalogue.get(whole(one(query, "album")))
        if album is None:
            raise BadRequest("No album has that number")
        return picks_json(self.machine.like(album, filters=filters(query)))

    def journey(self, query):
        steps = whole(one(query, "steps", "5"))
        if not 2 <= steps <= 12:
            raise BadRequest("A journey has 2 to 12 steps")
        return picks_json(
            self.machine.journey(point(query, "from"), point(query, "to"), steps, filters(query))
        )

    def surprise(self, query):
        pick = self.machine.surprise(filters(query))
        return picks_json([pick] if pick else [])


def picks_json(picks):
    return [{"number": pick.album.number, "why": pick.why} for pick in picks]


def one(query, name, default=None):
    value = query.get(name, [default])[0]
    if value is None:
        raise BadRequest(f"Missing: {name}")
    return value


def whole(text):
    try:
        return int(text)
    except ValueError:
        raise BadRequest(f"Not a whole number: {text}") from None


def point(query, name):
    """A place on the map, written as x,y"""
    try:
        x, y = map(float, one(query, name).split(","))
    except ValueError:
        raise BadRequest(f"Not a point: {name}") from None
    if not (math.isfinite(x) and math.isfinite(y)):
        raise BadRequest(f"Not a point: {name}")
    return x, y


def filters(query):
    decade = one(query, "decade", "")
    skip = one(query, "skip", "")
    return Filters(
        genre=one(query, "genre", "") or None,
        decade=whole(decade) if decade else None,
        skip=frozenset(whole(number) for number in skip.split(",")) if skip else frozenset(),
    )


def make_server(port=0, machine=None):
    """A server that only this computer can reach. Port 0 means any free one."""
    api = Api(machine or Recommender(Catalogue.load()))

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path in api.routes:
                try:
                    status, answer = 200, api.routes[url.path](parse_qs(url.query))
                except BadRequest as problem:
                    status, answer = 400, {"error": str(problem)}
                body = json.dumps(answer, ensure_ascii=False).encode()
                self.reply(status, "application/json; charset=utf-8", body)
                return
            file = (WEB / (url.path.lstrip("/") or "index.html")).resolve()
            if file.is_relative_to(WEB) and file.is_file() and file.suffix in TYPES:
                self.reply(200, TYPES[file.suffix], file.read_bytes())
            else:
                self.reply(404, "text/plain; charset=utf-8", b"Not found")

        def reply(self, status, content_type, body):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def serve(port, open_browser=True):
    with make_server(port) as server:
        address = f"http://localhost:{server.server_port}"
        print(f"The machine is running at {address}\nPress Ctrl+C to switch it off.")
        if open_browser:
            webbrowser.open(address)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nBye!")
