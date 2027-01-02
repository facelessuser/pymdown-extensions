"""Test cases for ProgressBar."""
import re
from markdown import Markdown
import pytest
from pymdownx.progressbar import RE_PROGRESS

from .. import util


class TestProgressBar(util.MdCase):
    """Tests for ProgressBar."""

    extension = [
        'pymdownx.progressbar'
    ]

    def test_non_decimal_separator_after_100(self):
        """Test that `100` followed by a non-dot separator is not treated as a decimal."""

        self.check_markdown(
            '[=100,0%]',
            '<p>[=100,0%]</p>'
        )

    def test_fraction_at_level_boundary(self):
        """The level class should agree with the displayed width at a level threshold."""

        md = Markdown(extensions=self.extension)
        self.assertIn('progress-20plus', md.convert('[=1.13/5.65]'))
        self.assertIn('progress-20plus', md.convert('[=39.994/100]'))
        self.assertIn('progress-40plus', md.convert('[=39.999/100]'))

    def test_nonpositive_increment_with_level_classes(self):
        """Reject invalid increments before parsing Markdown."""

        for increment in (0, -5):
            with pytest.raises(ValueError, match="progress_increment must be positive"):
                Markdown(
                    extensions=self.extension,
                    extension_configs={'pymdownx.progressbar': {'progress_increment': increment}}
                )

    def check_label(self, text, label):
        """Check that the text is a single progress bar with the given label."""

        self.check_markdown(
            text,
            '<p>\n<div class="progress progress-40plus">\n'
            '<div class="progress-bar" style="width:50.00%">\n'
            f'<p class="progress-label">{label}</p>\n'
            '</div>\n</div>\n</p>'
        )

    def test_title_content(self):
        """Test titles that contain quotes and brackets."""

        for title in ('a "b" c', "it's", 'a [b] = c'):
            with self.subTest(title=title):
                self.check_label(f'[=50% "{title}"]', title)

    def test_escaped_progress_bar_in_title(self):
        """Test that a title can contain the start of a progress bar if it is escaped."""

        self.check_label(r'[=50% "a \[=b"]', 'a [=b')

    def test_unclosed_title(self):
        """Test that an unclosed title does not consume the next progress bar."""

        self.check_markdown(
            '[=10% "a [=50% "b"]',
            '<p>[=10% "a <div class="progress progress-40plus">\n'
            '<div class="progress-bar" style="width:50.00%">\n'
            '<p class="progress-label">b</p>\n'
            '</div>\n</div>\n</p>'
        )

    def test_many_unclosed(self):
        """Test many unclosed titles and attribute lists, which took quadratic time."""

        pattern = re.compile(RE_PROGRESS, re.DOTALL)
        self.assertIsNone(pattern.search('[=50% "a ' * 50000))
        self.assertEqual(sum(1 for _ in pattern.finditer('[=50%]{ ' * 50000)), 50000)

    def test_large_fraction_overflow(self):
        """Test that fractions with values overflowing float do not produce `NaN` or crash."""

        big = '1' + '0' * 310
        big2 = '2' + '0' * 310
        self.check_markdown(
            f'[=={big}/{big}]',
            '<p>\n<div class="progress progress-100plus">\n'
            '<div class="progress-bar" style="width:100.00%">\n'
            '<p class="progress-label"></p>\n'
            '</div>\n</div>\n</p>'
        )
        self.check_markdown(
            f'[=={big}/{big2}]',
            '<p>\n<div class="progress progress-40plus">\n'
            '<div class="progress-bar" style="width:50.00%">\n'
            '<p class="progress-label"></p>\n'
            '</div>\n</div>\n</p>'
        )
        self.check_markdown(
            f'[=={big}/1]',
            '<p>\n<div class="progress progress-100plus">\n'
            '<div class="progress-bar" style="width:100.00%">\n'
            '<p class="progress-label"></p>\n'
            '</div>\n</div>\n</p>'
        )
        self.check_markdown(
            f'[==1/{big}]',
            '<p>\n<div class="progress progress-0plus">\n'
            '<div class="progress-bar" style="width:0.00%">\n'
            '<p class="progress-label"></p>\n'
            '</div>\n</div>\n</p>'
        )


class TestProgressBarAttrList(util.MdCase):
    """Tests for ProgressBar with attribute lists."""

    extension = [
        'attr_list',
        'pymdownx.progressbar'
    ]

    def test_attr_list(self):
        """Test an attribute list."""

        self.check_markdown(
            '[=50% "a"]{: .b title="[c]" }',
            '<p>\n<div class="progress progress-40plus b" title="[c]">\n'
            '<div class="progress-bar" style="width:50.00%">\n'
            '<p class="progress-label">a</p>\n'
            '</div>\n</div>\n</p>'
        )
