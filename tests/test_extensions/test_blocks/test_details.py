"""Test cases for Blocks (details)."""
from ... import util


class TestBlocksDetails(util.MdCase):
    """Test Blocks details cases."""

    extension = ['pymdownx.blocks.details']
    extension_configs = {
        'pymdownx.blocks.details': {
            'types': [
                'custom',
                {'name': 'custom2'},
                {'name': 'custom3', 'class': 'different'},
                {'name': 'custom4', 'class': 'different', 'title': 'Default'},
                {'name': 'custom5', 'title': 'Default'},
                {'name': 'custom6', 'class': 'different', 'title': ''},
                {'name': 'custom7', 'class': ''}
            ]
        }
    }

    def test_optional_title(self):
        """Test that tab is not processed if title is omitted."""

        self.check_markdown(
            R'''
            /// details
            Some *content*
            ///
            ''',
            r'''
            <details>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_type_no_title(self):
        """Test test type as title."""

        self.check_markdown(
            R'''
            /// details
                type: note
                attrs: {class: other}

            Some *content*
            ///
            ''',
            r'''
            <details class="note other">
            <summary>Note</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_type_empty_title(self):
        """Test test empty title."""

        self.check_markdown(
            R'''
            /// details |
                type: note
                attrs: {class: other}

            Some *content*
            ///
            ''',
            r'''
            <details class="note other">
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_details(self):
        """Test details with title."""

        self.check_markdown(
            R'''
            /// details | A Title
            Some *content*
            ///
            ''',
            r'''
            <details>
            <summary>A Title</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_details_open(self):
        """Test details forced open."""

        self.check_markdown(
            R'''
            /// details | A Title
                open: true

            Some *content*
            ///
            ''',
            r'''
            <details open="open">
            <summary>A Title</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom(self):
        """Test custom type (one not shipped by default)."""

        self.check_markdown(
            R'''
            /// custom | A Title
            Some *content*
            ///
            ''',
            r'''
            <details class="custom">
            <summary>A Title</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom_title(self):
        """Test custom title."""

        self.check_markdown(
            R'''
            /// custom
            Some *content*
            ///
            ''',
            r'''
            <details class="custom">
            <summary>Custom</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom_dict_title(self):
        """Test custom title with dictionary form."""

        self.check_markdown(
            R'''
            /// custom2
            Some *content*
            ///
            ''',
            r'''
            <details class="custom2">
            <summary>Custom2</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom_explicit_title(self):
        """Test custom with an explicit, default title."""

        self.check_markdown(
            R'''
            /// custom5
            Some *content*
            ///
            ''',
            r'''
            <details class="custom5">
            <summary>Default</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom_with_class(self):
        """Test custom title with configured custom class."""

        self.check_markdown(
            R'''
            /// custom3
            Some *content*
            ///
            ''',
            r'''
            <details class="different">
            <summary>Different</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom_with_class_and_title(self):
        """Test custom title with configured custom class and title."""

        self.check_markdown(
            R'''
            /// custom4
            Some *content*
            ///
            ''',
            r'''
            <details class="different">
            <summary>Default</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom_with_class_and_empty_title(self):
        """Test custom type with configured custom class and empty default title."""

        self.check_markdown(
            R'''
            /// custom6
            Some *content*
            ///
            ''',
            r'''
            <details class="different">
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom_with_class_and_empty_default_title_override(self):
        """Test custom type with empty default title when an explicit title is given."""

        self.check_markdown(
            R'''
            /// custom6 | Explicit
            Some *content*
            ///
            ''',
            r'''
            <details class="different">
            <summary>Explicit</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_custom_with_empty_class(self):
        """Test that an empty class is treated as no class, and does not remove the default title."""

        self.check_markdown(
            R'''
            /// custom7
            Some *content*
            ///
            ''',
            r'''
            <details class="custom7">
            <summary>Custom7</summary>
            <p>Some <em>content</em></p>
            </details>
            ''',
            True
        )

    def test_headers(self):
        """Test headers in title."""

        self.check_markdown(
            """
            /// details | ### Header in Title
            Content.
            ///

            /// details | ###Header in Title
            Content.
            ///
            """,
            """
            <details>
            <summary>
            <h3>Header in Title</h3>
            </summary>
            <p>Content.</p>
            </details>
            <details>
            <summary>
            <h3>Header in Title</h3>
            </summary>
            <p>Content.</p>
            </details>
            """,
            True
        )

    def test_many_hashes_trailing_backslash(self):
        """Test a heading-like title that cannot match, which took exponential time."""

        title = '# ' + '#a' * 5000 + '\\'
        self.check_markdown(
            f'/// details | {title}\nContent.\n///',
            f'<details>\n<summary>{title}</summary>\n<p>Content.</p>\n</details>'
        )


class TestAdmonitionSaneHeaders(util.MdCase):
    """Test Admonition with SaneHeaders."""

    extension = ['pymdownx.blocks.details', 'pymdownx.saneheaders']
    extension_configs = {}

    def test_headers(self):
        """Test headers in title."""

        self.check_markdown(
            """
            /// details | ### Header in Title
            Content.
            ///

            /// details | ###Header in Title
            Content.
            ///
            """,
            """
            <details>
            <summary>
            <h3>Header in Title</h3>
            </summary>
            <p>Content.</p>
            </details>
            <details>
            <summary>###Header in Title</summary>
            <p>Content.</p>
            </details>
            """,
            True
        )

