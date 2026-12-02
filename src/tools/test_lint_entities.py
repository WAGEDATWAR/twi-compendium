"""Tests for the lint_entities.py warning rules (D-014).

Run: python -I src/tools/test_lint_entities.py
The end-to-end cases need src/Source_Text/ (gitignored, D-001) and are skipped without it."""
import os, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lint_entities as L  # noqa: E402


def spelled(num, text):
    return L.number_spelled(num, L.word_tokens(text))


class NumberWords(unittest.TestCase):
    def test_spelled_numbers_found(self):
        cases = [
            ("536", "…Five hundred and thirty six miles, given minimal change"),
            ("8.2", "require roughly eight point two hours to recharge fully."),
            ("6256", "Six thousand two hundred and fifty…six."),
            ("120", "some one hundred and twenty feet away"),
            ("25", "I’m twenty five. My name is Geneva."),
            ("521", "Five hundred and…twenty one. A good number"),
            ("438", "four hundred and thirty-eight combined Workers"),
            ("158", "After the one hundred and fifty-eighth time, Lyon stopped"),
            ("20651", "boring after twenty thousand six hundred and fifty-one times."),
            ("220", "“Twenty—two hundred and twenty gold pieces for a flower.”"),
            ("50000", "over fifty thousand soldiers marching"),
            ("600", "increased from six hundred?"),
            ("1200", "twelve hundred soldiers"),
            ("100", "a hundred feet away"),
            ("3", "the third time"),
        ]
        for num, text in cases:
            with self.subTest(num=num):
                self.assertTrue(spelled(num, text), text)

    def test_real_mismatches_still_caught(self):
        cases = [
            ("220", "two hundred and twenty eight gold pieces"),  # head of a larger number
            ("20", "one hundred and twenty feet"),  # tail of a larger number
            ("2", "twenty two"),
            ("536", "five hundred and thirty seven miles"),
            ("8.2", "eight point three hours"),
            ("8.2", "eight hours"),
            ("6000", "six hundred soldiers"),
            ("2200", "two thousand two hundred and one"),
            ("7", "seventeen"),
            ("158", "one hundred and fifty-eight thousand"),
        ]
        for num, text in cases:
            with self.subTest(num=num, text=text):
                self.assertFalse(spelled(num, text), text)

    def test_dash_is_a_break(self):
        # 'Twenty—two hundred' is a restart, not 2200
        self.assertFalse(spelled("2220", "Twenty—two hundred and twenty gold"))


class BracketTerms(unittest.TestCase):
    def found(self, term, window):
        return L.bracket_found(term, window, L.squash(window))

    def test_label_variants_found(self):
        cases = [
            ("Witches", "There was a dead [Witch]—and she lost her schoolhouse."),
            ("Councilwoman", "one of the hated Lancrel [Councilwomen]."),
            ("Flash Step", "Pisces had [Flashstepped] out of the cave"),
            ("Pinpoint Shot", "“[Pinpoint Sh—]”"),
            ("Flashbang", "“[Flashba—]”"),
            ("Arctic Cryomancer", "The [Artic Cryomancer]’s pale eyes"),
            ("Mages", "The two [Mages] concluded"),
            ("Mage", "The two [Mages] concluded"),
        ]
        for term, window in cases:
            with self.subTest(term=term):
                self.assertTrue(self.found(term, window), window)

    def test_real_mismatches_still_caught(self):
        cases = [
            ("Witch", "her robes and hat were that of a [Mage]."),
            ("Councilman", "Elmmet’s one of Lancrel’s big leaders. [Thief] or not"),
            ("Sage", "the [Mage] spoke"),  # short terms get no typo leeway
            ("Fireball", "she cast [Fire Arrow]"),
            ("Pinpoint Shot", "“[Pin—]”"),  # cut-off stem too short to trust
            ("Flash Step", "[Flashing Blade]"),
            ("Ice Mage", "the [Ice Wall] rose"),
        ]
        for term, window in cases:
            with self.subTest(term=term):
                self.assertFalse(self.found(term, window), window)


@unittest.skipUnless(os.path.isdir(os.path.join(L.SRC, "Source_Text")), "needs src/Source_Text (D-001)")
class EndToEnd(unittest.TestCase):
    def run_lint(self, bullet):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write("# T\n\n- %s\n" % bullet)
        try:
            errs, warns, claims = [], [], []
            L.lint(fh.name, errs, warns, claims)
            return errs, warns
        finally:
            os.unlink(fh.name)

    def test_spelled_number_passes(self):
        errs, warns = self.run_lint("Klbkch quotes 328 gold. (Book 5, Ch4.12 L339)")
        self.assertEqual((errs, warns), ([], []))

    def test_wrong_number_warns(self):
        errs, warns = self.run_lint("Klbkch quotes 329 gold. (Book 5, Ch4.12 L339)")
        self.assertEqual(errs, [])
        self.assertEqual(len(warns), 1)
        self.assertIn("lacks 329", warns[0])

    def test_unsupported_bracket_warns(self):
        errs, warns = self.run_lint("Alevica is a [Witch]. (Book 12, Ch6.35 L227-228)")
        self.assertEqual(len(warns), 1)
        self.assertIn("[Witch]", warns[0])


if __name__ == "__main__":
    unittest.main()
