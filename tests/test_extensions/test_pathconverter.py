"""Test cases for PathConverter."""
from .. import util
import itertools
import os
import re
import unittest
from html import escape, unescape
from urllib.parse import urljoin
import markdown

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)


def convert(link, base_path, relative_path=None):
    """Convert the link and return the new one. The link is made absolute if there is no relative path."""

    md = markdown.Markdown(
        extensions=['pymdownx.pathconverter'],
        extension_configs={
            'pymdownx.pathconverter': {
                'base_path': base_path,
                'relative_path': relative_path or '',
                'absolute': relative_path is None
            }
        }
    )
    result = md.postprocessors['path-converter'].run(f'<a href="{escape(link)}">')
    return unescape(re.fullmatch(r'<a href="(.*?)">', result).group(1))


class TestSameTarget(unittest.TestCase):
    """Test that a converted link always points to what the original link pointed to."""

    DIRS = ('/', '/site', '/site/guide', '/site/guide/page', '/other')
    SEGMENTS = ('..', '.', 'site', 'guide', 'page')
    ENDS = ('', '/', '?a=1#b', '/?a=1#b')

    @staticmethod
    def resolve(directory, link):
        """Resolve the link like a browser would for a page in the given directory."""

        return urljoin('http://localhost' + directory.rstrip('/') + '/', link)

    def test_same_target(self):
        """Test all combinations of locations and links."""

        links = [
            '/'.join(segments) + end
            for count in range(1, 4)
            for segments in itertools.product(self.SEGMENTS, repeat=count)
            for end in self.ENDS
        ]

        for base_path, relative_path in itertools.product(self.DIRS, (None, *self.DIRS)):
            with self.subTest(base_path=base_path, relative_path=relative_path):
                failed = []
                for link in links:
                    result = convert(link, base_path, relative_path)
                    if self.resolve(relative_path or '/', result) != self.resolve(base_path, link):
                        failed.append((link, result))
                self.assertEqual(failed[:10], [])


class TestRepeatedSlashes(unittest.TestCase):
    """Test that repeated slashes are treated as one, as in a file path. Browsers would keep them."""

    def test_repeated_slashes(self):
        """Test repeated slashes in the path."""

        for link, expected in (
            ('a//b.html', 'a/b.html'),
            ('a///b//', 'a/b/'),
            ('a//../b.html', 'b.html'),
            ('.//b.html', 'b.html'),
            ('a//b.html?c//d#e//f', 'a/b.html?c//d#e//f')
        ):
            with self.subTest(link=link):
                self.assertEqual(convert(link, '/site/guide'), '/site/guide/' + expected)
                self.assertEqual(convert(link, '/site/guide', '/site'), 'guide/' + expected)


