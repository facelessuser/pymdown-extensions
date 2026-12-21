"""Test slugs."""
from .. import util
from pymdownx import slugs


class TestUslugify(util.MdCase):
    """Test Unicode slugs."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify(case="lower")
        }
    }

    def test_literal_separator(self):
        """Do not interpret the word separator as a regular expression replacement."""

        slugify = slugs.slugify()
        self.assertEqual(slugify('Model Results', '\\'), r'Model\Results')
        self.assertEqual(slugify('Model Results', r'\n'), r'Model\nResults')

    def test_slug(self):
        """Test the slug output."""

        self.check_markdown(
            r'# Testing unicode-slugs_headers ±♠Ωℑ',
            r'<h1 id="testing-unicode-slugs_headers-ωℑ">Testing unicode-slugs_headers ±♠Ωℑ</h1>'
        )


class TestUslugifyEncoded(util.MdCase):
    """Test Unicode encoded slugs."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify(case="lower", percent_encode=True)
        }
    }

    def test_slug(self):
        """Test the slug output."""

        self.check_markdown(
            r'# Testing unicode-slugs_headers ±♠Ωℑ with encoding',
            r'<h1 id="testing-unicode-slugs_headers-%CF%89%E2%84%91-with-encoding">'
            'Testing unicode-slugs_headers ±♠Ωℑ with encoding</h1>'
        )


class TestUslugifyCased(util.MdCase):
    """Test Unicode cased slugs."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify()
        }
    }

    def test_slug(self):
        """Test the slug output."""

        self.check_markdown(
            r'# Testing cased unicode-slugs_headers ±♠Ωℑ',
            r'<h1 id="Testing-cased-unicode-slugs_headers-Ωℑ">Testing cased unicode-slugs_headers ±♠Ωℑ</h1>'
        )


class TestUslugifyCasedEncoded(util.MdCase):
    """Test Unicode cased, encoded slugs."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify(percent_encode=True)
        }
    }

    def test_slug(self):
        """Test the slug output."""

        self.check_markdown(
            r'# Testing cased unicode-slugs_headers ±♠Ωℑ with encoding',
            r'<h1 id="Testing-cased-unicode-slugs_headers-%CE%A9%E2%84%91-with-encoding">'
            'Testing cased unicode-slugs_headers ±♠Ωℑ with encoding</h1>'
        )


class TestGFM(util.MdCase):
    """Test GitHub Flavored Markdown style slugs."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify(case="lower-ascii")
        }
    }

    def test_slug(self):
        """Test the slug output."""

        self.check_markdown(
            r'# Testing GFM unicode-slugs_headers ±♠Ωℑ',
            r'<h1 id="testing-gfm-unicode-slugs_headers-Ωℑ">Testing GFM unicode-slugs_headers ±♠Ωℑ</h1>'
        )


class TestGFMEncoded(util.MdCase):
    """Test encoded GitHub Flavored Markdown style slugs."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify(case="lower-ascii", percent_encode=True)
        }
    }

    def test_slug(self):
        """Test the slug output."""

        self.check_markdown(
            r'# Testing GFM unicode-slugs_headers ±♠Ωℑ with encoding',
            r'<h1 id="testing-gfm-unicode-slugs_headers-%CE%A9%E2%84%91-with-encoding">'
            r'Testing GFM unicode-slugs_headers ±♠Ωℑ with encoding</h1>'
        )


class TestNormalize(util.MdCase):
    """Test different normalization methods."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify(normalize='NFD')
        }
    }

    def test_slug(self):
        """Test the slug output."""

        self.check_markdown(
            r'# Théâtre',
            r'<h1 id="Theatre">Théâtre</h1>'
        )


class TestFold(util.MdCase):
    """Test different normalization methods."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify(case='fold')
        }
    }

    def test_slug(self):
        """Test the slug output."""

        self.check_markdown(
            r'# ß',
            r'<h1 id="ss">ß</h1>'
        )


class TestKeepMarks(util.MdCase):
    """Test keeping combining marks."""

    extension = ['markdown.extensions.toc']
    extension_configs = {
        'markdown.extensions.toc': {
            "slugify": slugs.slugify(case='lower', keep_marks=True)
        }
    }

    def test_default_strips_marks(self):
        """Test that combining marks are stripped when `keep_marks` is not enabled."""

        slugify = slugs.slugify(case='lower')
        self.assertEqual(slugify('हिन्दी भाषा', '-'), 'हनद-भष')

    def test_slug(self):
        """Test that combining marks are kept."""

        self.check_markdown(
            r'# हिन्दी भाषा',
            r'<h1 id="हिन्दी-भाषा">हिन्दी भाषा</h1>'
        )

    def test_scripts(self):
        """Test combining marks in various scripts."""

        slugify = slugs.slugify(case='lower', keep_marks=True)
        self.assertEqual(slugify('વાસ્તવિક શહેર', '-'), 'વાસ્તવિક-શહેર')
        self.assertEqual(slugify('தமிழ் மொழி', '-'), 'தமிழ்-மொழி')
        self.assertEqual(slugify('עִבְרִית', '-'), 'עִבְרִית')

    def test_other_invalid_chars(self):
        """Test that characters other than combining marks are still stripped."""

        slugify = slugs.slugify(case='lower', keep_marks=True)
        self.assertEqual(slugify('Hello, World! ±♠', '-'), 'hello-world-')

    def test_percent_encode(self):
        """Test that kept combining marks are percent encoded."""

        slugify = slugs.slugify(keep_marks=True, percent_encode=True)
        self.assertEqual(slugify('हि', '-'), '%E0%A4%B9%E0%A4%BF')

    def test_normalize_nfd(self):
        """Test that diacritics separated by `NFD` are kept."""

        slugify = slugs.slugify(normalize='NFD', keep_marks=True)
        self.assertEqual(slugify('Théâtre', '-'), 'The\u0301a\u0302tre')
