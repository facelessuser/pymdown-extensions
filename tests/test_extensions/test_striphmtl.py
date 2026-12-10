"""Test cases for StripHTML."""
from .. import util


class TestStripHTML(util.MdCase):
    """Test legacy stripping in HTML."""

    extension = ['pymdownx.striphtml']
    extension_configs = {}

    def test_multiple_inline(self):
        """Test multiple inline."""

        self.check_markdown(
            r'''
            Comments test:
            <!-- BEGIN INCLUDE -->

            - One
            - Two
            - Three
            <!-- END INCLUDE -->

            ## Paragraph

            <!-- BEGIN INCLUDE -->
            - One
            - Two
            - Three
            <!-- END INCLUDE -->
            Comments test end
            ''',
            r'''
            <p>Comments test:</p>
            <ul>
            <li>One</li>
            <li>Two</li>
            <li>Three</li>
            </ul>
            <h2>Paragraph</h2>
            <ul>
            <li>One</li>
            <li>Two</li>
            <li>Three</li>
            </ul>
            <p>Comments test end</p>
            ''',
            True
        )


class TestStripHTMLKeepComments(util.MdCase):
    """Test stripping with comments preserved."""

    extension = ['pymdownx.striphtml']
    extension_configs = {
        'pymdownx.striphtml': {
            'strip_comments': False
        }
    }

    def test_keep_comments(self):
        """Test that comments are kept and `on*` attributes are still stripped."""

        self.check_markdown(
            r'''
            <!-- comment -->

            <div onclick="alert()">text</div>
            ''',
            r'''
            <!-- comment -->

            <div>text</div>
            ''',
            True
        )


class TestStripHTMLCase(util.MdCase):
    """Test that tag and attribute names are matched case insensitively."""

    extension = ['pymdownx.striphtml']
    extension_configs = {
        'pymdownx.striphtml': {
            'strip_attributes': ['class']
        }
    }

    def test_attribute_case(self):
        """Test that attributes are stripped regardless of case."""

        self.check_markdown(
            r'''<a ONCLICK="x" CLASS="y" OnLoad="z" href="#">text</a>''',
            r'''<p><a href="#">text</a></p>'''
        )

    def test_script_case(self):
        """Test that attributes on an uppercase `script` tag are stripped and the closing tag may differ in case."""

        self.check_markdown(
            r'''<SCRIPT ONLOAD="x" SRC="a.js">var s = '<a ONCLICK="y">';</script>''',
            r'''<SCRIPT SRC="a.js">var s = '<a ONCLICK="y">';</script>'''
        )


class TestStripHTMLNothing(util.MdCase):
    """Test that nothing is stripped when everything is disabled."""

    extension = ['pymdownx.striphtml']
    extension_configs = {
        'pymdownx.striphtml': {
            'strip_comments': False,
            'strip_js_on_attributes': False,
            'strip_attributes': []
        }
    }

    def test_nothing_to_strip(self):
        """Test that comments and attributes are left alone."""

        self.check_markdown(
            r'''
            <!-- comment -->

            <div class="a" onclick="alert()">text</div>
            ''',
            r'''
            <!-- comment -->

            <div class="a" onclick="alert()">text</div>
            ''',
            True
        )