class TestRelative(util.MdCase):
    """Test relative paths."""

    extension = ["pymdownx.pathconverter"]
    extension_configs = {
        "pymdownx.pathconverter": {
            "base_path": CURRENT_DIR,
            "relative_path": PARENT_DIR
        }
    }

    def test_link_to_output_path(self):
        """Keep a final segment that matches the output directory unless it has a trailing slash."""

        self.check_markdown(
            '[page](../../tests?lang=en#intro)',
            '<p><a href="../tests?lang=en#intro">page</a></p>'
        )
        self.check_markdown(
            '[directory](../../tests/)',
            '<p><a href="./">directory</a></p>'
        )

    def test_link_to_output_parent(self):
        """Keep a final segment that matches a parent of the output directory unless it has a trailing slash."""

        self.assertEqual(convert('../site#intro', '/site', '/site/guide'), '../../site#intro')
        self.assertEqual(convert('../site/#intro', '/site', '/site/guide'), '../#intro')

    def test_directory_link(self):
        """Keep the directory slash before a query and fragment."""

        self.check_markdown(
            '[guide](guide/?lang=en#intro)',
            '<p><a href="test_extensions/guide/?lang=en#intro">guide</a></p>'
        )
        self.check_markdown(
            '[guide](guide/.?lang=en#intro)',
            '<p><a href="test_extensions/guide/?lang=en#intro">guide</a></p>'
        )
        self.check_markdown(
            '[guide](guide/%2e?lang=en#intro)',
            '<p><a href="test_extensions/guide/?lang=en#intro">guide</a></p>'
        )

    def test_ambiguous_ampersand(self):
        """Parameters that start with the name of a character reference are not changed."""

        self.check_markdown(
            '<a href="page.html?a=1&region=us&copy=2">link</a>',
            '<p><a href="test_extensions/page.html?a=1&amp;region=us&amp;copy=2">link</a></p>'
        )

    def test_encoded_network_path(self):
        """Links starting with `//` are not converted, even if the slashes are character references."""

        for start in ('//', '&#47;/', '/&#x2f;', '&#47;&#47;'):
            with self.subTest(start=start):
                link = f'<a href="{start}example.com?a=1">link</a>'
                self.check_markdown(link, f'<p>{link}</p>')

    def test_empty_query_fragment(self):
        """Empty queries and fragments, and any semicolons, are kept."""

        for end in ('?', '#', '?#', '?#part', '?x#', ';', ';?x#part', ';v=1', '?x=;', '#;'):
            with self.subTest(end=end):
                self.check_markdown(
                    f'[link](page.html{end})',
                    f'<p><a href="test_extensions/page.html{end}">link</a></p>'
                )

    def test_link_not_reencoded(self):
        """Only what is not allowed in a URL is encoded, and what is already encoded is kept."""

        for link, expected in (
            ('a%2Fb.html', 'a%2Fb.html'),
            ('a%2f..%2fb.html', 'a%2f..%2fb.html'),
            ('a%3Bb.html', 'a%3Bb.html'),
            ('a;b/c.html', 'a;b/c.html'),
            ('user@a+b=c,d.html', 'user@a+b=c,d.html'),
            ('sp ace.html', 'sp%20ace.html'),
            ('\u00e9.html', '%C3%A9.html'),
            ('%E9.html', '%E9.html'),
            ('100%.html', '100%25.html')
        ):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    f'<p><a href="test_extensions/{expected}">link</a></p>'
                )

    def test_dot_segment_semicolon(self):
        """A dot segment followed by a semicolon is just a normal name."""

        for link in ('..;', '..;v=1', '.;?x', 'a/..;v=1'):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    f'<p><a href="test_extensions/{link}">link</a></p>'
                )

    def test_encoded_dot_segment(self):
        """Encoded dot segments are resolved."""

        self.check_markdown(
            '<a href="%2E%2e/a/.%2e/page.html">link</a>',
            '<p><a href="page.html">link</a></p>'
        )

    def test_surrounding_whitespace(self):
        """White space around a link is ignored."""

        for link in (' page.html', 'page.html ', ' page.html  '):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    '<p><a href="test_extensions/page.html">link</a></p>'
                )

    def test_colon_in_first_segment(self):
        """A colon in the first segment must not look like a scheme."""

        self.check_markdown(
            '<a href="../a:b.html">link</a>',
            '<p><a href="./a:b.html">link</a></p>'
        )

    def test_html_entities(self):
        """Preserve literal entity references in the query and fragment."""

        self.check_markdown(
            '<a href="page.html?x=&amp;copy;#part&amp;copy;">link</a>',
            '<p><a href="test_extensions/page.html?x=&amp;copy;#part&amp;copy;">link</a></p>'
        )

    def test_in_script(self):
        """Test that we do not parse image in script."""

        self.check_markdown(
            r'''
            <script>
            var str = '<img alt="picture" src="../test_extensions/_assets/bg.png" />'
            </script>
            ''',
            r'''
            <script>
            var str = '<img alt="picture" src="../test_extensions/_assets/bg.png" />'
            </script>
            ''',
            True
        )

    def test_comment(self):
        """Test comment."""

        self.check_markdown(
            r'<!-- ![picture](../test_extensions/_assets/bg.png) -->',
            r'<!-- ![picture](../test_extensions/_assets/bg.png) -->'
        )

    def test_script_src(self):
        """Test that the `src` of a `script` tag is converted, but its content is not."""

        self.check_markdown(
            r'''<script src="../test_extensions/_assets/bg.js" async>
var str = '<img alt="picture" src="../test_extensions/_assets/bg.png" />'
</script> <img alt="picture" src="../test_extensions/_assets/bg.png">''',
            r'''<script src="test_extensions/_assets/bg.js" async>
var str = '<img alt="picture" src="../test_extensions/_assets/bg.png" />'
</script>
<p><img alt="picture" src="test_extensions/_assets/bg.png"></p>'''
        )

    def test_script_src_unclosed(self):
        """Test that the `src` of an unclosed `script` tag is converted."""

        self.check_markdown(
            '<script src="../test_extensions/_assets/bg.js">',
            '<script src="test_extensions/_assets/bg.js">'
        )

    def test_script_self_closed(self):
        """Test that a self closed `script` tag is respected, so what follows is parsed as normal."""

        self.check_markdown(
            '''<script src="../test_extensions/_assets/bg.js" /> <img src="../test_extensions/_assets/bg.png">''',
            '''<script src="test_extensions/_assets/bg.js" />
<p><img src="test_extensions/_assets/bg.png"></p>'''
        )

    def test_attribute_value_looks_like_src(self):
        """Test that something that looks like `src` inside another attribute's value is not converted."""

        self.check_markdown(
            r'''<img alt=' src="../test_extensions/_assets/bg.png"' src="../test_extensions/_assets/bg.png">''',
            r'''<p><img alt=' src="../test_extensions/_assets/bg.png"' src="test_extensions/_assets/bg.png"></p>'''
        )

    def test_uppercase_tags(self):
        """Test that tag and attribute names are matched case insensitively."""

        self.check_markdown(
            '''<IMG SRC="../test_extensions/_assets/bg.png"> <A HREF="../test_extensions/_assets/bg.png">x</A>''',
            '''<p><IMG SRC="test_extensions/_assets/bg.png"> <A HREF="test_extensions/_assets/bg.png">x</A></p>'''
        )

    def test_uppercase_script(self):
        """Test that the content of an uppercase `script` is avoided, and the closing tag may differ in case."""

        self.check_markdown(
            '''<SCRIPT SRC="../test_extensions/_assets/bg.js">var s = '<img src="../x/bg.png">'</script>''',
            '''<SCRIPT SRC="test_extensions/_assets/bg.js">var s = '<img src="../x/bg.png">'</script>'''
        )

    def test_tag_name_prefix(self):
        """Test that a tag that merely starts with `script` is not treated as a `script`."""

        self.check_markdown(
            '''<scripty><img src="../test_extensions/_assets/bg.png"></scripty>''',
            '''<p><scripty><img src="test_extensions/_assets/bg.png"></scripty></p>'''
        )

    def test_unclosed_script(self):
        """Test that an unclosed `script` or `style` is treated as running to the end, as browsers do."""

        for tag in ('script', 'style'):
            html = '<span><{}>a</span> <img alt="picture" src="../test_extensions/_assets/bg.png">'.format(tag)
            self.check_markdown(html, '<p>{}</p>'.format(html))

    def test_unclosed_comment(self):
        """Test that an unclosed comment is treated as running to the end, as browsers do."""

        html = '<!-- unclosed <img alt="picture" src="../test_extensions/_assets/bg.png">'
        self.assertEqual(self.md.postprocessors['path-converter'].run(html), html)

    def test_whitespace_before_comment(self):
        """Test that comments preceded by whitespace are still avoided."""

        html = '<p>x</p>\n  \n<!-- <img alt="picture" src="../test_extensions/_assets/bg.png"> -->  \n<p>y</p>'
        self.assertEqual(self.md.postprocessors['path-converter'].run(html), html)

    def test_relative_path(self):
        """Test relative path."""

        self.check_markdown(
            r'![picture](../test_extensions/_assets/bg.png)',
            r'<p><img alt="picture" src="test_extensions/_assets/bg.png" /></p>'
        )

    def test_unquoted_attribute(self):
        """Test that a tag with an unquoted attribute value is still converted."""

        self.check_markdown(
            r'<img alt="picture" src="../test_extensions/_assets/bg.png" width=100>',
            r'<p><img alt="picture" src="test_extensions/_assets/bg.png" width=100></p>'
        )

    def test_unquoted_src_href(self):
        """Test that unquoted `src` and `href` values are still converted."""

        self.check_markdown(
            r'<img src=../test_extensions/_assets/bg.png>',
            r'<p><img src="test_extensions/_assets/bg.png"></p>'
        )

        self.check_markdown(
            r'<img src=../test_extensions/_assets/bg.png alt=x>',
            r'<p><img src="test_extensions/_assets/bg.png" alt=x></p>'
        )

        self.check_markdown(
            r'<a href=../test_extensions/page.html>page</a>',
            r'<p><a href="test_extensions/page.html">page</a></p>'
        )

    def test_browser_attributes(self):
        """Test that attributes are read the way browsers do."""

        run = self.md.postprocessors['path-converter'].run
        for before, after in (
            ('<a @click="x" href="{}p.html">', '<a @click="x" href="{}p.html">'),
            ('<a x.y=1 [z] href={}p.html>', '<a x.y=1 [z] href="{}p.html">'),
            ('<a / href="{}p.html">', '<a / href="{}p.html">'),
            ('<a/href="{}p.html"/title="x">', '<a/href="{}p.html"/title="x">'),
            ('<a title="x"href="{}p.html">', '<a title="x"href="{}p.html">'),
            ('<a href="{}p.html" / >', '<a href="{}p.html" / >'),
            ('<a href={}p.html?a=1&b=2>', '<a href="{}p.html?a=1&amp;b=2">'),
            ('<a title=`x` href="{}p.html">', '<a title=`x` href="{}p.html">'),
            ('<script @x src="{}p.js">"<a href=\'p\'>"</script>', '<script @x src="{}p.js">"<a href=\'p\'>"</script>')
        ):
            with self.subTest(html=before):
                self.assertEqual(run(before.format('../test_extensions/')), after.format('test_extensions/'))

    def test_browser_attributes_not_links(self):
        """Test that what browsers do not read as a link is not converted."""

        run = self.md.postprocessors['path-converter'].run
        for html in (
            '<a title=x/href="p.html">',
            '<a data-href="p.html" @href="p.html">',
            '<a href>',
            '<a href=>',
            '<a href = >',
            '<a href="">',
            '<a href="p.html>',
            "<a href='>",
            '<a href="p.html"'
        ):
            with self.subTest(html=html):
                self.assertEqual(run(html), html)

    def test_file_win_file_path_root(self):
        """Test windows file:// path with root slash."""

        self.check_markdown(
            r'[file link windows abs](file:///c:/path/file.html)',
            r'<p><a href="file:///c:/path/file.html">file link windows abs</a></p>'
        )

    def test_win_file_path(self):
        """Test windows file:// path."""

        self.check_markdown(
            r'[file link windows abs2](file://c:/path/file.html)',
            r'<p><a href="file://c:/path/file.html">file link windows abs2</a></p>'
        )

    def test_file_root(self):
        """Test Linux/Unix style root file:// path."""

        self.check_markdown(
            r'[file link abs](file:///path/file.html)',
            r'<p><a href="file:///path/file.html">file link abs</a></p>'
        )

    def test_root(self):
        """Test /root path."""

        self.check_markdown(
            r'[absolute](/absolute)',
            r'<p><a href="/absolute">absolute</a></p>'
        )

    def test_url(self):
        """Test normal URL."""

        self.check_markdown(
            r'[link](http://www.google.com)',
            r'<p><a href="http://www.google.com">link</a></p>'
        )

    def test_fragment(self):
        """Test HTML fragment."""

        self.check_markdown(
            r'[fragment](#fragment)',
            r'<p><a href="#fragment">fragment</a></p>'
        )

    def test_windows(self):
        """Test Windows file path."""

        self.check_markdown(
            r'[windows path abs](c:/path/file.html)',
            r'<p><a href="c:/path/file.html">windows path abs</a></p>'
        )

    def test_network_path(self):
        """Test network path."""

        self.check_markdown(
            r'[windows network path](//network/path/file.html)',
            r'<p><a href="//network/path/file.html">windows network path</a></p>'
        )

    def test_strange_url(self):
        """Test strange URL."""

        self.check_markdown(
            r'[strange link](strange://odd/link/file.html)',
            r'<p><a href="strange://odd/link/file.html">strange link</a></p>'
        )

    def test_strange_url2(self):
        """Test additional strange URL."""

        self.check_markdown(
            r'[strange link 2](strange://www.odd.com/link/file.html)',
            r'<p><a href="strange://www.odd.com/link/file.html">strange link 2</a></p>'
        )

    def test_scheme_without_netloc(self):
        """Test URLs with a scheme but no network location."""

        self.check_markdown(
            r'[magnet](magnet:?xt=urn:btih:abc) [sms](sms:+123) [xmpp](xmpp:me@example.org)',
            r'<p><a href="magnet:?xt=urn:btih:abc">magnet</a> <a href="sms:+123">sms</a> '
            r'<a href="xmpp:me@example.org">xmpp</a></p>'
        )

    def test_mail(self):
        """Test mail link."""

        self.check_markdown(
            r'<mail@mail.com>',
            r'<p><a href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;&#109;&#97;&#105;&#108;&#64;&#109;&#97;&#105;&#108;'
            r'&#46;&#99;&#111;&#109;">&#109;&#97;&#105;&#108;&#64;&#109;&#97;&#105;&#108;&#46;&#99;&#111;&#109;</a></p>'
        )


