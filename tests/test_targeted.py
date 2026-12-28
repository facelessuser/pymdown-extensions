"""Test `uniprops`."""
from pymdownx import util
from pymdownx.blocks import RE_START
from pymdownx.details import DetailsProcessor
from pymdownx.tabbed import TabbedProcessor
import random
import unittest
import pytest


class TestBlockSearch(unittest.TestCase):
    """Test `BlockSearch`."""

    def test_same_as_search(self):
        """Test that results are always the same as actually searching the text."""

        rand = random.Random(0)
        for pattern, tokens in (
            (RE_START, ('///', '/', ' ', 'a', '|')),
            (DetailsProcessor.START, ('???', '?', '+', ' ', 'a', '"')),
            (TabbedProcessor.START, ('===', '=', '+', ' "a"', ' ', '"'))
        ):
            search = util.BlockSearch(pattern)
            for _ in range(3000):
                text = ''.join(rand.choices((*tokens, '\n', '\n', '#'), k=12))
                # Remove from the start, at the start of lines and elsewhere
                for index in sorted({0, *rand.choices(range(len(text) + 1), k=3), text.find('\n') + 1}):
                    expected = pattern.search(text[index:])
                    m, offset = search.search(text[index:])
                    if expected is None:
                        self.assertIsNone(m)
                    else:
                        self.assertEqual(expected.groups(), m.groups())
                        self.assertEqual(expected.span(), (m.start() - offset, m.end() - offset))


class TestUrlParse(unittest.TestCase):
    """Test UrlParse."""

    def test_url(self):
        """Test URL."""

        url = 'http://www.google.com'
        scheme, netloc, _, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'http')
        self.assertEqual(netloc, 'www.google.com')
        self.assertEqual(is_url, True)
        self.assertEqual(is_absolute, False)

    def test_fragment(self):
        """Test fragment."""

        url = '#header'
        scheme, netloc, _, _, _, fragment, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, '')
        self.assertEqual(netloc, '')
        self.assertEqual(fragment, 'header')
        self.assertEqual(is_url, True)
        self.assertEqual(is_absolute, False)

    def test_character_references(self):
        """Test that character references are resolved as they are in an attribute."""

        for url, path, query in (
            ('a&region.png', 'a&region.png', ''),
            ('a&copy.png', 'a\u00a9.png', ''),
            ('a?b&copy=2', 'a', 'b&copy=2'),
            ('a?b&notit;', 'a', 'b&notit;'),
            ('a?b&amp;copy;', 'a', 'b&copy;'),
            ('a?b&copy;&#38;&#x26;c', 'a', 'b\u00a9&&c'),
        ):
            with self.subTest(url=url):
                parts = util.parse_url(url)
                self.assertEqual(parts[2], path)
                self.assertEqual(parts[4], query)

    def test_semicolon(self):
        """Test that semicolons are part of the path."""

        for url in ('a;b.png', 'a.png;', 'a.png;v=1', 'a;b/c.png'):
            with self.subTest(url=url):
                self.assertEqual(util.parse_url(url + '?x#y'), ('', '', url, '', 'x', 'y', False, False))

    def test_surrounding_whitespace(self):
        """Test that surrounding white space is ignored."""

        self.assertEqual(util.parse_url(' \n a b.png \t'), ('', '', 'a b.png', '', '', '', False, False))

    def test_network_path(self):
        """Test that a network path is recognized however it is written."""

        for url in ('//host/path', '&#47;/host/path', ' //host/path'):
            with self.subTest(url=url):
                self.assertEqual(util.parse_url(url), ('file', '', '//host/path', '', '', '', False, True))

    def test_file_windows(self):
        """Test file windows."""

        url = 'file://c:/path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'file')
        self.assertEqual(path, '/c:/path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_file_windows_backslash(self):
        """Test file windows with backslash."""

        url = r'file://c:\path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'file')
        self.assertEqual(path, '/c:/path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_file_windows_start_backslash(self):
        """Test file windows start with backslash."""

        url = r'file://\c:\path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'file')
        self.assertEqual(path, '/c:/path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_file_windows_netpath(self):
        """Test file windows netpath."""

        url = 'file://\\\\path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'file')
        self.assertEqual(path, '//path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_nix_path(self):
        """Test file Linux/Unix path."""

        url = 'file:///path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'file')
        self.assertEqual(path, '/path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_windows_path_forward_slash(self):
        """Test windows path."""

        url = 'c:/path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'file')
        self.assertEqual(path, '/c:/path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_windows_path_backslash(self):
        """Test file windows path with backslash."""

        url = r'c:\path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'file')
        self.assertEqual(path, '/c:/path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_windows_netpath_forward_slash(self):
        """Test netpath with forward slash."""

        url = '//file/path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, 'file')
        self.assertEqual(path, '//file/path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_windows_netpath_backslash(self):
        """Test windows netpath with backslash."""

        url = '\\\\file\\path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, '')
        self.assertEqual(path, '\\\\file\\path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, True)

    def test_relative_path(self):
        """Test relative path."""

        url = '../file/path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, '')
        self.assertEqual(path, '../file/path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, False)

    def test_windows_relative_path(self):
        """Test windows relative with backslash."""

        url = '..\\file\\path'
        scheme, _, path, _, _, _, is_url, is_absolute = util.parse_url(url)
        self.assertEqual(scheme, '')
        self.assertEqual(path, '..\\file\\path')
        self.assertEqual(is_url, False)
        self.assertEqual(is_absolute, False)

    def test_clamp(self):
        """Test clamp."""

        self.assertEqual(util.clamp(3, None, None), 3)
        self.assertEqual(util.clamp(3, 4, None), 4)
        self.assertEqual(util.clamp(4, 4, None), 4)
        self.assertEqual(util.clamp(4, None, 4), 4)
        self.assertEqual(util.clamp(5, None, 4), 4)
        self.assertEqual(util.clamp(3, 4, 6), 4)
        self.assertEqual(util.clamp(7, 4, 6), 6)
        self.assertEqual(util.clamp(4, 4, 6), 4)
        self.assertEqual(util.clamp(6, 4, 6), 6)


def run():
    """Run pytest."""

    pytest.main(
        [
            'tests/test_targeted.py',
            '-p', 'no:pytest_cov'
        ]
    )
