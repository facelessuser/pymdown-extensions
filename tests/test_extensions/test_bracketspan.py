"""Test cases for BracketSpan."""
from .. import util


class TestBracketSpan(util.MdCase):
    """Test BracketSpan."""

    extension = ['pymdownx.bracketspan', 'attr_list']
    extension_configs = {}

    def test_bracketspan(self):
        """Test bracket span."""

        self.check_markdown(
            """
            [test]{.class}

            [test [nesting]{#id} spans]{.class}

            [test [more]{#id} [nesting]{.class} cases and no attribute]{}

            [test [deep [nested]{.multiple .class} [spans]{#id .class}]{.more} and [make]{} sure they]{} work

            []{}

            [test [another]{#id}com[pli[cated_test_case[with]{.class} a lot of [nesting]{attr="value"}

            [will not match]

            [will not match

            [example]{.no-span}

            [example]: https://example.com
            """,
            """
            <p><span class="class">test</span></p>
            <p><span class="class">test <span id="id">nesting</span> spans</span></p>
            <p><span>test <span id="id">more</span> <span class="class">nesting</span> cases and no attribute</span></p>
            <p><span>test <span class="more">deep <span class="multiple class">nested</span> <span class="class" id="id">spans</span></span> and <span>make</span> sure they</span> work</p>
            <p><span></span></p>
            <p>[test <span id="id">another</span>com[pli[cated_test_case<span class="class">with</span> a lot of <span attr="value">nesting</span></p>
            <p>[will not match]</p>
            <p>[will not match</p>
            <p><a class="no-span" href="https://example.com">example</a></p>
            """,  # noqa: E501
            True
        )

    def test_bracketspan_colon_attributes(self):
        """Test attributes with a leading colon."""

        self.check_markdown(
            R'''
            [text]{: .cls}

            [text]{:.cls}

            [a [b]{: .x} c]{: #y}
            ''',
            '''
            <p><span class="cls">text</span></p>
            <p><span class="cls">text</span></p>
            <p><span id="y">a <span class="x">b</span> c</span></p>
            ''',
            True
        )

    def test_brackets_in_nested_span_attributes(self):
        """Test that brackets in an attribute do not affect the outer span or the next span."""

        self.check_markdown(
            """
            [Press [Save]{title="Shortcut [Ctrl+S]"} to finish]{.tip}.

            See [help]{.link} for instructions.
            """,
            """
            <p><span class="tip">Press <span title="Shortcut [Ctrl+S]">Save</span> to finish</span>.</p>
            <p>See <span class="link">help</span> for instructions.</p>
            """,
            True
        )

    def test_bracketspan_unpaired_open_before_cached_span(self):
        """Test that an unpaired opening bracket before a cached span does not corrupt the span's position."""

        self.check_markdown(
            """
            [[]{#a}[b[]{#c}

            [[]{.a}[b[]{.c} and [more [text]{#d}
            """,
            """
            <p>[<span id="a"></span>[b<span id="c"></span></p>
            <p>[<span class="a"></span>[b<span class="c"></span> and [more <span id="d">text</span></p>
            """,
            True
        )


class TestBracketSpanTables(util.MdCase):
    """Test BracketSpan in tables."""

    extension = ['pymdownx.bracketspan', 'attr_list', 'tables']
    extension_configs = {}

    def test_brackets_in_nested_span_attributes_table(self):
        """Test that brackets in an attribute do not affect a span in the next table cell."""

        self.check_markdown(
            """
            A | B
            - | -
            [Press [Save]{title="Shortcut [Ctrl+S]"} to finish]{.tip} | See [help]{.link} for instructions
            """,
            """
            <table>
            <thead>
            <tr>
            <th>A</th>
            <th>B</th>
            </tr>
            </thead>
            <tbody>
            <tr>
            <td><span class="tip">Press <span title="Shortcut [Ctrl+S]">Save</span> to finish</span></td>
            <td>See <span class="link">help</span> for instructions</td>
            </tr>
            </tbody>
            </table>
            """,
            True
        )


class TestBracketSpanNoAttrList(util.MdCase):
    """Test BracketSpan with no `attr_list`."""

    extension = ['pymdownx.bracketspan']
    extension_configs = {}

    def test_bracketspan_no_attr_list(self):
        """Test no attribute list."""

        self.check_markdown(
            """
            [test]{.class}
            """,
            """
            <p>[test]{.class}</p>
            """,
            True
        )