class TestAbsolute(util.MdCase):
    """Test absolute paths."""

    extension = ["pymdownx.pathconverter"]
    extension_configs = {
        "pymdownx.pathconverter": {
            "base_path": "/Some/fake/path",
            "absolute": True
        }
    }

    def test_directory_link(self):
        """Keep the directory slash before a query and fragment."""

        self.check_markdown(
            '[guide](guide/?lang=en#intro)',
            '<p><a href="/Some/fake/path/guide/?lang=en#intro">guide</a></p>'
        )
        self.check_markdown(
            '[guide](..?lang=en#intro)',
            '<p><a href="/Some/fake/?lang=en#intro">guide</a></p>'
        )
        self.check_markdown(
            '[guide](%2e%2e?lang=en#intro)',
            '<p><a href="/Some/fake/?lang=en#intro">guide</a></p>'
        )

    def test_ambiguous_ampersand(self):
        """Parameters that start with the name of a character reference are not changed."""

        self.check_markdown(
            '<a href="page.html?a=1&region=us&copy=2">link</a>',
            '<p><a href="/Some/fake/path/page.html?a=1&amp;region=us&amp;copy=2">link</a></p>'
        )

    def test_empty_query_fragment(self):
        """Empty queries and fragments, and any semicolons, are kept."""

        for end in ('?', '#', '?#', '?#part', '?x#', ';', ';?x#part', ';v=1', '?x=;', '#;'):
            with self.subTest(end=end):
                self.check_markdown(
                    f'[link](page.html{end})',
                    f'<p><a href="/Some/fake/path/page.html{end}">link</a></p>'
                )

    def test_link_not_reencoded(self):
        """Only what is not allowed in a URL is encoded, and what is already encoded is kept."""

        for link, expected in (
            ('a%2Fb.html', 'a%2Fb.html'),
            ('a%2f..%2fb.html', 'a%2f..%2fb.html'),
            ('a%3Bb.html', 'a%3Bb.html'),
            ('a;b/c.html', 'a;b/c.html'),
            ('user@a+b=c,d.html', 'user@a+b=c,d.html'),
            ('sp ace.html', 'sp%20ace.html'),
            ('\u00e9.html', '%C3%A9.html'),
            ('%E9.html', '%E9.html'),
            ('100%.html', '100%25.html')
        ):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    f'<p><a href="/Some/fake/path/{expected}">link</a></p>'
                )

    def test_dot_segment_semicolon(self):
        """A dot segment followed by a semicolon is just a normal name."""

        for link in ('..;', '..;v=1', '.;?x', 'a/..;v=1'):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    f'<p><a href="/Some/fake/path/{link}">link</a></p>'
                )

    def test_encoded_dot_segment(self):
        """Encoded dot segments are resolved."""

        self.check_markdown(
            '<a href="%2E%2e/a/.%2e/page.html">link</a>',
            '<p><a href="/Some/fake/page.html">link</a></p>'
        )

    def test_surrounding_whitespace(self):
        """White space around a link is ignored."""

        for link in (' page.html', 'page.html ', ' page.html  '):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    '<p><a href="/Some/fake/path/page.html">link</a></p>'
                )

    def test_html_entities(self):
        """Preserve literal entity references in the query and fragment."""

        self.check_markdown(
            '<a href="page.html?x=&amp;copy;#part&amp;copy;">link</a>',
            '<p><a href="/Some/fake/path/page.html?x=&amp;copy;#part&amp;copy;">link</a></p>'
        )

    def test_in_script(self):
        """Test that we do not parse image in script."""

        self.check_markdown(
            r'''
            <script>
            var str = '<img alt="picture" src="../test_extensions/_assets/bg.png" />'
            </script>
            ''',
            r'''
            <script>
            var str = '<img alt="picture" src="../test_extensions/_assets/bg.png" />'
            </script>
            ''',
            True
        )

    def test_comment(self):
        """Test comment."""

        self.check_markdown(
            r'<!-- ![picture](../test_extensions/_assets/bg.png) -->',
            r'<!-- ![picture](../test_extensions/_assets/bg.png) -->'
        )

    def test_relative_path(self):
        """Test relative path."""

        self.check_markdown(
            r'![picture](./test_extensions/_assets/bg.png)',
            r'<p><img alt="picture" src="/Some/fake/path/test_extensions/_assets/bg.png" /></p>'
        )

    def test_unquoted_attribute(self):
        """Test that a tag with an unquoted attribute value is still converted."""

        self.check_markdown(
            r'<a href="./test_extensions/page.html" class=link>page</a>',
            r'<p><a href="/Some/fake/path/test_extensions/page.html" class=link>page</a></p>'
        )

    def test_unquoted_src_href(self):
        """Test that unquoted `src` and `href` values are still converted."""

        self.check_markdown(
            r'<img src=./test_extensions/_assets/bg.png>',
            r'<p><img src="/Some/fake/path/test_extensions/_assets/bg.png"></p>'
        )

        self.check_markdown(
            r'<a href=./test_extensions/page.html>page</a>',
            r'<p><a href="/Some/fake/path/test_extensions/page.html">page</a></p>'
        )

        self.check_markdown(
            r'<a href=./test_extensions/>x</a>',
            r'<p><a href="/Some/fake/path/test_extensions/">x</a></p>'
        )

    def test_file_win_file_path_root(self):
        """Test windows file:// path with root slash."""

        self.check_markdown(
            r'[file link windows abs](file:///c:/path/file.html)',
            r'<p><a href="file:///c:/path/file.html">file link windows abs</a></p>'
        )

    def test_win_file_path(self):
        """Test windows file:// path."""

        self.check_markdown(
            r'[file link windows abs2](file://c:/path/file.html)',
            r'<p><a href="file://c:/path/file.html">file link windows abs2</a></p>'
        )

    def test_file_root(self):
        """Test Linux/Unix style root file:// path."""

        self.check_markdown(
            r'[file link abs](file:///path/file.html)',
            r'<p><a href="file:///path/file.html">file link abs</a></p>'
        )

    def test_root(self):
        """Test /root path."""

        self.check_markdown(
            r'[absolute](/absolute)',
            r'<p><a href="/absolute">absolute</a></p>'
        )

    def test_url(self):
        """Test normal URL."""

        self.check_markdown(
            r'[link](http://www.google.com)',
            r'<p><a href="http://www.google.com">link</a></p>'
        )

    def test_fragment(self):
        """Test HTML fragment."""

        self.check_markdown(
            r'[fragment](#fragment)',
            r'<p><a href="#fragment">fragment</a></p>'
        )

    def test_windows(self):
        """Test Windows file path."""

        self.check_markdown(
            r'[windows path abs](c:/path/file.html)',
            r'<p><a href="c:/path/file.html">windows path abs</a></p>'
        )

    def test_network_path(self):
        """Test network path."""

        self.check_markdown(
            r'[windows network path](//network/path/file.html)',
            r'<p><a href="//network/path/file.html">windows network path</a></p>'
        )

    def test_strange_url(self):
        """Test strange URL."""

        self.check_markdown(
            r'[strange link](strange://odd/link/file.html)',
            r'<p><a href="strange://odd/link/file.html">strange link</a></p>'
        )

    def test_strange_url2(self):
        """Test additional strange URL."""

        self.check_markdown(
            r'[strange link 2](strange://www.odd.com/link/file.html)',
            r'<p><a href="strange://www.odd.com/link/file.html">strange link 2</a></p>'
        )

    def test_scheme_without_netloc(self):
        """Test URLs with a scheme but no network location."""

        self.check_markdown(
            r'[magnet](magnet:?xt=urn:btih:abc) [sms](sms:+123) [xmpp](xmpp:me@example.org)',
            r'<p><a href="magnet:?xt=urn:btih:abc">magnet</a> <a href="sms:+123">sms</a> '
            r'<a href="xmpp:me@example.org">xmpp</a></p>'
        )

    def test_mail(self):
        """Test mail link."""

        self.check_markdown(
            r'<mail@mail.com>',
            r'<p><a href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;&#109;&#97;&#105;&#108;&#64;&#109;&#97;&#105;&#108;'
            r'&#46;&#99;&#111;&#109;">&#109;&#97;&#105;&#108;&#64;&#109;&#97;&#105;&#108;&#46;&#99;&#111;&#109;</a></p>'
        )


