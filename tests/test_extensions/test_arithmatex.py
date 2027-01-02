"""Test cases for Arithmatex."""
from .. import util
from pymdownx.arithmatex import arithmatex_fenced_format


class TestArithmatexLimit(util.MdCase):
    """Test limiting Arithmatex inline and block inputs."""

    extension = [
        'pymdownx.arithmatex'
    ]
    extension_configs = {'pymdownx.arithmatex': {'inline_syntax': ['round'], 'block_syntax': ['square']}}

    def test_round_only(self):
        """Test round only."""

        self.check_markdown(
            "\\(1 + 2 + 3\\)",
            """<p><span class="arithmatex"><span class="MathJax_Preview">1 + 2 + 3</span><script type="math/tex">1 + 2 + 3</script></span></p>"""  # noqa: E501
        )

    def test_square_only(self):
        """Test square only."""

        self.check_markdown(
            r"""
            \[
            1 + 2 + 3
            \]
            """,
            r"""
            <div class="arithmatex">
            <div class="MathJax_Preview">
            1 + 2 + 3
            </div>
            <script type="math/tex; mode=display">
            1 + 2 + 3
            </script>
            </div>
            """,
            True
        )


class TestArithmatexBlockEscapes(util.MdCase):
    """Test escaping cases for Arithmatex blocks."""

    extension = [
        'pymdownx.arithmatex'
    ]
    extension_configs = {}

    def test_escaped_dollar_block(self):
        """Test escaping a dollar."""

        self.check_markdown(
            r'''
            $$3+2\$$
            ''',
            r'''
            <p>$<span class="arithmatex"><span class="MathJax_Preview">3+2\$</span><script type="math/tex">3+2\$</script></span></p>
            ''',  # noqa: E501
            True
        )

    def test_escaped_dollar_dollar_block(self):
        """Test escaping both dollars."""

        self.check_markdown(
            r'''
            $$3+2\$\$
            ''',
            r'''
            <p>$$3+2$$</p>
            ''',
            True
        )

    def test_double_escaped_dollar_block(self):
        """Test double escaping a dollar."""

        self.check_markdown(
            r'''
            $$3+2\\$$
            ''',
            r'''
            <div class="arithmatex">
            <div class="MathJax_Preview">3+2\\</div>
            <script type="math/tex; mode=display">3+2\\</script>
            </div>
            ''',
            True
        )

    def test_escaped_end_block(self):
        """Test escaping an end."""

        self.check_markdown(
            r'''
            \begin{align}3+2\\end{align}
            ''',
            r'''
            <p>\begin{align}3+2\end{align}</p>
            ''',
            True
        )

    def test_double_escaped_end_block(self):
        """Test double escaping an end."""

        self.check_markdown(
            r'''
            \begin{align}3+2\\\end{align}
            ''',
            r'''
            <div class="arithmatex">
            <div class="MathJax_Preview">\begin{align}3+2\\\end{align}</div>
            <script type="math/tex; mode=display">\begin{align}3+2\\\end{align}</script>
            </div>
            ''',
            True
        )

    def test_escaped_bracket_block(self):
        """Test escaping a bracket."""

        self.check_markdown(
            r'''
            \[3+2\\]
            ''',
            r'''
            <p>[3+2\]</p>
            ''',
            True
        )

    def test_double_escaped_bracket_block(self):
        """Test double escaping a bracket."""

        self.check_markdown(
            r'''
            \[3+2\\\]
            ''',
            r'''
            <div class="arithmatex">
            <div class="MathJax_Preview">3+2\\</div>
            <script type="math/tex; mode=display">3+2\\</script>
            </div>
            ''',
            True
        )

    def test_nested_inline_dollar(self):
        """Test nested inline dollar."""

        self.check_markdown(
            R'''
            a $$x$$ b
            ''',
            R'''
            <p>a $<span class="arithmatex"><span class="MathJax_Preview">x</span><script type="math/tex">x</script></span>$ b</p>
            ''',  # noqa: E501
            True
        )

    def test_hang_dollar(self):
        """
        We are just making sure this works.

        Previously this pattern would hang. It isn't supposed to match due to the space before the last dollar,
        but it definitely shouldn't hang the process.
        """

        self.check_markdown(
            r'''
            $z^{[1]} = \begin{bmatrix}w^{[1]T}_1 \\ w^{[1]T}_2 \\ w^{[1]T}_3 \\ w^{[1]T}_4 \end{bmatrix} \begin{bmatrix}x_1 \\ x_2 \\ x_3 \end{bmatrix} + \begin{bmatrix}b^{[1]}_1 \\ b^{[1]}_2 \\ b^{[1]}_3 \\ b^{[1]}_4 \end{bmatrix}= \begin{bmatrix}w^{[1]T}_1 x + b^{[1]}_1 \\ w^{[1]T}_2 x + b^{[1]}_2\\ w^{[1]T}_3 x + b^{[1]}_3 \\ w^{[1]T}_4 x + b^{[1]}_4 \end{bmatrix} $
            ''',  # noqa: E501
            r'''
            <p>$z^{[1]} = \begin{bmatrix}w^{[1]T}_1 \ w^{[1]T}_2 \ w^{[1]T}_3 \ w^{[1]T}_4 \end{bmatrix} \begin{bmatrix}x_1 \ x_2 \ x_3 \end{bmatrix} + \begin{bmatrix}b^{[1]}_1 \ b^{[1]}_2 \ b^{[1]}_3 \ b^{[1]}_4 \end{bmatrix}= \begin{bmatrix}w^{[1]T}_1 x + b^{[1]}_1 \ w^{[1]T}_2 x + b^{[1]}_2\ w^{[1]T}_3 x + b^{[1]}_3 \ w^{[1]T}_4 x + b^{[1]}_4 \end{bmatrix} $</p>
            ''',  # noqa: E501
            True
        )


