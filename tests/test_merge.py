# -*- coding: utf-8 -*-
"""python -m unittest discover tests"""
import contextlib, io, os, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import br
import merge

SOURCE = {
    "T/plus#0": "+5 (max)",
    "T/tab#0": "\t+5 (max)",
    "T/own#0": "'-- so be it",
    "T/plain#0": "Line",
    "T/two#0": "One\n\tTwo",
}


class MergeTest(unittest.TestCase):
    def merge(self, name, text):
        """texts.tsv after merging a file with this name and text, as key -> (src, translation)"""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, name)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)
            with mock.patch.object(br, "TRANSLATION", os.path.join(folder, "texts.tsv")), \
                    mock.patch.object(br, "tables", lambda: ["T"]), \
                    mock.patch.object(br, "read_table", lambda _: [(k, k, en) for k, en in SOURCE.items()]), \
                    mock.patch.object(sys, "argv", ["merge.py", path]), \
                    contextlib.redirect_stdout(io.StringIO()):
                merge.main()
                return br.read_translation()

    def text(self, key, uk):
        return self.merge("a.csv", f'key,translation\n{key},"{uk}"\n')[key][1]

    def test_formula_quote_is_taken_off(self):
        for sign in "=+-@":
            self.assertEqual(self.text("T/plus#0", f"'{sign}5 (макс.)"), f"{sign}5 (макс.)")

    def test_formula_quote_before_a_tab(self):
        self.assertEqual(self.text("T/tab#0", "'\t+5 (макс.)"), "\t+5 (макс.)")

    def test_other_quotes_stay(self):
        self.assertEqual(self.text("T/plain#0", "'Рядок'"), "'Рядок'")
        self.assertEqual(self.text("T/own#0", "'-- хай буде так"), "'-- хай буде так")

    def test_src_of_the_export_is_kept(self):
        lines = self.merge("a.csv", "key,translation,src\nT/plain#0,Рядок,0000aaaa\nT/plus#0,+5,\n")
        self.assertEqual(lines["T/plain#0"], ("0000aaaa", "Рядок"))
        self.assertEqual(lines["T/plus#0"], (br.fingerprint(SOURCE["T/plus#0"]), "+5"))

    def test_without_src_the_current_english_is_stamped(self):
        lines = self.merge("a.csv", "key;translation\nT/plain#0;Рядок\n")
        self.assertEqual(lines["T/plain#0"], (br.fingerprint("Line"), "Рядок"))

    def test_line_breaks_and_tabs(self):
        self.assertEqual(self.text("T/two#0", "Один\r\n\tДва"), "Один\n\tДва")

    def test_tsv_batch_is_taken_as_written(self):
        lines = self.merge("a.tsv", "T/plus#0\t'+5\nT/two#0\tОдин\\n\\tДва\n")
        self.assertEqual(lines["T/plus#0"], (br.fingerprint(SOURCE["T/plus#0"]), "'+5"))
        self.assertEqual(lines["T/two#0"][1], "Один\n\tДва")

    def test_unknown_key_stops(self):
        with self.assertRaisesRegex(SystemExit, "line 2: unknown key T/none#0"):
            self.merge("a.csv", "key,translation\nT/none#0,Рядок\n")


if __name__ == "__main__":
    unittest.main()