class TestAbsoluteFileScheme(TestAbsolute):
    """Test absolute paths with file:// scheme."""

    extension = ["pymdownx.pathconverter"]
    extension_configs = {
        "pymdownx.pathconverter": {
            "base_path": "/Some/fake/path",
            "absolute": True,
            "file_scheme": True,
        }
    }

    def test_directory_link(self):
        """Keep the directory slash before a query and fragment."""

        self.check_markdown(
            '[guide](guide/?lang=en#intro)',
            '<p><a href="file:///Some/fake/path/guide/?lang=en#intro">guide</a></p>'
        )
        self.check_markdown(
            '[guide](guide/..?lang=en#intro)',
            '<p><a href="file:///Some/fake/path/?lang=en#intro">guide</a></p>'
        )
        self.check_markdown(
            '[guide](guide/%2e%2e?lang=en#intro)',
            '<p><a href="file:///Some/fake/path/?lang=en#intro">guide</a></p>'
        )

    def test_ambiguous_ampersand(self):
        """Parameters that start with the name of a character reference are not changed."""

        self.check_markdown(
            '<a href="page.html?a=1&region=us&copy=2">link</a>',
            '<p><a href="file:///Some/fake/path/page.html?a=1&amp;region=us&amp;copy=2">link</a></p>'
        )

    def test_unquoted_src_href(self):
        """Test that unquoted `src` and `href` values are still converted."""

        self.check_markdown(
            r'<img src=./test_extensions/_assets/bg.png>',
            r'<p><img src="file:///Some/fake/path/test_extensions/_assets/bg.png"></p>'
        )

        self.check_markdown(
            r'<a href=./test_extensions/page.html>page</a>',
            r'<p><a href="file:///Some/fake/path/test_extensions/page.html">page</a></p>'
        )

        self.check_markdown(
            r'<a href=./test_extensions/>x</a>',
            r'<p><a href="file:///Some/fake/path/test_extensions/">x</a></p>'
        )

    def test_empty_query_fragment(self):
        """Empty queries and fragments, and any semicolons, are kept."""

        for end in ('?', '#', '?#', '?#part', '?x#', ';', ';?x#part', ';v=1', '?x=;', '#;'):
            with self.subTest(end=end):
                self.check_markdown(
                    f'[link](page.html{end})',
                    f'<p><a href="file:///Some/fake/path/page.html{end}">link</a></p>'
                )

    def test_link_not_reencoded(self):
        """Only what is not allowed in a URL is encoded, and what is already encoded is kept."""

        for link, expected in (
            ('a%2Fb.html', 'a%2Fb.html'),
            ('a%2f..%2fb.html', 'a%2f..%2fb.html'),
            ('a%3Bb.html', 'a%3Bb.html'),
            ('a;b/c.html', 'a;b/c.html'),
            ('user@a+b=c,d.html', 'user@a+b=c,d.html'),
            ('sp ace.html', 'sp%20ace.html'),
            ('\u00e9.html', '%C3%A9.html'),
            ('%E9.html', '%E9.html'),
            ('100%.html', '100%25.html')
        ):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    f'<p><a href="file:///Some/fake/path/{expected}">link</a></p>'
                )

    def test_dot_segment_semicolon(self):
        """A dot segment followed by a semicolon is just a normal name."""

        for link in ('..;', '..;v=1', '.;?x', 'a/..;v=1'):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    f'<p><a href="file:///Some/fake/path/{link}">link</a></p>'
                )

    def test_encoded_dot_segment(self):
        """Encoded dot segments are resolved."""

        self.check_markdown(
            '<a href="%2E%2e/a/.%2e/page.html">link</a>',
            '<p><a href="file:///Some/fake/page.html">link</a></p>'
        )

    def test_surrounding_whitespace(self):
        """White space around a link is ignored."""

        for link in (' page.html', 'page.html ', ' page.html  '):
            with self.subTest(link=link):
                self.check_markdown(
                    f'<a href="{link}">link</a>',
                    '<p><a href="file:///Some/fake/path/page.html">link</a></p>'
                )

    def test_html_entities(self):
        """Preserve literal entity references in the query and fragment."""

        self.check_markdown(
            '<a href="page.html?x=&amp;copy;#part&amp;copy;">link</a>',
            '<p><a href="file:///Some/fake/path/page.html?x=&amp;copy;#part&amp;copy;">link</a></p>'
        )

    def test_relative_path(self):
        """Test relative path."""

        self.check_markdown(
            r'![picture](./test_extensions/_assets/bg.png)',
            r'<p><img alt="picture" src="file:///Some/fake/path/test_extensions/_assets/bg.png" /></p>'
        )

    def test_unquoted_attribute(self):
        """Test that a tag with an unquoted attribute value is still converted."""

        self.check_markdown(
            r'<a href="./test_extensions/page.html" class=link>page</a>',
            r'<p><a href="file:///Some/fake/path/test_extensions/page.html" class=link>page</a></p>'
        )