class TestArithmatexGenericWrap(util.MdCase):
    """Test generic wraps that contain braces."""

    extension = [
        'pymdownx.arithmatex'
    ]
    extension_configs = {
        'pymdownx.arithmatex': {
            'generic': True,
            'tex_inline_wrap': ['\\begin{math}', '\\end{math}'],
            'tex_block_wrap': ['\\begin{equation}', '\\end{equation}']
        }
    }

    def test_inline_wrap(self):
        """Test inline wrap with braces."""

        self.check_markdown(
            "$1 + 2$",
            r"""<p><span class="arithmatex">\begin{math}1 + 2\end{math}</span></p>"""
        )

    def test_block_wrap(self):
        """Test block wrap with braces."""

        self.check_markdown(
            r"""
            $$
            1 + 2
            $$
            """,
            r"""
            <div class="arithmatex">\begin{equation}
            1 + 2
            \end{equation}</div>
            """,
            True
        )


class TestFencedArithmatexQuotedAttributes(util.MdCase):
    """Preserve quoted fence attributes."""

    extension = ['attr_list', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.superfences': {
            'custom_fences': [{
                'name': 'math',
                'class': 'sample"custom',
                'format': arithmatex_fenced_format()
            }]
        }
    }

    def test_quoted_attributes(self):
        """Escape literal quotes and preserve existing character references."""

        self.check_markdown(
            r'''
            ```math {.extra id='figure"part' data-json='{"x":1}' data-note='A &quot;B&quot; &amp; C'}
            x
            ```
            ''',
            r'''
            <div id="figure&quot;part" class="sample&quot;custom extra" data-json="{&quot;x&quot;:1}" data-note="A &quot;B&quot; &amp; C">\[
            x
            \]</div>
            ''',  # noqa: E501
            True
        )


