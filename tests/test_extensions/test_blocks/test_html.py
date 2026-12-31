"""Test cases for Blocks (HTML)."""
from ... import util


class TestBlocksHTML(util.MdCase):
    """Test Blocks HTML cases."""

    extension = ['pymdownx.blocks.html', 'md_in_html']
    extension_configs = {
        'pymdownx.blocks.html': {
            'custom': [
                {'tag': 'custom', 'mode': 'block'}
            ]
        }
    }


    def test_css_escapes(self):
        """Test that CSS escapes in the selector are resolved."""

        self.check_markdown(
            R'''
            /// html | div#a\.b.md\:flex[title="say \"hi\""][data-x=a\:b][data-y="\41 B"]
            content
            ///
            ''',
            R'''
            <div class="md:flex" data-x="a:b" data-y="AB" id="a.b" title="say &quot;hi&quot;">
            <p>content</p>
            </div>
            ''',
            True
        )

    def test_css_escaped_attribute_name_with_markup(self):
        """Test that an escaped attribute name that would break the tag is rejected."""

        for name in (R'a\3e b', R'a\3c b', R'a\20 b', R'a\3d b', R'a\2f b', R'a\22 b'):
            with self.subTest(name=name):
                self.check_markdown(
                    f'/// html | div[{name}="1"]\ncontent\n///',
                    f'<p>/// html | div[{name}="1"]\ncontent\n///</p>'
                )

    def test_css_escaped_tag(self):
        """Test that CSS escapes in the tag name are resolved."""

        self.check_markdown(
            R'''
            /// html | my\:tag
            content
            ///

            /// html | \64 iv
            content
            ///
            ''',
            R'''
            <my:tag>content</my:tag><div>
            <p>content</p>
            </div>
            ''',
            True
        )

    def test_css_escaped_tag_with_markup(self):
        """Test that an escaped tag name that would break the tag is rejected."""

        # A rejected block is a normal paragraph, so Markdown handles the backslash escapes it knows
        for tag, text in (
            (R'div\ onclick\=x', R'div\ onclick\=x'),
            (R'div\>x', 'div&gt;x'),
            (R'\!--', '!--'),
            (R'\?x', R'\?x'),
            (R'\/div', '/div')
        ):
            with self.subTest(tag=tag):
                self.check_markdown(
                    f'/// html | {tag}\ncontent\n///',
                    f'<p>/// html | {text}\ncontent\n///</p>'
                )

    def test_tag_must_start_with_letter(self):
        """Test that a tag name that does not start with an ASCII letter is rejected, escaped or not."""

        for tag in ('_x', '--x', '\xe9x', R'\31 x', R'\26 x', R'\0 x'):
            with self.subTest(tag=tag):
                self.check_markdown(
                    f'/// html | {tag}\ncontent\n///',
                    f'<p>/// html | {tag}\ncontent\n///</p>'
                )

    def test_names_only_lower_ascii(self):
        """Test that only ASCII letters are lowered in tag and attribute names, as HTML does, escaped or not."""

        for selector, start, end in (
            ('DIV[TITLE="X"]', '<div title="X">', '</div>'),
            (R'\44 IV[\54 ITLE="X"]', '<div title="X">', '</div>'),
            ('div[\xc9="x"][\xe9="y"]', '<div \xc9="x" \xe9="y">', '</div>'),
            (R'div[\c9 ="x"][\212a="y"][K="z"]', '<div k="z" \xc9="x" \u212a="y">', '</div>')
        ):
            with self.subTest(selector=selector):
                self.check_markdown(
                    f'/// html | {selector}\ncontent\n///',
                    f'{start}\n<p>content</p>\n{end}'
                )

        self.check_markdown('/// html | X-\xc9\ncontent\n///', '<x-\xc9>content</x-\xc9>')

    def test_css_escaped_placeholder(self):
        """Test that escapes cannot create Python Markdown's internal placeholders."""

        self.check_markdown(
            R'''
            <div class="z">"hi"</div>

            /// html | div[title="\2 wzxhzdk:0\3 "][data-x="\2 34\3 "]
            content
            ///
            ''',
            '''
            <div class="z">"hi"</div>

            <div data-x="\ufffd34\ufffd" title="\ufffdwzxhzdk:0\ufffd">
            <p>content</p>
            </div>
            ''',
            True
        )

    def test_css_escaped_invalid_code_points(self):
        """Test that escapes that are not valid code points are replaced."""

        self.check_markdown(
            R'''
            /// html | div[title="\0 \d800 \110000 "]
            content
            ///
            ''',
            '''
            <div title="\ufffd\ufffd\ufffd">
            <p>content</p>
            </div>
            ''',
            True
        )

    def test_raw_empty_block(self):
        """Test that raw empty blocks are handled properly."""

        self.check_markdown(
            R'''
            /// html | pre
            ///
            ''',
            R'''
            <pre></pre>
            ''',
            True
        )


    def test_bad_tag(self):
        """Test bad HTML tag."""

        self.check_markdown(
            R'''
            /// html | 3tag
            Some *content*
            ///
            ''',
            R'''
            <p>/// html | 3tag
            Some <em>content</em>
            ///</p>
            ''',
            True
        )

    def test_required_tag(self):
        """Test that tab is not processed if tag is omitted."""

        self.check_markdown(
            R'''
            /// html
            Some *content*
            ///
            ''',
            r'''
            <p>/// html
            Some <em>content</em>
            ///</p>
            ''',
            True
        )

    def test_html_block(self):
        """Test HTML block element."""

        self.check_markdown(
            R'''
            /// html | div
            Some *content*

            And more `content`.
            ///
            ''',
            r'''
            <div>
            <p>Some <em>content</em></p>
            <p>And more <code>content</code>.</p>
            </div>
            ''',
            True
        )

    def test_html_span(self):
        """Test HTML with span element."""

        self.check_markdown(
            R'''
            /// html | span
            Will be parsed as inline *content*

            And more `content`.
            ///
            ''',
            r'''
            <span>Will be parsed as inline <em>content</em>

            And more <code>content</code>.</span>
            ''',
            True
        )

    def test_html_raw_element(self):
        """Test HTML raw element."""

        self.check_markdown(
            R'''
            /// html | pre
            Some *content*

            And more `content`.
            ///
            ''',
            r'''
            <pre>Some *content*

            And more `content`.</pre>
            ''',
            True
        )

    def test_html_forced_raw_element(self):
        """Test HTML force raw element."""

        self.check_markdown(
            R'''
            /// html | div
                markdown: raw

            Some *content*

            And more `content`.
            ///
            ''',
            r'''
            <div>Some *content*

            And more `content`.</div>
            ''',
            True
        )

    def test_html_force_span(self):
        """Test HTML with force span element."""

        self.check_markdown(
            R'''
            /// html | div
                markdown: inline

            Will be parsed as inline *content*

            And more `content`.
            ///
            ''',
            r'''
            <div>Will be parsed as inline <em>content</em>

            And more <code>content</code>.</div>
            ''',
            True
        )

    def test_html_force_block(self):
        """Test HTML force block element."""

        self.check_markdown(
            R'''
            /// html | span
                markdown: block

            Some *content*

            And more `content`.
            ///
            ''',
            r'''
            <span><p>Some <em>content</em></p><p>And more <code>content</code>.</p></span>
            ''',
            True
        )

    def test_attributes(self):
        """Test attributes."""

        self.check_markdown(
            R'''
            /// html | div.some.classes#an-id[name1 name2=value name3="string value"]
            Some *content*

            And more `content`.
            ///
            ''',
            r'''
            <div class="classes some" id="an-id" name1="name1" name2="value" name3="string value">
            <p>Some <em>content</em></p>
            <p>And more <code>content</code>.</p>
            </div>
            ''',
            True
        )

    def test_bad_attributes(self):
        """Test no attributes."""

        self.check_markdown(
            R'''
            /// html | div.+
            content
            ///
            ''',
            '''
            <p>/// html | div.+
            content
            ///</p>
            ''',
            True
        )

    def test_multiple_ids(self):
        """Reject multiple IDs regardless of which selector syntax supplies them."""

        for selector in ('#one[id=two]', '[id=one]#two', '[id=one ID=two]', R'[id=one][\69 d=two]'):
            with self.subTest(selector=selector):
                text = f'/// html | div{selector}\ncontent\n///'
                self.check_markdown(text, f'<p>{text}</p>')

    def test_id_attribute(self):
        """Allow one ID alongside shorthand and attribute classes."""

        self.check_markdown(
            '/// html | div.a[ID=one class=b]\ncontent\n///',
            '<div class="a b" id="one">\n<p>content</p>\n</div>'
        )

    def test_multi_class(self):
        """Test multiple classes."""

        self.check_markdown(
            R'''
            /// html | div.a.b[class=c]
            content
            ///
            ''',
            '''
            <div class="a b c">
            <p>content</p>
            </div>
            ''',
            True
        )

    def test_multi_class2(self):
        """Test multiple classes."""

        self.check_markdown(
            R'''
            /// html | div[class="a b"].c
            content
            ///
            ''',
            '''
            <div class="a b c">
            <p>content</p>
            </div>
            ''',
            True
        )

    def test_inline_and_md_in_html(self):
        """Test inline format and HTML content."""

        self.check_markdown(
            R'''
            /// html | div
                markdown: inline

            <div markdown="block">
            **content**
            </div>

            **content**
            ///
            ''',
            '''
            <div><div markdown="block">
            **content**
            </div>

            <strong>content</strong></div>
            ''',
            True
        )

    def test_raw_and_md_in_html(self):
        """Test raw format and HTML content."""

        self.check_markdown(
            R'''
            /// html | div
                markdown: raw

                <div>
                **content**
                </div>

                this is <span>raw</span> **content**
            ///
            ''',
            '''
            <div>&lt;div&gt;
            **content**
            &lt;/div&gt;

            this is &lt;span&gt;raw&lt;/span&gt; **content**</div>
            ''',
            True
        )

    def test_html_and_html(self):
        """Test HTML mode format with HTML code."""

        self.check_markdown(
            R'''
            /// html | div
                markdown: html

                <div>
                **content**
                </div>

                this is <span>raw</span> **content**
            ///
            ''',
            '''
            <div><div>
            **content**
            </div>

            this is <span>raw</span> **content**</div>
            ''',
            True
        )

    def test_html_and_script(self):
        """Test inline format with script."""

        self.check_markdown(
            R'''
            /// html | script

                const el = document.querySelector('div');
                el.innerHTML = '<span>test</span>
            ///
            ''',
            '''
            <script>const el = document.querySelector('div');
            el.innerHTML = '<span>test</span></script>
            ''',
            True
        )

    def test_custom(self):
        """Test custom block handling."""

        self.check_markdown(
            R'''
            /// html | custom
            - a
            - b
            ///
            ''',
            '''
            <custom><ul><li>a</li><li>b</li></ul></custom>
            ''',
            True
        )

    def test_custom_override(self):
        """Test custom block handling but mode is overridden."""

        self.check_markdown(
            R'''
            /// html | custom
                markdown: inline

            - a
            - b
            ///
            ''',
            '''
            <custom>- a
            - b</custom>
            ''',
            True
        )