class TestWindowsAbs(util.MdCase):
    """Test windows specific cases for absolute."""

    extension = ["pymdownx.pathconverter"]
    extension_configs = {
        "pymdownx.pathconverter": {
            "base_path": "C:/Some/fake/path",
            "absolute": True
        }
    }

    def test_windows_root_conversion(self):
        """Test Windows c:/ Conversion."""

        if util.is_win():
            self.check_markdown(
                r'![picture](./extensions/_assets/bg.png)',
                r'<p><img alt="picture" src="/C:/Some/fake/path/extensions/_assets/bg.png" /></p>'
            )
        else:
            self.check_markdown(
                r'![picture](./extensions/_assets/bg.png)',
                r'<p><img alt="picture" src="/C%3A/Some/fake/path/extensions/_assets/bg.png" /></p>'
            )

    def test_windows_directory_link(self):
        """Test that a trailing backslash is treated as a directory separator only on Windows."""

        if util.is_win():
            self.check_markdown(
                r'<a href="guide\?lang=en#intro">guide</a>',
                r'<p><a href="/C:/Some/fake/path/guide/?lang=en#intro">guide</a></p>'
            )
        else:
            self.check_markdown(
                r'<a href="guide\?lang=en#intro">guide</a>',
                r'<p><a href="/C%3A/Some/fake/path/guide%5C?lang=en#intro">guide</a></p>'
            )

    def test_windows_dot_segment_link(self):
        """Test that a dot segment after a backslash is treated as a directory only on Windows."""

        if util.is_win():
            self.check_markdown(
                r'<a href="guide\..?lang=en#intro">guide</a>',
                r'<p><a href="/C:/Some/fake/path/?lang=en#intro">guide</a></p>'
            )
        else:
            self.check_markdown(
                r'<a href="guide\..?lang=en#intro">guide</a>',
                r'<p><a href="/C%3A/Some/fake/path/guide%5C..?lang=en#intro">guide</a></p>'
            )


