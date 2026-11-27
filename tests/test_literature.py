import csv
from pathlib import Path
import re
import unittest


class LiteratureLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        path = cls.root / "docs" / "literature" / "library.csv"
        with path.open(encoding="utf-8", newline="") as stream:
            cls.rows = list(csv.DictReader(stream))

    def test_ids_and_identifiers_are_unique(self):
        ids = [row["id"] for row in self.rows]
        identifiers = [row["identifier"] for row in self.rows]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_arxiv_identifiers_have_canonical_shape(self):
        for row in self.rows:
            if row["identifier"].startswith("arXiv:"):
                self.assertRegex(row["identifier"], re.compile(r"^arXiv:\d{4}\.\d{4,5}$"))
                self.assertIn(row["identifier"].removeprefix("arXiv:"), row["source_url"])

    def test_abstract_only_rows_are_explicitly_limited(self):
        for row in self.rows:
            if row["reading_status"] == "abstract only":
                self.assertIn("[abstract only]", row["notes"])

    def test_known_mismatched_ids_are_not_supporting_entries(self):
        identifiers = {row["identifier"] for row in self.rows}
        self.assertNotIn("arXiv:2508.10997", identifiers)
        self.assertNotIn("arXiv:2609.28825", identifiers)

    def test_thesis_scale_library_has_at_least_sixty_sources(self):
        self.assertGreaterEqual(len(self.rows), 60)

    def test_relevant_papers_have_traceable_reading_notes(self):
        notes_dir = self.root / "docs" / "literature" / "notes"
        for row in self.rows:
            if row["reading_status"] in {"relevant sections read", "full text read"}:
                note = notes_dir / f"{row['id']}.md"
                self.assertTrue(note.is_file(), f"missing reading note for {row['id']}")
                text = note.read_text(encoding="utf-8")
                self.assertIn("Reading status:", text)

    def test_at_least_thirty_core_entries_have_section_level_evidence(self):
        by_id = {row["id"]: row for row in self.rows}
        topic_path = self.root / "docs" / "literature" / "topic_map.csv"
        with topic_path.open(encoding="utf-8", newline="") as stream:
            core_ids = [row["id"] for row in csv.DictReader(stream) if row["tier"] == "core"]
        strong = {
            "relevant sections read",
            "full text read",
            "documentation page reviewed",
        }
        strong_core = [key for key in core_ids if by_id[key]["reading_status"] in strong]
        self.assertGreaterEqual(len(strong_core), 30)

    def test_bibtex_has_exactly_one_key_for_every_library_row(self):
        bib_path = Path(__file__).resolve().parents[1] / "docs" / "literature" / "references.bib"
        bib_text = bib_path.read_text(encoding="utf-8")
        keys = re.findall(r"^@\w+\{([^,]+),$", bib_text, flags=re.MULTILINE)
        self.assertEqual(set(keys), {row["id"] for row in self.rows})
        self.assertEqual(len(keys), len(set(keys)))

    def test_bibtex_contains_every_verified_arxiv_identifier(self):
        bib_path = Path(__file__).resolve().parents[1] / "docs" / "literature" / "references.bib"
        bib_text = bib_path.read_text(encoding="utf-8")
        for row in self.rows:
            if row["identifier"].startswith("arXiv:"):
                arxiv_id = row["identifier"].removeprefix("arXiv:")
                self.assertIn(f"eprint = {{{arxiv_id}}}", bib_text)

    def test_bibtex_contains_every_verified_doi(self):
        bib_path = Path(__file__).resolve().parents[1] / "docs" / "literature" / "references.bib"
        bib_text = bib_path.read_text(encoding="utf-8")
        for row in self.rows:
            if row["identifier"].startswith("DOI:"):
                doi = row["identifier"].removeprefix("DOI:")
                self.assertIn(f"doi = {{{doi}}}", bib_text)


if __name__ == "__main__":
    unittest.main()
