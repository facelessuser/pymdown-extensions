"""Test cases for Highlight."""
from .. import util
from pymdownx.highlight import PygmentsVersionError
from unittest import mock
import markdown
import unittest


class TestHighlightGuess(util.MdCase):
    """Test that highlighting works with guessing."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'guess_lang': True
        }
    }

    def test_guess(self):
        """Test guessing."""

        self.check_markdown(
            r'''
            ```
            import test
            test.test()
            ```
            ''',
            '''
            <div class="highlight"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestHighlightGuessBlock(util.MdCase):
    """Test that highlighting works with guessing for block."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'guess_lang': "block"
        }
    }

    def test_guess_block(self):
        """Test guessing for block."""

        self.check_markdown(
            r'''
            ```
            import test
            test.test()
            ```
            ''',
            '''
            <div class="highlight"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )

    def test_no_guess_inline(self):
        """Test inline code is not language guessed."""
        self.check_markdown(
            r'''
            `int i = std::numeric_limits<int>::min();`
            ''',
            '''
            <p><code>int i = std::numeric_limits&lt;int&gt;::min();</code></p>
            ''',
            True
        )


class TestHighlightAutoTitle(util.MdCase):
    """Test title cases."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'auto_title': True
        }
    }

    def test_auto_tile(self):
        """Test auto title."""

        self.check_markdown(
            r'''
            ```pycon
            >>> import test
            ```
            ''',
            r'''
            <div class="highlight"><span class="filename">Python Console Session</span><pre><span></span><code><span class="gp">&gt;&gt;&gt; </span><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestHighlightAutoTitleMap(util.MdCase):
    """Test title cases."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'auto_title': True,
            "auto_title_map": {
                "Python Console Session": "Python"
            }
        }
    }

    def test_auto_tile_map(self):
        """Test auto title."""

        self.check_markdown(
            r'''
            ```pycon
            >>> import test
            ```
            ''',
            r'''
            <div class="highlight"><span class="filename">Python</span><pre><span></span><code><span class="gp">&gt;&gt;&gt; </span><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestHighlightAutoTitleMapHTML(util.MdCase):
    """Test title cases."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'auto_title': True,
            "auto_title_map": {
                "Python Console Session": {"title": "<strong>Python</strong>", "mode": "html"}
            }
        }
    }

    def test_auto_tile_map(self):
        """Test auto title."""

        self.check_markdown(
            r'''
            ```pycon
            >>> import test
            ```
            ''',
            r'''
            <div class="highlight"><span class="filename"><strong>Python</strong></span><pre><span></span><code><span class="gp">&gt;&gt;&gt; </span><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestHighlightAutoTitleMapBadTitleMode(util.MdCase):
    """Test title cases."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'auto_title': True,
            "auto_title_map": {
                "Python Console Session": {"title": "<strong>Python</strong>", "mode": "bad"}
            }
        }
    }

    def test_auto_tile_map(self):
        """Test auto title."""

        self.check_markdown(
            r'''
            ```pycon
            >>> import test
            ```
            ''',
            r'''
            <div class="highlight"><span class="filename">&lt;strong&gt;Python&lt;/strong&gt;</span><pre><span></span><code><span class="gp">&gt;&gt;&gt; </span><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestHighlightInline(util.MdCase):
    """Test highlight inline."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'linenums_style': 'pymdownx-inline'
        }
    }

    def test_pymdownx_inline(self):
        """Test new inline mode."""

        self.check_markdown(
            r'''
            ```python linenums="1"
            import test
            test.test()
            ```
            ''',
            r'''
            <div class="highlight"><pre><span></span><code><span class="linenos" data-linenos="1 "></span><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="linenos" data-linenos="2 "></span><span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestNoClass(util.MdCase):
    """Test no class."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences', 'markdown.extensions.attr_list']
    extension_configs = {
        'pymdownx.highlight': {
            'css_class': ''
        }
    }

    def test_no_class(self):
        """Test with no class."""

        self.check_markdown(
            r'''
            ```python
            import test
            test.test()
            ```
            ''',
            r'''
            <div><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )

    def test_no_class_and_user_class(self):
        """Test with no class and user class."""

        self.check_markdown(
            r'''
            ```{.python .more}
            import test
            test.test()
            ```
            ''',
            r'''
            <div class="more"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )

    def test_no_class_and_user_class_linenums(self):
        """Test with no class and user class and table format."""

        self.check_markdown(
            r'''
            ```{.python .more linenums="1"}
            import test
            test.test()
            ```
            ''',
            r'''
            <div class="more"><table class="table"><tr><td class="linenos"><div class="linenodiv"><pre><span></span><span class="normal">1</span>
            <span class="normal">2</span></pre></div></td><td class="code"><div><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div></td></tr></table></div>
            ''',  # noqa: E501
            True
        )


class TestNoClassNoPygments(util.MdCase):
    """Test no class."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'css_class': '',
            'use_pygments': False
        }
    }

    def test_no_class_no_pygments(self):
        """Test with no class and no Pygments."""

        self.check_markdown(
            r'''
            ```python
            import test
            test.test()
            ```
            ''',
            r'''
            <pre><code class="language-python">import test
            test.test()</code></pre>
            ''',
            True
        )


class TestCustomLangPrefixNoPygments(util.MdCase):
    """Test custom language prefix."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences', 'pymdownx.inlinehilite']
    extension_configs = {
        'pymdownx.highlight': {
            'language_prefix': 'lang-',
            'use_pygments': False
        }
    }

    def test_custom_prefix_no_pygments(self):
        """Test with custom prefix and no Pygments."""

        self.check_markdown(
            r'''
            ```python
            import test
            test.test()
            ```
            ''',
            r'''
            <pre class="highlight"><code class="lang-python">import test
            test.test()</code></pre>
            ''',
            True
        )

    def test_custom_prefix_no_pygments_inline(self):
        """Test with custom prefix and no Pygments with inline code."""

        self.check_markdown(
            '`#!python import test`',
            '<p><code class="lang-python highlight">import test</code></p>'
        )


class TestNoPygments(util.MdCase):
    """Test no Pygments."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'use_pygments': False
        }
    }

    def test_no_pygments(self):
        """Test with no Pygments."""

        self.check_markdown(
            r'''
            ```python
            import test
            test.test()
            ```
            ''',
            r'''
            <pre class="highlight"><code class="language-python">import test
            test.test()</code></pre>
            ''',
            True
        )

    def test_no_pygments_linenums(self):
        """Test with no Pygments and line numbers."""

        self.check_markdown(
            r'''
            ```python linenums="1"
            import test
            test.test()
            ```
            ''',
            r'''
            <p><code>python linenums="1"
            import test
            test.test()</code></p>
            ''',
            True
        )

    def test_no_pygments_extraneous_new_lines(self):
        """Test that extraneous new lines are not included."""

        self.check_markdown(
            r'''
            Test

                import test
                test.test()


            Test
            ''',
            r'''
            <p>Test</p>
            <pre class="highlight"><code>import test
            test.test()</code></pre>
            <p>Test</p>
            ''',
            True
        )


class TestNoPygmentsCustomLineClass(util.MdCase):
    """Test no Pygments with custom line number class."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'use_pygments': False,
            'linenums_class': 'line-numbers',
            'linenums': True
        }
    }

    def test_no_pygments_linenums_custom_class(self):
        """Test with no Pygments and line numbers."""

        self.check_markdown(
            r'''
            Text

                import test
                test.test()

            Text
            ''',
            r'''
            <p>Text</p>
            <pre class="highlight"><code>import test
            test.test()</code></pre>
            <p>Text</p>
            ''',
            True
        )

    def test_no_pygments_linenums_custom_class_fences(self):
        """Test with no Pygments and line numbers in fences."""

        self.check_markdown(
            r'''
            ```python
            import test
            test.test()
            ```
            ''',
            r'''
            <pre class="highlight"><code class="language-python">import test
            test.test()</code></pre>
            ''',
            True
        )