class TestWindowsAbsFileScheme(util.MdCase):
    """Test windows specific cases for absolute with file:// scheme."""

    extension = ["pymdownx.pathconverter"]
    extension_configs = {
        "pymdownx.pathconverter": {
            "base_path": "C:/Some/fake/path",
            "absolute": True,
            "file_scheme": True,
        }
    }

    def test_unc_share_root(self):
        """A UNC share root works with or without a trailing separator."""

        if util.is_win():
            converter = self.md.postprocessors['path-converter']
            html = '<a href="guide.html">Guide</a><img src="../logo.png">'
            converter.config['base_path'] = r'\\server\share'
            result = converter.run(html)
            converter.config['base_path'] += '\\'
            self.assertEqual(result, converter.run(html))
            self.assertIn('/share/guide.html', result)
            self.assertIn('/share/logo.png', result)

    def test_windows_root_conversion(self):
        """Test Windows c:/ Conversion."""
        if util.is_win():
            self.check_markdown(
                r'![picture](./extensions/_assets/bg.png)',
                r'<p><img alt="picture" src="file:///C:/Some/fake/path/extensions/_assets/bg.png" /></p>'
            )
        else:
            self.check_markdown(
                r'![picture](./extensions/_assets/bg.png)',
                r'<p><img alt="picture" src="file:///C%3A/Some/fake/path/extensions/_assets/bg.png" /></p>'
            )

    def test_windows_directory_link(self):
        """Test that a trailing backslash is treated as a directory separator only on Windows."""

        if util.is_win():
            self.check_markdown(
                r'<a href="guide\?lang=en#intro">guide</a>',
                r'<p><a href="file:///C:/Some/fake/path/guide/?lang=en#intro">guide</a></p>'
            )
        else:
            self.check_markdown(
                r'<a href="guide\?lang=en#intro">guide</a>',
                r'<p><a href="file:///C%3A/Some/fake/path/guide%5C?lang=en#intro">guide</a></p>'
            )

    def test_windows_dot_segment_link(self):
        """Test that a dot segment after a backslash is treated as a directory only on Windows."""

        if util.is_win():
            self.check_markdown(
                r'<a href="guide\..?lang=en#intro">guide</a>',
                r'<p><a href="file:///C:/Some/fake/path/?lang=en#intro">guide</a></p>'
            )
        else:
            self.check_markdown(
                r'<a href="guide\..?lang=en#intro">guide</a>',
                r'<p><a href="file:///C%3A/Some/fake/path/guide%5C..?lang=en#intro">guide</a></p>'
            )


