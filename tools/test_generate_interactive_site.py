from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import generate_interactive_site as site


class ArticlePublicationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.article = site.Article(
            slug="test",
            year=2026,
            date="2026-09-15",
            title="Test",
            eyebrow="Test",
            subtitle="Test",
            url="/2026/test/",
            summary="Test",
            labels=(),
            themes=(),
        )

    def test_translation_notice_is_idempotent(self) -> None:
        page = "<html><header>Title</header><main>Article</main></html>"
        sources = {self.article.slug: self.article}
        rendered = site.patch_translation_notice(page, self.article, sources)
        self.assertEqual(rendered.count('class="ia-callout warning ia-translation-notice"'), 1)
        self.assertIn("Machine translation from Czech", rendered)
        for _ in range(3):
            self.assertEqual(site.patch_translation_notice(rendered, self.article, sources), rendered)

    def test_article_can_hide_only_its_translation_notice(self) -> None:
        page = '<header><a hreflang="cs-CZ" href="../../../2026/test/">CZ</a></header>\n<main>Text</main>'
        sources = {self.article.slug: self.article}
        with TemporaryDirectory() as directory:
            source = Path(directory) / "source.md"
            source.write_text("---\ntranslation: machine\n---\nText", encoding="utf-8")
            self.assertTrue(site.translation_notice_enabled(source))
            with_notice = site.patch_translation_notice(page, self.article, sources)
            source.write_text("---\ntranslation: machine\nshow_translation_notice: false\n---\nText", encoding="utf-8")
            show = site.translation_notice_enabled(source)
            for snapshot in (page, with_notice):
                self.assertEqual(site.patch_translation_notice(snapshot, self.article, sources, show=show), page)

    def test_bilingual_draft_preview_and_cleanup(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            generated = root / "generated"
            translations = root / "translations"
            output = root / "output"
            page = Path("2026") / "draft"
            en_page = Path("en") / page
            translation = (translations / en_page).with_suffix(".article.md")
            translation.parent.mkdir(parents=True)
            translation.touch()
            for path in (page, en_page):
                (generated / path).mkdir(parents=True)
                (generated / path / "source.md").write_bytes(b"# Draft\n")
            data = {"draft": {"slug": "draft", "date": "2026-11-24", "published": "false"}}
            with patch.object(site, "GENERATED_ROOT", generated), patch.object(
                site, "TRANSLATION_ROOT", translations
            ), patch.object(site, "source_articles", return_value=data):
                site.copy_unpublished_preview_files(output, "/")
                for path in (page, en_page):
                    self.assertEqual((output / path / "source.md").read_bytes(), b"# Draft\n")
                site.remove_unpublished_outputs(output)
                self.assertFalse((output / page).exists())
                self.assertFalse((output / en_page).exists())

    def test_copy_preserves_bytes_and_rewrites_legacy_links(self) -> None:
        for newline in ("\n", "\r\n"):
            with self.subTest(newline=repr(newline)), TemporaryDirectory(prefix="site-copy-test-") as directory:
                root = Path(directory)
                generated = root / "generated"
                article_dir = generated / "2026" / "test"
                article_dir.mkdir(parents=True)
                source = f"Czech: \u017elu\u0165ou\u010dk\u00fd.{newline}".encode("utf-8")
                summary = f"/new/2026/test/{newline}".encode("utf-8")
                page = f'/new/2026/test/{newline}<img src="../../../../images/chart.png">{newline}'.encode("utf-8")
                (article_dir / "source.md").write_bytes(source)
                (article_dir / "caveman.md").write_bytes(summary)
                (article_dir / "index.html").write_bytes(page)
                output = root / "output"
                site.copy_article_files(output, [self.article], "/en/", generated, "en")
                result = output / "en" / "2026" / "test"
                self.assertEqual((result / "source.md").read_bytes(), source)
                self.assertEqual((result / "caveman.md").read_bytes(), summary.replace(b"/new/", b"/en/"))
                expected_page = page.replace(b"/new/", b"/en/").replace(b"../../../../images/", b"../../../images/")
                self.assertEqual((result / "index.html").read_bytes(), expected_page)


if __name__ == "__main__":
    unittest.main()