class TestStripHTMLRaw(util.MdCase):
    """Test stripping on raw HTML, including unclosed content that Markdown would normally escape."""

    extension = ['pymdownx.striphtml']
    extension_configs = {
        'pymdownx.striphtml': {
            'strip_attributes': ['class']
        }
    }

    def check_raw(self, html, expected):
        """Check the output of the post processor."""

        self.assertEqual(self.md.postprocessors['strip-html'].run(html), expected)

    def test_comment_whitespace(self):
        """Test that whitespace around a comment is stripped only when the comment is followed by a newline."""

        self.check_raw('<p>x</p>\n<!-- a -->\n<p>y</p>\n<!-- b -->  \n<p>z</p>', '<p>x</p>\n<p>y</p>\n<p>z</p>')
        self.check_raw('<p>x</p>\n<!-- a --><p>y</p>', '<p>x</p>\n<p>y</p>')
        self.check_raw('a  \n  <!-- a -->  \n<!-- b -->\n<p>c</p>', 'a\n<p>c</p>')

    def test_unclosed_comment(self):
        """Test that an unclosed comment is left alone and what follows is still processed."""

        self.check_raw(
            '<p>x</p>\n<!-- unclosed\n<p onclick="z" class="c">q</p>',
            '<p>x</p>\n<!-- unclosed\n<p>q</p>'
        )
        self.check_raw('<!-- a -->\n<!-- unclosed <p onclick="z">', '\n<!-- unclosed <p>')

    def test_unclosed_script(self):
        """Test that an unclosed `script` or `style` has its attributes stripped and what follows is still processed."""

        self.check_raw(
            '<script onload="y" class="c">unclosed\n<p onclick="z">q</p>',
            '<script>unclosed\n<p>q</p>'
        )
        self.check_raw(
            '<style class="a">x</style>\n<style class="a">unclosed\n<p class="z">q</p>',
            '<style>x</style>\n<style>unclosed\n<p>q</p>'
        )

    def test_script_content(self):
        """Test that the content of a closed `script` is left alone, including anything that looks like a tag."""

        self.check_raw(
            '<script onload="y">var s = "<a onclick=\'x\'>"; <!-- c --></script><p onclick="z">q</p>',
            '<script>var s = "<a onclick=\'x\'>"; <!-- c --></script><p>q</p>'
        )

    def test_attribute_separators(self):
        """Test that attributes are found when separated by `/` or by nothing after a quoted value, as browsers do."""

        self.check_raw('<img/onerror="x()" src="a.png">', '<img src="a.png">')
        self.check_raw('<img src="a.png"/onerror="x()">', '<img src="a.png">')
        self.check_raw('<img src="a.png"onerror="x()"class="c">', '<img src="a.png" >')
        self.check_raw('<svg/onload=x()>', '<svg>')
        self.check_raw('<img src=a.png onerror=x()/>', '<img src=a.png>')

    def test_attribute_names_and_values(self):
        """Test that names and unquoted values with characters other than word characters do not hide attributes."""

        self.check_raw('<img src=x"y onerror=x()>', '<img src=x"y>')
        self.check_raw('<button @click="go" onclick="x()">t</button>', '<button @click="go">t</button>')
        self.check_raw('<a href=/a?b=c&d=e onclick=x()>t</a>', '<a href=/a?b=c&d=e>t</a>')

    def test_attribute_in_value(self):
        """Test that text inside the value of another attribute is not treated as an attribute."""

        self.check_raw('<a title="a onclick=x() b" href="#">t</a>', '<a title="a onclick=x() b" href="#">t</a>')
        self.check_raw('<a title=\'a class="c" b\'>t</a>', '<a title=\'a class="c" b\'>t</a>')

    def test_stripped_attribute_keeps_others_apart(self):
        """Test that removing an attribute does not join what was before and after it."""

        self.check_raw('<a title="t"onclick="x()"href="#">t</a>', '<a title="t" href="#">t</a>')
        self.check_raw('<a x onclick="y"\n=z>t</a>', '<a x /\n=z>t</a>')

    def test_html_whitespace_only(self):
        """Test that only HTML white space separates attributes and values, and that a tag starts with a letter."""

        self.check_raw('<img src=x a=\x0b"z onerror=x() ">', '<img src=x a=\x0b"z ">')
        self.check_raw('<1 a="<img src=x onerror=x()>">', '<1 a="<img src=x>">')

    def test_script_end_tag_with_attributes(self):
        """Test that an end tag with attributes or a slash still ends the content of a `script`."""

        self.check_raw('<script></script x><img src=x onerror=x()>', '<script></script x><img src=x>')
        self.check_raw('<style></style/><img src=x onerror=x()>', '<style></style/><img src=x>')

    def test_tag_name_ascii_case(self):
        """Test that only ASCII letters are matched case insensitively in `script` and `style`."""

        self.check_raw('<SCRIPT onload="x">"<a onclick=\'y\'>"</Script>', '<SCRIPT>"<a onclick=\'y\'>"</Script>')
        self.check_raw('<\u017fcript><img src=x onerror=x()></script>', '<\u017fcript><img src=x></script>')
        # Not a tag as it doesn't start with an ASCII letter, so it is just text
        self.check_raw('<\u017ftyle onclick="x">a</style>', '<\u017ftyle onclick="x">a</style>')

    def test_end_tag_attributes(self):
        """Test that a quoted value in an end tag does not hide the tags that follow it."""

        self.check_raw(
            '</b a="><a x="><img src=x onerror=x()>">',
            '</b a="><a x="><img src=x>">'
        )
        self.check_raw(
            '<script></script a="><a x="><img src=x onerror=x()>">',
            '<script></script a="><a x="><img src=x>">'
        )

    def test_linear_time(self):
        """Test inputs that used to take, or could take, quadratic time."""

        self.check_raw('<div' + ' ' * 50000 + 'id="x">a</div>', '<div' + ' ' * 50000 + 'id="x">a</div>')
        self.check_raw('<script>' + '</script ' * 20000, '<script>' + '</script ' * 20000)
        self.check_raw('<a' + ' ' * 50000 + 'onclick="x">', '<a>')


class TestStripHTMLValueless(util.MdCase):
    """Test stripping attributes that have no value."""

    extension = ['pymdownx.striphtml']
    extension_configs = {'pymdownx.striphtml': {'strip_attributes': ['open']}}

    def test_valueless_attribute(self):
        """Test that an attribute in `strip_attributes` is stripped when it has no value."""

        self.assertEqual(
            self.md.postprocessors['strip-html'].run('<details open><summary>s</summary></details>'),
            '<details><summary>s</summary></details>'
        )
