import json
from pathlib import Path
import tempfile
import unittest

from scripts.build import ROOT, build, validate_srt


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.demo = dict(id="ukazka", title="Ukázka", description="Test", aliases=[], year=2026,
                         status="demo", episode="S01E01", release="Test", version="1", sample="Ukázka - S01E01.cs.srt")

    def test_build_preserves_demo_and_hides_draft_download(self):
        draft = dict(self.demo, id="rozpracovano", status="draft")
        draft.pop("sample")
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            with tempfile.TemporaryDirectory() as source:
                samples = Path(source)
                (samples / self.demo["sample"]).write_text("1\n00:00:01,000 --> 00:00:02,000\nUkázka\n", encoding="utf-8")
                approved_sample = (samples / self.demo["sample"]).read_bytes()
                build([self.demo, draft], output, samples)
            detail = (output / "anime" / draft["id"] / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("Stáhnout", detail)
            self.assertIn("noindex", detail)
            target = output / "downloads" / self.demo["sample"]
            self.assertEqual(target.read_bytes(), approved_sample)

    def test_duplicate_and_unsafe_samples_are_rejected(self):
        draft = dict(self.demo, status="draft")
        draft.pop("sample")
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            with self.assertRaisesRegex(ValueError, "duplicitní"):
                build([draft, draft], output)
            with self.assertRaisesRegex(ValueError, "ukázky"):
                build([dict(self.demo, sample="../x.cs.srt")], output)
            with self.assertRaisesRegex(ValueError, "ke stažení"):
                build([dict(self.demo, status="draft")], output)
            self.assertEqual(list(output.iterdir()), [])

    def test_published_catalog_exposes_only_approved_files(self):
        records = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8-sig"))
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            build(records, output)
            files = sorted((output / "downloads").glob("*.srt"))
            self.assertEqual([path.name[-14:] for path in files if "S03E" in path.name and "Girlfriends" in path.name],
                             [f" S03E{i}.cs.srt" for i in (10, 11, 12)])
            expected = sum(len(r["episodes"]) for r in records if r["id"] == "chunibyo")
            self.assertEqual(len([p for p in files if "Chunibyo" in p.name]), expected)
            page = (output / "anime/hyakkano/index.html").read_text(encoding="utf-8")
            self.assertEqual(page.count("Stáhnout SRT"), 3)
            self.assertFalse((output / "anime/nocni-tramvaj").exists())

    def test_invalid_srt_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "invalid.srt"
            path.write_text("1\n00:00:02,000 --> 00:00:01,000\nText\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "položka"):
                validate_srt(path)
