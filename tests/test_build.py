import json
from pathlib import Path
import tempfile
import unittest

from scripts.build import ROOT, build, validate_srt


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.demo = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8-sig"))[0]

    def test_build_preserves_demo_and_hides_draft_download(self):
        draft = dict(self.demo, id="rozpracovano", status="draft")
        draft.pop("sample")
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            build([self.demo, draft], output)
            detail = (output / "anime" / draft["id"] / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("Stáhnout", detail)
            self.assertIn("noindex", detail)
            target = output / "downloads" / self.demo["sample"]
            self.assertEqual(target.read_bytes(), (ROOT / "samples" / target.name).read_bytes())

    def test_duplicate_and_unsafe_samples_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            with self.assertRaisesRegex(ValueError, "duplicitní"):
                build([self.demo, self.demo], output)
            with self.assertRaisesRegex(ValueError, "ukázky"):
                build([dict(self.demo, sample="../x.cs.srt")], output)
            with self.assertRaisesRegex(ValueError, "ke stažení"):
                build([dict(self.demo, status="draft")], output)
            self.assertEqual(list(output.iterdir()), [])

    def test_invalid_srt_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "invalid.srt"
            path.write_text("1\n00:00:02,000 --> 00:00:01,000\nText\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "položka"):
                validate_srt(path)