class TestHighlightSpecial(util.MdCase):
    """Test highlight global special."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'linenums_style': 'pymdownx-inline',
            'linenums_special': 2
        }
    }

    def test_special(self):
        """Test global special mode."""

        self.check_markdown(
            r'''
            ```python linenums="1"
            import test
            test.test()
            ```
            ''',
            r'''
            <div class="highlight"><pre><span></span><code><span class="linenos" data-linenos="1 "></span><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="linenos special" data-linenos="2 "></span><span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )

    def test_special_override(self):
        """Test global special mode override."""

        self.check_markdown(
            r'''
            ```python linenums="1 1 1"
            import test
            test.test()
            ```
            ''',
            r'''
            <div class="highlight"><pre><span></span><code><span class="linenos special" data-linenos="1 "></span><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="linenos special" data-linenos="2 "></span><span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestDisabledLinenums(util.MdCase):
    """Test with line numbers globally disabled."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'linenums': False
        }
    }

    def test_global_disable(self):
        """Test with line numbers globally disabled."""

        self.check_markdown(
            r'''
            ```python linenums="1"
            import test
            test.test()
            ```
            ''',
            r'''
            <div class="highlight"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestDisabledLinenumsNoPygments(util.MdCase):
    """Test with line numbers globally disabled with no Pygments."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'linenums': False,
            'use_pygments': False
        }
    }

    def test_global_disable(self):
        """Test with line numbers globally disabled and no Pygments."""

        self.check_markdown(
            r'''
            ```python linenums="1"
            import test
            test.test()
            ```
            ''',
            r'''
            <p><code>python linenums="1"
            import test
            test.test()</code></p>
            ''',
            True
        )


class TestGlobalLinenums(util.MdCase):
    """Test global line number cases."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'linenums': True
        }
    }

    def test_global_line_numbers(self):
        """Test that global line numbers works."""

        self.check_markdown(
            r'''
            ```python
            import test
            test.test()
            ```
            ''',
            r'''
            <div class="highlight"><table class="highlighttable"><tr><td class="linenos"><div class="linenodiv"><pre><span></span><span class="normal">1</span>
            <span class="normal">2</span></pre></div></td><td class="code"><div><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div></td></tr></table></div>
            ''',  # noqa: E501
            True
        )

    def test_global_disabling_of_line_numbers(self):
        """Test that global line numbers can be disabled."""

        self.check_markdown(
            r'''
            ```{.python linenums="0"}
            import test
            test.test()
            ```
            ''',
            r'''
            <div class="highlight"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            <span class="n">test</span><span class="o">.</span><span class="n">test</span><span class="p">()</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestPygmentsLangClass(util.MdCase):
    """Test no Pygments with custom line number class."""

    extension = ['pymdownx.highlight', 'pymdownx.inlinehilite', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'pygments_lang_class': True
        }
    }

    def test_superfences(self):
        """Test language classes with SuperFences."""

        self.check_markdown(
            r'''
            ```python
            import test
            ```
            ''',
            r'''
            <div class="language-python highlight"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">test</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )

    def test_inlinehilite(self):
        """Test language classes with InlineHilite."""

        self.check_markdown(
            '''
            `#!python import test`
            ''',
            '''
            <p><code class="language-python highlight"><span class="kn">import</span><span class="w"> </span><span class="nn">test</span></code></p>
            ''',  # noqa: E501
            True
        )


class TestExtendedLang(util.MdCase):
    """Test extended language cases."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences', 'pymdownx.inlinehilite']
    extension_configs = {
        'pymdownx.highlight': {
            'extend_pygments_lang': [
                {'name': 'php-inline', 'lang': 'php', 'options': {'startinline': True}}
            ]
        }
    }

    def test_extended_lang_inlinehilite(self):
        """Test extended language in InlineHilite."""

        self.check_markdown(
            '''
            `#!php-inline $a = array("foo" => 0, "bar" => 1);`
            ''',
            '''
            <p><code class="highlight"><span class="nv">$a</span> <span class="o">=</span> <span class="k">array</span><span class="p">(</span><span class="s2">"foo"</span> <span class="o">=&gt;</span> <span class="mi">0</span><span class="p">,</span> <span class="s2">"bar"</span> <span class="o">=&gt;</span> <span class="mi">1</span><span class="p">);</span></code></p>
            ''',  # noqa: E501
            True
        )

    def test_extended_lang_superfences(self):
        """Test extended language in SuperFences."""

        self.check_markdown(
            '''
            ```php-inline
            $a = array("foo" => 0, "bar" => 1);
            ```
            ''',
            '''
            <div class="highlight"><pre><span></span><code><span class="nv">$a</span> <span class="o">=</span> <span class="k">array</span><span class="p">(</span><span class="s2">"foo"</span> <span class="o">=&gt;</span> <span class="mi">0</span><span class="p">,</span> <span class="s2">"bar"</span> <span class="o">=&gt;</span> <span class="mi">1</span><span class="p">);</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )

    def test_extended_lang_case(self):
        """Test extended language in SuperFences."""

        self.check_markdown(
            '''
            ```PHP-Inline
            $a = array("foo" => 0, "bar" => 1);
            ```
            ''',
            '''
            <div class="highlight"><pre><span></span><code><span class="nv">$a</span> <span class="o">=</span> <span class="k">array</span><span class="p">(</span><span class="s2">"foo"</span> <span class="o">=&gt;</span> <span class="mi">0</span><span class="p">,</span> <span class="s2">"bar"</span> <span class="o">=&gt;</span> <span class="mi">1</span><span class="p">);</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestDefaultLang(util.MdCase):
    """Test default block language cases."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences', 'pymdownx.inlinehilite']
    extension_configs = {
        'pymdownx.highlight': {
            'default_lang': 'python'
        }
    }

    def test_default_block(self):
        """Test that default language affects block, but not inline code."""

        self.check_markdown(
            '''
            `import code`

                import code

            ```
            import code
            ```
            ''',
            '''
            <p><code>import code</code></p>
            <div class="highlight"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">code</span>
            </code></pre></div>
            <div class="highlight"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">code</span>
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestDefaultLangInline(util.MdCase):
    """Test default inline language cases."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences', 'pymdownx.inlinehilite']
    extension_configs = {
        'pymdownx.inlinehilite': {
            'style_plain_text': 'python'
        }
    }

    def test_default_inline(self):
        """Test that default language affects block, but not inline code."""

        self.check_markdown(
            '''
            `import code`

                import code

            ```
            import code
            ```
            ''',
            '''
            <p><code class="highlight"><span class="kn">import</span><span class="w"> </span><span class="nn">code</span></code></p>
            <div class="highlight"><pre><span></span><code>import code
            </code></pre></div>
            <div class="highlight"><pre><span></span><code>import code
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestHighlightedQuotedAttributes(util.MdCase):
    """Preserve quoted fence attributes."""

    extension = ['attr_list', 'pymdownx.superfences', 'pymdownx.highlight']
    extension_configs = {
        'pymdownx.highlight': {
            'css_class': 'sample"custom',
        }
    }

    def test_quoted_attributes(self):
        """Escape literal quotes and preserve existing character references."""

        self.check_markdown(
            r'''
            ```text {.extra id='figure"part' data-json='{"x":1}' data-note='A &quot;B&quot; &amp; C'}
            x
            ```
            ''',
            r'''
            <div id="figure&quot;part" class="extra sample&quot;custom" data-json="{&quot;x&quot;:1}" data-note="A &quot;B&quot; &amp; C"><pre><span></span><code>x
            </code></pre></div>
            ''',  # noqa: E501
            True
        )


class TestUnhighlightedQuotedAttributes(util.MdCase):
    """Preserve quoted fence attributes."""

    extension = ['attr_list', 'pymdownx.superfences', 'pymdownx.highlight']
    extension_configs = {
        'pymdownx.highlight': {
            'use_pygments': False,
            'code_attr_on_pre': False,
            'css_class': 'sample"custom',
        }
    }

    def test_quoted_attributes(self):
        """Escape literal quotes and preserve existing character references."""

        self.check_markdown(
            r'''
            ```text {.extra id='figure"part' data-json='{"x":1}' data-note='A &quot;B&quot; &amp; C'}
            x
            ```
            ''',
            r'''
            <pre class="sample&quot;custom"><code id="figure&quot;part" class="language-text extra" data-json="{&quot;x&quot;:1}" data-note="A &quot;B&quot; &amp; C">x</code></pre>
            ''',  # noqa: E501
            True
        )


class TestUnhighlightedPreQuotedAttributes(util.MdCase):
    """Preserve quoted fence attributes."""

    extension = ['attr_list', 'pymdownx.superfences', 'pymdownx.highlight']
    extension_configs = {
        'pymdownx.highlight': {
            'use_pygments': False,
            'code_attr_on_pre': True,
            'css_class': 'sample"custom',
        }
    }

    def test_quoted_attributes(self):
        """Escape literal quotes and preserve existing character references."""

        self.check_markdown(
            r'''
            ```text {.extra id='figure"part' data-json='{"x":1}' data-note='A &quot;B&quot; &amp; C'}
            x
            ```
            ''',
            r'''
            <pre id="figure&quot;part" class="language-text sample&quot;custom extra" data-json="{&quot;x&quot;:1}" data-note="A &quot;B&quot; &amp; C"><code>x</code></pre>
            ''',  # noqa: E501
            True
        )


class TestIndentedLineOptions(util.MdCase):
    """Test that the line options apply to indented code blocks."""

    extension = ['pymdownx.highlight', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.highlight': {
            'linenums': True,
            'linenums_style': 'inline',
            'line_spans': '__span',
            'anchor_linenums': True
        }
    }

    def test_indented_and_fenced(self):
        """Indented blocks get the same spans and anchors as fenced blocks, with their own block number."""

        self.check_markdown(
            """
            ```text
            fenced
            ```

                indented
            """,
            """
            <div class="highlight"><pre><span></span><code><span id="__span-0-1"><a id="__codelineno-0-1" name="__codelineno-0-1"></a><a href="#__codelineno-0-1"><span class="linenos">1</span></a>fenced
            </span></code></pre></div>
            <div class="highlight"><pre><span></span><code><span id="__span-1-1"><a id="__codelineno-1-1" name="__codelineno-1-1"></a><a href="#__codelineno-1-1"><span class="linenos">1</span></a>indented
            </span></code></pre></div>
            """,  # noqa: E501
            True
        )


class TestIndentedFollowingText(util.MdCase):
    """Test text that directly follows an indented code block."""

    extension = ['pymdownx.highlight', 'pymdownx.details']

    def test_text_in_list(self):
        """Test that text after the code is kept when it is not wrapped in a paragraph."""

        self.check_markdown(
            """
            - ??? note "Title"
                    code
                text *after*
            """,
            """
            <ul>
            <li>
            <details class="note">
            <summary>Title</summary>
            <div class="highlight"><pre><span></span><code>code
            </code></pre></div>
            text <em>after</em></details>
            </li>
            </ul>
            """,
            True
        )


class TestHighlightedAnchorQuotedAttributes(util.MdCase):
    """Preserve quoted fence attributes."""

    extension = ['attr_list', 'pymdownx.superfences', 'pymdownx.highlight']
    extension_configs = {
        'pymdownx.highlight': {
            'css_class': 'sample"custom',
            'line_spans': 'row',
            'line_anchors': 'line',
            'linenums': True,
            'anchor_linenums': True,
        }
    }

    def test_quoted_attributes(self):
        """Escape literal quotes and preserve existing character references."""

        self.check_markdown(
            r'''
            ```text {.extra id='figure"part' data-json='{"x":1}' data-note='A &quot;B&quot; &amp; C'}
            x
            ```
            ''',
            r'''
            <div id="figure&quot;part" class="extra sample&quot;custom" data-json="{&quot;x&quot;:1}" data-note="A &quot;B&quot; &amp; C"><table class="sample&quot;customtable"><tr><td class="linenos"><div class="linenodiv"><pre><span></span><span class="normal"><a href="#line-figure&quot;part-1">1</a></span></pre></div></td><td class="code"><div><pre><span></span><code><span id="row-figure&quot;part-1"><a id="line-figure&quot;part-1" name="line-figure&quot;part-1"></a>x
            </span></code></pre></div></td></tr></table></div>
            ''',  # noqa: E501
            True
        )


class TestHighlightedAnchorCharacterReferences(util.MdCase):
    """Character references are not escaped twice by Pygments."""

    extension = ['attr_list', 'pymdownx.superfences', 'pymdownx.highlight']
    extension_configs = {
        'pymdownx.highlight': {
            'css_class': 'sample&quot;custom',
            'line_spans': 'row',
            'line_anchors': 'line',
            'linenums': True,
            'anchor_linenums': True,
        }
    }

    def test_character_references(self):
        """Preserve character references in the class and all generated IDs."""

        self.check_markdown(
            r'''
            ```text {.extra id='figure&quot;part&amp;more' data-json='{"x":1}' data-note='A &quot;B&quot; &amp; C'}
            x
            ```
            ''',
            r'''
            <div id="figure&quot;part&amp;more" class="extra sample&quot;custom" data-json="{&quot;x&quot;:1}" data-note="A &quot;B&quot; &amp; C"><table class="sample&quot;customtable"><tr><td class="linenos"><div class="linenodiv"><pre><span></span><span class="normal"><a href="#line-figure&quot;part&amp;more-1">1</a></span></pre></div></td><td class="code"><div><pre><span></span><code><span id="row-figure&quot;part&amp;more-1"><a id="line-figure&quot;part&amp;more-1" name="line-figure&quot;part&amp;more-1"></a>x
            </span></code></pre></div></td></tr></table></div>
            ''',  # noqa: E501
            True
        )


class TestPygmentsVersion(unittest.TestCase):
    """Test that an unsupported version of Pygments is never silently ignored."""

    CASES = (
        ('indented', '    code'),
        ('fence', '```python\ncode\n```'),
        ('nested fence', '> ```python\n> code\n> ```'),
        ('inline', '`#!python code`')
    )

    def convert(self, source, use_pygments):
        """Convert the source while pretending an old Pygments is installed."""

        with mock.patch('pymdownx.highlight.p_ver', (2, 19)):
            return markdown.markdown(
                source,
                extensions=['pymdownx.highlight', 'pymdownx.superfences', 'pymdownx.inlinehilite'],
                extension_configs={'pymdownx.highlight': {'use_pygments': use_pygments}}
            )

    def test_unsupported(self):
        """Test that an error is raised."""

        for name, source in self.CASES:
            with self.subTest(name=name), self.assertRaises(PygmentsVersionError):
                self.convert(source, True)

    def test_pygments_disabled(self):
        """Test that the version does not matter if Pygments is not used."""

        for name, source in self.CASES:
            with self.subTest(name=name):
                self.assertIn('code', self.convert(source, False))
