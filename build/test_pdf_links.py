import tempfile
import unittest
from pathlib import Path

from pdf_links import pdf_href, rewrite_links


class PdfLinkTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.chapter = self.root / "chapters/ch01.md"
        self.appendix = self.root / "chapters/appendices.md"
        self.lab = self.root / "labs/lab 1/README.md"
        for file in (self.chapter, self.appendix, self.lab):
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
        self.destinations = {
            self.chapter: {"": "chapter-1", "questions": "chapter-1--questions"},
            self.appendix: {"": "appendices", "questions": "appendices--questions"},
        }

    def href(self, link):
        return pdf_href(link, self.chapter, self.destinations, self.root)

    def test_heading_belongs_to_its_source_document(self):
        self.assertEqual(self.href("#questions"), "#chapter-1--questions")
        self.assertEqual(self.href("../chapters/appendices.md#questions"), "#appendices--questions")
        self.assertEqual(self.href("./appendices.md"), "#appendices")
        for bad in ("missing.md", "appendices.md#absent", "../../outside", "file:///tmp/local"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.href(bad)

    def test_repository_file_directory_and_external_query(self):
        repo = "https://github.com/sanketsudake/agentic-engineering"
        self.assertEqual(self.href("../labs/lab%201/"), repo + "/tree/main/labs/lab%201")
        self.assertEqual(self.href("../labs/lab%201/README.md#setup"), repo + "/blob/main/labs/lab%201/README.md#setup")
        self.assertEqual(self.href("/books/"), "https://ssudake.com/books/")
        html = '<a title="Docs" href="https://example.org/doc?a=1&amp;b=2#part">Docs</a>'
        self.assertEqual(rewrite_links(html, self.chapter, self.destinations, self.root), html)


if __name__ == "__main__":
    unittest.main()
