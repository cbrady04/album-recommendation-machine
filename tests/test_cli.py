import contextlib
import io
import unittest

from album_machine.cli import main


def output_of(*argv):
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        main(argv)
    return printed.getvalue()


class CliTest(unittest.TestCase):
    def test_mood_from_its_first_letters(self):
        self.assertIn("For when you feel meditative", output_of("mood", "medit"))

    def test_like(self):
        self.assertIn("If you like Kid A", output_of("like", "kid", "a"))

    def test_journey_is_numbered_and_the_right_length(self):
        printed = output_of("journey", "sad", "joyful", "-n", "4")
        self.assertIn("4. ", printed)
        self.assertNotIn("5. ", printed)

    def test_filters(self):
        printed = output_of("best", "-g", "jazz", "-d", "1965", "-n", "50")
        self.assertIn("A Love Supreme", printed)
        self.assertNotIn("Kind of Blue", printed)

    def test_helpful_message_instead_of_a_crash(self):
        for argv, message in [
            (["mood", "emp"], "Empowered, Empowering"),
            (["mood", "zzz"], "No mood starts with"),
            (["like", "zzz"], "No album or artist matches"),
            (["best", "-g", "jazz", "-d", "1900"], "Nothing fits"),
            (["surprise", "-g", "jazz", "-d", "1900"], "Nothing fits"),
        ]:
            with self.subTest(argv=argv), self.assertRaises(SystemExit) as stop:
                output_of(*argv)
            self.assertIn(message, str(stop.exception))


if __name__ == "__main__":
    unittest.main()
