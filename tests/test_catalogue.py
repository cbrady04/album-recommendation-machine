import unittest

from album_machine.catalogue import Album, Catalogue
from tests import first_hundred


class CatalogueTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = first_hundred()

    def test_every_album_is_loaded(self):
        self.assertEqual(len(self.catalogue.albums), 100)
        self.assertEqual(self.catalogue.get(3).title, "Blue")
        self.assertIsNone(self.catalogue.get(999))

    def test_search_works_with_a_normal_keyboard(self):
        # The titles use curly quotes, special hyphens and accents
        for typed, number in [("what's going", 1), ("wu-tang", 27), ("lemonade beyonce", 32)]:
            self.assertEqual([a.number for a in self.catalogue.search(typed)], [number])

    def test_slashed_genres_count_as_both(self):
        self.assertEqual(self.catalogue.get(8).genres, ("Pop", "Rock"))
        self.assertNotIn("Pop/Rock", self.catalogue.genres)

    def test_duplicate_numbers_are_rejected(self):
        album = Album(1, "A", "B", 2000, "Rock", 4.0, ("Warm",))
        with self.assertRaises(ValueError):
            Catalogue([album, album])


if __name__ == "__main__":
    unittest.main()