class TestArithmatexUnclosed(util.MdCase):
    r"""
    Test large inputs with unclosed inline openers.

    Previously, a run of unclosed `\(` would take quadratic (or worse) time. We only check the results, not the time.
    """

    extension = [
        'pymdownx.arithmatex',
        'pymdownx.inlinehilite'
    ]
    extension_configs = {
        'pymdownx.arithmatex': {
            'generic': True
        }
    }

    count = 10000

    def test_unclosed_round(self):
        """Test many unclosed round openers."""

        self.check_markdown(
            '\\(' * self.count,
            '<p>' + '(' * self.count + '</p>'
        )

    def test_unclosed_round_then_dollar(self):
        """Test that unclosed round openers do not prevent later dollar math from being found."""

        self.check_markdown(
            '\\(' * self.count + ' $a$',
            '<p>' + '(' * self.count + ' <span class="arithmatex">\\(a\\)</span></p>'
        )

    def test_round_closed_at_end(self):
        """Test that the first of many round openers is closed by a closer at the very end."""

        self.check_markdown(
            '\\(' * self.count + 'b\\)',
            '<p><span class="arithmatex">' + '\\(' * self.count + 'b\\)</span></p>'
        )

    def test_unclosed_round_between_code(self):
        """Test many unclosed round openers each followed by inline code."""

        self.check_markdown(
            '\\(`a`' * self.count,
            '<p>' + '(<code>a</code>' * self.count + '</p>'
        )

    def test_unclosed_round_between_dollar(self):
        """Test many unclosed round openers each followed by valid dollar math."""

        self.check_markdown(
            '\\($a$' * self.count,
            '<p>' + '(<span class="arithmatex">\\(a\\)</span>' * self.count + '</p>'
        )

    def test_unclosed_round_between_escapes(self):
        """Test many unclosed round openers each preceded by an escaped backslash."""

        self.check_markdown(
            '\\\\\\(' * self.count,
            '<p>' + '\\(' * self.count + '</p>'
        )

    def test_unclosed_round_other_paragraph(self):
        """Test that an unclosed opener does not affect a similar looking opener in another paragraph."""

        self.check_markdown(
            r'''
            \(a\\\\)

            \(\\\)
            ''',
            r'''
            <p>(a\\)</p>
            <p><span class="arithmatex">\(\\\)</span></p>
            ''',
            True
        )

    def test_unclosed_dollar(self):
        """Test many unclosed dollar openers."""

        self.check_markdown(
            'a ' + '$' * self.count,
            '<p>a ' + '$' * self.count + '</p>'
        )

    def test_unclosed_smart_dollar_space(self):
        """Test many smart dollars whose closer is preceded by a space."""

        self.check_markdown(
            '$a ' * self.count,
            '<p>' + '$a ' * self.count + '</p>'
        )


class TestArithmatexUnclosedDumbDollar(util.MdCase):
    """Test large inputs with unclosed inline openers and smart dollar disabled."""

    extension = [
        'pymdownx.arithmatex'
    ]
    extension_configs = {
        'pymdownx.arithmatex': {
            'generic': True,
            'smart_dollar': False
        }
    }

    count = 10000

    def test_unclosed_dollar(self):
        """Test many unclosed dollar openers."""

        self.check_markdown(
            'a ' + '$' * self.count,
            '<p>a ' + '$' * self.count + '</p>'
        )

    def test_unclosed_round(self):
        """Test many unclosed round openers."""

        self.check_markdown(
            '\\(' * self.count,
            '<p>' + '(' * self.count + '</p>'
        )


class TestArithmatexInvalidWrap(util.MdCase):
    """Test that a malformed wrap config is rejected with a clear error."""

    extension = [
        'pymdownx.arithmatex'
    ]

    def test_invalid_wraps(self):
        """Test wraps that are not a pair of strings."""

        import markdown

        for name in ('tex_inline_wrap', 'tex_block_wrap'):
            for wrap in (['\\('], ['\\(', '\\)', 'extra'], '()', [1, 2], None):
                with self.subTest(name=name, wrap=wrap):
                    with self.assertRaisesRegex(ValueError, name):
                        markdown.markdown(
                            '$x$',
                            extensions=['pymdownx.arithmatex'],
                            extension_configs={'pymdownx.arithmatex': {'generic': True, name: wrap}}
                        )