class TestWindowsRel(util.MdCase):
    """Test windows specific cases for relative."""

    extension = ["pymdownx.pathconverter"]
    extension_configs = {
        "pymdownx.pathconverter": {
            "base_path": "C:/Some/fake/path",
            "relative_path": "C:/Some/other/path"
        }
    }

    def test_windows_root_conversion(self):
        """Test Windows c:/ Conversion."""

        if util.is_win():
            self.check_markdown(
                r'![picture](./extensions/_assets/bg.png)',
                r'<p><img alt="picture" src="../../fake/path/extensions/_assets/bg.png" /></p>'
            )
        else:
            self.check_markdown(
                r'![picture](./extensions/_assets/bg.png)',
                r'<p><img alt="picture" src="../../fake/path/extensions/_assets/bg.png" /></p>'
            )

    def test_windows_directory_link(self):
        """Test that a trailing backslash is treated as a directory separator only on Windows."""

        if util.is_win():
            self.check_markdown(
                r'<a href="guide\?lang=en#intro">guide</a>',
                r'<p><a href="../../fake/path/guide/?lang=en#intro">guide</a></p>'
            )
        else:
            self.check_markdown(
                r'<a href="guide\?lang=en#intro">guide</a>',
                r'<p><a href="../../fake/path/guide%5C?lang=en#intro">guide</a></p>'
            )

    def test_windows_dot_segment_link(self):
        """Test that a dot segment after a backslash is treated as a directory only on Windows."""

        if util.is_win():
            self.check_markdown(
                r'<a href="guide\..?lang=en#intro">guide</a>',
                r'<p><a href="../../fake/path/?lang=en#intro">guide</a></p>'
            )
        else:
            self.check_markdown(
                r'<a href="guide\..?lang=en#intro">guide</a>',
                r'<p><a href="../../fake/path/guide%5C..?lang=en#intro">guide</a></p>'
            )


    def test_windows_case_insensitive(self):
        """Test that the case of a path is ignored only on Windows."""

        self.check_markdown(
            r'<a href="../../OTHER/path/page.html">link</a>',
            r'<p><a href="page.html">link</a></p>' if util.is_win() else
            r'<p><a href="../../OTHER/path/page.html">link</a></p>'
        )

    def test_windows_above_root(self):
        """Test that a link can't go above the drive."""

        if util.is_win():
            self.check_markdown(
                r'<a href="../../../../../page.html">link</a>',
                r'<p><a href="../../../page.html">link</a></p>'
            )


