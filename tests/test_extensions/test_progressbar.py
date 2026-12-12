"""Test cases for ProgressBar."""
from markdown import Markdown
import pytest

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

    def test_nonpositive_increment_with_level_classes(self):
        """Reject invalid increments before parsing Markdown."""

        for increment in (0, -5):
            with pytest.raises(ValueError, match="progress_increment must be positive"):
                Markdown(
                    extensions=self.extension,
                    extension_configs={'pymdownx.progressbar': {'progress_increment': increment}}
                )
