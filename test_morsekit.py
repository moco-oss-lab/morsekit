import unittest

from morsekit import ITU, WABUN, decode, duration_seconds, encode, units


class TestEncode(unittest.TestCase):
    def test_sos(self):
        self.assertEqual(encode("SOS"), "... --- ...")

    def test_words(self):
        self.assertEqual(encode("HELLO WORLD"),
                         ".... . .-.. .-.. --- / .-- --- .-. .-.. -..")

    def test_case_insensitive(self):
        self.assertEqual(encode("sos"), encode("SOS"))

    def test_digits_and_punct(self):
        self.assertEqual(encode("73!"), "--... ...-- -.-.--")

    def test_unknown_skipped(self):
        self.assertEqual(encode("A~B"), ".- -...")

    def test_unknown_strict(self):
        with self.assertRaises(ValueError):
            encode("A~B", strict=True)

    def test_empty(self):
        self.assertEqual(encode("   "), "")


class TestDecode(unittest.TestCase):
    def test_sos(self):
        self.assertEqual(decode("... --- ..."), "SOS")

    def test_words(self):
        self.assertEqual(decode(".... .. / - .... . .-. ."), "HI THERE")

    def test_roundtrip(self):
        text = "THE QUICK BROWN FOX 0123456789"
        self.assertEqual(decode(encode(text)), text)

    def test_unknown_marked(self):
        self.assertEqual(decode(".- ..--..-- -..."), "A�B")

    def test_unknown_strict(self):
        with self.assertRaises(ValueError):
            decode("..--..--", strict=True)


class TestWabun(unittest.TestCase):
    def test_basic(self):
        # モールス = モ -..-. / ー .--.- / ル -.--. / ス ---.-
        self.assertEqual(encode("モールス", "wabun"),
                         "-..-. .--.- -.--. ---.-")

    def test_roundtrip(self):
        text = "サクラサク"
        self.assertEqual(decode(encode(text, "wabun"), "wabun"), text)

    def test_small_kana_sent_full_size(self):
        self.assertEqual(encode("トウキョウ", "wabun"),
                         encode("トウキヨウ", "wabun"))

    def test_dakuten(self):
        self.assertEqual(encode("カ゛", "wabun"), ".-.. ..")

    def test_no_duplicate_codes(self):
        self.assertEqual(len(set(WABUN.values())), len(WABUN))
        self.assertEqual(len(set(ITU.values())), len(ITU))


class TestTiming(unittest.TestCase):
    def test_paris_is_50_units_with_trailing_gap(self):
        # PARIS itself is 43 units; +7 word gap = the 50-unit standard.
        self.assertEqual(units(encode("PARIS")), 43)

    def test_sos_units(self):
        # S=5, O=11, S=5, plus two 3-unit letter gaps.
        self.assertEqual(units("... --- ..."), 27)

    def test_word_gap(self):
        self.assertEqual(units(". / ."), 1 + 7 + 1)

    def test_duration(self):
        # 50 units at 20 wpm = 3 seconds (PARIS standard).
        self.assertAlmostEqual(duration_seconds(encode("PARIS PARIS"), 20),
                               (43 + 7 + 43) * 1.2 / 20)

    def test_bad_wpm(self):
        with self.assertRaises(ValueError):
            duration_seconds(".", 0)


if __name__ == "__main__":
    unittest.main()
