import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import ProxyHandler, build_opener

from album_machine.recommender import Recommender
from album_machine.server import make_server
from tests import first_hundred


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(machine=Recommender(first_hundred()))
        cls.browser = build_opener(ProxyHandler({}))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        with self.browser.open(f"http://127.0.0.1:{self.server.server_port}{path}") as reply:
            return reply.read()

    def numbers(self, path):
        return [pick["number"] for pick in json.loads(self.get(path))]

    def status(self, path):
        with self.assertRaises(HTTPError) as error:
            self.get(path)
        error.exception.close()
        return error.exception.code

    def test_catalogue(self):
        data = json.loads(self.get("/api/catalogue"))
        self.assertEqual(len(data["albums"]), 100)
        self.assertEqual(len(data["albums"][0]["place"]), 2)

    def test_picks(self):
        self.assertEqual(len(self.numbers("/api/near?at=0.5,-0.5")), 6)
        self.assertEqual(self.numbers("/api/match?mood=Meditative")[0], 66)
        self.assertNotIn(66, self.numbers("/api/match?mood=Meditative&skip=66,31"))
        self.assertEqual(len(self.numbers("/api/like?album=20&genre=Rock")), 6)
        self.assertEqual(len(self.numbers("/api/journey?from=-1,-1&to=1,1&steps=7")), 7)
        self.assertEqual(self.numbers("/api/surprise?genre=Reggae"), [48])

    def test_nonsense_is_a_400(self):
        for path in [
            "/api/near", "/api/near?at=1", "/api/near?at=nan,0", "/api/match?mood=Zzz",
            "/api/like?album=999", "/api/journey?from=0,0&to=1,1&steps=99", "/api/near?at=0,0&skip=x",
        ]:
            with self.subTest(path=path):
                self.assertEqual(self.status(path), 400)

    def test_files_outside_the_web_folder_stay_private(self):
        for path in ["/../server.py", "/../data/albums.json", "//etc/passwd", "/nope.html"]:
            with self.subTest(path=path):
                self.assertEqual(self.status(path), 404)


if __name__ == "__main__":
    unittest.main()
