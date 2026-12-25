"""Test cases for Quotes."""
from .. import util


class TestQuotes(util.MdCase):
    """Test cases for repo link shortening."""

    extension = [
        'pymdownx.superfences',
        'pymdownx.quotes',
    ]

    extension_configs = {
        'pymdownx.quotes': {
            'callouts': True
        }
    }

    def test_separate_quotes(self):
        """Test separate quotes."""

        self.check_markdown(
            """
            > This is a paragraph

            > This is another paragraph.
            """,
            """
            <blockquote>
            <p>This is a paragraph</p>
            </blockquote>
            <blockquote>
            <p>This is another paragraph.</p>
            </blockquote>
            """,
            True
        )

    def test_together_quotes(self):
        """Test quotes together."""

        self.check_markdown(
            """
            > This is a paragraph
            >
            > This is another paragraph.
            """,
            """
            <blockquote>
            <p>This is a paragraph</p>
            <p>This is another paragraph.</p>
            </blockquote>
            """,
            True
        )

    def test_callout(self):
        """Test callout."""

        self.check_markdown(
            """
            > [!note]
            > Here is a note
            """,
            """
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            <p>Here is a note</p>
            </div>
            """,
            True
        )

    def test_indented_callout(self):
        """Recognize callouts at every indentation accepted for blockquotes."""

        for indent in (' ', '  ', '   '):
            for suffix in ('', '+', '-'):
                with self.subTest(indent=len(indent), suffix=suffix):
                    source = indent + '> [!note]' + suffix + '\n' + indent + '> Content'
                    if suffix:
                        opening = '<details class="note"' + (' open="open"' if suffix == '+' else '') + '>'
                        expected = opening + '\n<summary>Note</summary>\n<p>Content</p>\n</details>'
                    else:
                        expected = (
                            '<div class="admonition note">\n'
                            '<p class="admonition-title">Note</p>\n<p>Content</p>\n</div>'
                        )
                    self.check_markdown(source, expected)

    def test_callout_case(self):
        """Test callout class case insensitive."""

        self.check_markdown(
            """
            > [!NOTE]
            > Here is a note
            """,
            """
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            <p>Here is a note</p>
            </div>
            """,
            True
        )

    def test_callout_title(self):
        """Test callout title."""

        self.check_markdown(
            """
            > [!tip] Here's a tip
            > Use a custom title!
            """,
            """
            <div class="admonition tip">
            <p class="admonition-title">Here's a tip</p>
            <p>Use a custom title!</p>
            </div>
            """,
            True
        )

    def test_callout_title_escaped_quote(self):
        """Test that an escaped `>` at the start of a title is treated as text."""

        self.check_markdown(
            R"""
            > [!warning] \> 95% CPU
            > Content

            > [!warning]+ \>> 95% CPU
            > Content
            """,
            """
            <div class="admonition warning">
            <p class="admonition-title">&gt; 95% CPU</p>
            <p>Content</p>
            </div>
            <details class="warning" open="open">
            <summary>&gt;&gt; 95% CPU</summary>
            <p>Content</p>
            </details>
            """,
            True
        )

    def test_callout_title_blockquote(self):
        """Test that an unescaped `>` at the start of a title is parsed as a blockquote and not dropped."""

        self.check_markdown(
            """
            > [!warning] > Quote
            > Content

            > [!warning]+ > Quote
            > Content
            """,
            """
            <div class="admonition warning">
            <blockquote>
            <p>Quote</p>
            </blockquote>
            <p>Content</p>
            </div>
            <details class="warning" open="open">
            <blockquote>
            <p>Quote</p>
            </blockquote>
            <p>Content</p>
            </details>
            """,
            True
        )

    def test_callout_title_only_quote(self):
        """Test that content is not used as the title when the title is only `>`."""

        self.check_markdown(
            """
            > [!warning] >
            > Content
            """,
            """
            <div class="admonition warning">
            <blockquote></blockquote>
            <p>Content</p>
            </div>
            """,
            True
        )

    def test_callout_open(self):
        """Test callout open."""

        self.check_markdown(
            """
            > [!danger]+ Click to see more
            > I'm collapsible.
            """,
            """
            <details class="danger" open="open">
            <summary>Click to see more</summary>
            <p>I'm collapsible.</p>
            </details>
            """,
            True
        )

    def test_callout_closed(self):
        """Test callout closed."""

        self.check_markdown(
            """
            > [!danger]- Click to see more
            > I'm collapsible.
            """,
            """
            <details class="danger">
            <summary>Click to see more</summary>
            <p>I'm collapsible.</p>
            </details>
            """,
            True
        )

    def test_blank_start(self):
        """Test blank start."""

        self.check_markdown(
            """
            >
            > [!note]
            > This is a note

            >
            >>
            >> [!note]
            >> This is a note
            """,
            """
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            <p>This is a note</p>
            </div>
            <blockquote>
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            <p>This is a note</p>
            </div>
            </blockquote>
            """,
            True
        )

    def test_superfences(self):
        """Test Quotes with SuperFences."""

        self.check_markdown(
            """
            This will work.

            > ```
            > Test
            >
            > Test
            > ```

            This will not.

            > ```
            > Test

            > Test
            > ```
            """,
            """
            <p>This will work.</p>
            <blockquote>
            <div class="highlight"><pre><span></span><code>Test

            Test
            </code></pre></div>
            </blockquote>
            <p>This will not.</p>
            <blockquote>
            <p>```
            Test</p>
            </blockquote>
            <blockquote>
            <p>Test
            ```</p>
            </blockquote>
            """,
            True
        )

    def test_multi_class(self):
        """Test multiple classes."""

        self.check_markdown(
            """
            > [!note | inline | end]
            > This is a note
            """,
            """
            <div class="admonition note inline end">
            <p class="admonition-title">Note</p>
            <p>This is a note</p>
            </div>
            """,
            True
        )

    def test_multi_class_case(self):
        """Ensure first class is case insensitive."""

        self.check_markdown(
            """
            > [!NOTE | INLINE | END]
            > This is a note
            """,
            """
            <div class="admonition note INLINE END">
            <p class="admonition-title">Note</p>
            <p>This is a note</p>
            </div>
            """,
            True
        )

    def test_nested(self):
        """Test nested content."""

        self.check_markdown(
            """
            > [!note]
            > Content
            > > [!danger]
            > > Content
            > > > [!important]
            > > > Content
            > > Content
            > >
            > > Content
            >
            > > [!tip]
            """,
            """
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            <p>Content</p>
            <div class="admonition danger">
            <p class="admonition-title">Danger</p>
            <p>Content</p>
            <div class="admonition important">
            <p class="admonition-title">Important</p>
            <p>Content
            Content</p>
            </div>
            <p>Content</p>
            </div>
            <div class="admonition tip">
            <p class="admonition-title">Tip
            </p>
            </div>
            </div>
            """,
            True
        )

    def test_headers(self):
        """Test headers in title."""

        self.check_markdown(
            """
            > [!note] ### Header in Ttile
            > Content.

            > [!note]+ ### Header in Ttile
            > Content.

            > [!note] ###Header in Ttile
            > Content.

            > [!note]+ ###Header in Ttile
            > Content.
            """,
            """
            <div class="admonition note">
            <h3 class="admonition-title">Header in Ttile</h3>
            <p>Content.</p>
            </div>
            <details class="note" open="open">
            <summary>
            <h3>Header in Ttile</h3>
            </summary>
            <p>Content.</p>
            </details>
            <div class="admonition note">
            <h3 class="admonition-title">Header in Ttile</h3>
            <p>Content.</p>
            </div>
            <details class="note" open="open">
            <summary>
            <h3>Header in Ttile</h3>
            </summary>
            <p>Content.</p>
            </details>
            """,
            True
        )

    def test_headers_first_line(self):
        """Test headers on first line."""

        self.check_markdown(
            """
            > [!note]
            > ### Header in Ttile
            > Content.

            > [!note]+
            > ### Header in Ttile
            > Content.
            """,
            """
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            <h3>Header in Ttile</h3>
            <p>Content.</p>
            </div>
            <details class="note" open="open">
            <summary>Note</summary>
            <h3>Header in Ttile</h3>
            <p>Content.</p>
            </details>
            """,
            True
        )


class TestAdmonitionSaneHeaders(util.MdCase):
    """Test Admonition with SaneHeaders."""

    extension = ['pymdownx.quotes', 'pymdownx.saneheaders']
    extension_configs = {
        'pymdownx.quotes': {
            'callouts': True
        }
    }

    def test_headers(self):
        """Test headers in title."""

        self.check_markdown(
            """
            > [!note] ### Header in Ttile
            > Content.

            > [!note]+ ### Header in Ttile
            > Content.

            > [!note] ###Header in Ttile
            > Content.

            > [!note]+ ###Header in Ttile
            > Content.
            """,
            """
            <div class="admonition note">
            <h3 class="admonition-title">Header in Ttile</h3>
            <p>Content.</p>
            </div>
            <details class="note" open="open">
            <summary>
            <h3>Header in Ttile</h3>
            </summary>
            <p>Content.</p>
            </details>
            <div class="admonition note">
            <p class="admonition-title">###Header in Ttile</p>
            <p>Content.</p>
            </div>
            <details class="note" open="open">
            <summary>###Header in Ttile</summary>
            <p>Content.</p>
            </details>
            """,
            True
        )