class TestWindowsRelDrives(util.MdCase):
    """Test relative paths between different drives."""

    extension = ["pymdownx.pathconverter"]
    extension_configs = {
        "pymdownx.pathconverter": {
            "base_path": "C:/Some/path",
            "relative_path": "D:/Some/path"
        }
    }

    def test_windows_different_drive(self):
        """Test that links are left alone if there is no relative path on Windows."""

        if util.is_win():
            self.check_markdown(
                r'<a href="page.html">link</a>',
                r'<p><a href="page.html">link</a></p>'
            )


class TestWindowsRelUNC(unittest.TestCase):
    """Test relative paths on a UNC share."""

    def test_unc_share_root(self):
        """Test a UNC share root, with and without a trailing separator, as either path."""

        if util.is_win():
            share = r'\\server\share'
            for root in (share, share + '\\'):
                with self.subTest(root=root):
                    self.assertEqual(convert('page.html', root, root), 'page.html')
                    self.assertEqual(convert('../page.html', root, root), 'page.html')
                    self.assertEqual(convert('page.html', share + r'\docs', root), 'docs/page.html')
                    self.assertEqual(convert('page.html', root, share + r'\docs'), '../page.html')


class TestTags(util.MdCase):
    """Test limiting which tags are converted."""

    extension = ["pymdownx.pathconverter"]
    extension_configs = {
        "pymdownx.pathconverter": {
            "base_path": "/Some/fake/path",
            "absolute": True,
            "tags": "img a link"
        }
    }

    def test_script_not_in_tags(self):
        """Test that `script` is not converted when it is not one of the tags."""

        self.check_markdown(
            '<script src="bg.js"></script>',
            '<script src="bg.js"></script>'
        )
