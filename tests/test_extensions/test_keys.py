"""Test cases for Keys."""
import unittest
import markdown
from .. import util


class TestKeys(util.MdCase):
    """Tests for Keys."""

    extension = [
        'pymdownx.keys'
    ]

    def test_avoid_base64(self):
        """Test complex case where `**text*text***` may be detected on accident."""

        self.check_markdown(
            "![](data:image/png;base64,aaaaa++a++aaaa) ++ctrl+a++ ++ctrl+'custom'++",
            '<p><img alt="" src="data:image/png;base64,aaaaa++a++aaaa" /> <span class="keys"><kbd class="key-control">Ctrl</kbd><span>+</span><kbd class="key-a">A</kbd></span> <span class="keys"><kbd class="key-control">Ctrl</kbd><span>+</span><kbd>custom</kbd></span></p>'  # noqa: E501
        )

    def test_quoted_escaped_backslashes(self):
        """Test that each escaped backslash in a quoted key is kept."""

        self.check_markdown(
            r'++"a\\\\b"++ ++"\\\""++',
            '<p><span class="keys"><kbd>a\\\\b</kbd></span> <span class="keys"><kbd>\\"</kbd></span></p>'
        )

    def test_quoted_plus(self):
        """Test that an unescaped `+` inside a quoted key is content, not a separator."""

        self.check_markdown(
            r'''++"a+b"++ ++"+"++ ++ctrl+"+"++ ++'a+b'+x++ ++"a\+b"++''',
            '<p><span class="keys"><kbd>a+b</kbd></span> '
            '<span class="keys"><kbd>+</kbd></span> '
            '<span class="keys"><kbd class="key-control">Ctrl</kbd><span>+</span><kbd>+</kbd></span> '
            '<span class="keys"><kbd>a+b</kbd><span>+</span><kbd class="key-x">X</kbd></span> '
            '<span class="keys"><kbd>a+b</kbd></span></p>'
        )

    def test_quoted_plus_escaped_backslash(self):
        """Test that escaped backslashes next to a `+` in a quoted key follow the pair rule."""

        self.check_markdown(
            r'''++"a\\+b"++ ++"a\\\+b"++''',
            '<p><span class="keys"><kbd>a\\+b</kbd></span> <span class="keys"><kbd>a\\+b</kbd></span></p>'
        )


class TestKeysAliasPriority(util.MdCase):
    """Test that a key takes priority over an alias with the same name."""

    extension = [
        'pymdownx.keys'
    ]
    extension_configs = {
        'pymdownx.keys': {
            'camel_case': True,
            'key_map': {'cmd': '\u2318', 'pg-up': 'PgUp', 'control': 'Control', 'win': ''}
        }
    }

    def test_key_over_alias(self):
        """Test that a key is used instead of the alias, and that the key the alias maps to is not changed."""

        self.check_markdown(
            '++cmd+c++ ++command+c++',
            '<p><span class="keys"><kbd class="key-cmd">\u2318</kbd><span>+</span><kbd class="key-c">C</kbd></span>'
            ' <span class="keys"><kbd class="key-command">Cmd</kbd><span>+</span><kbd class="key-c">C</kbd></span></p>'
        )

    def test_key_over_alias_quoted(self):
        """Test that a key is used instead of the alias when there are also quoted keys."""

        self.check_markdown(
            '++cmd+"text"++',
            '<p><span class="keys"><kbd class="key-cmd">\u2318</kbd><span>+</span><kbd>text</kbd></span></p>'
        )

    def test_key_over_alias_camel_case(self):
        """Test that camel case names also use a key instead of the alias."""

        self.check_markdown(
            '++PgUp++ ++PageUp++',
            '<p><span class="keys"><kbd class="key-pg-up">PgUp</kbd></span>'
            ' <span class="keys"><kbd class="key-page-up">Page Up</kbd></span></p>'
        )

    def test_empty_key_over_alias(self):
        """Test that a key with no text is disabled, even if there is an alias with the same name."""

        self.check_markdown(
            '++win++ ++windows++',
            '<p>++win++ <span class="keys"><kbd class="key-windows">Win</kbd></span></p>'
        )

    def test_alias_of_overridden_key(self):
        """Test that an alias still uses the text of an overridden key."""

        self.check_markdown(
            '++ctrl++',
            '<p><span class="keys"><kbd class="key-control">Control</kbd></span></p>'
        )


class TestKeysClassOption(unittest.TestCase):
    """Test how the `class` option handles empty and extra whitespace values."""

    def test_empty_class_omitted(self):
        """Test that an empty `class` value omits the `class` attribute."""

        for value in ('', '   '):
            html = markdown.markdown(
                '++ctrl+a++',
                extensions=['pymdownx.keys'],
                extension_configs={'pymdownx.keys': {'class': value}}
            )
            self.assertEqual(
                html,
                '<p><span><kbd class="key-control">Ctrl</kbd><span>+</span><kbd class="key-a">A</kbd></span></p>'
            )

    def test_extra_whitespace_normalized(self):
        """Test that leading, trailing, and repeated spaces in `class` are normalized."""

        html = markdown.markdown(
            '++ctrl+a++',
            extensions=['pymdownx.keys'],
            extension_configs={'pymdownx.keys': {'class': '  keys   custom\t'}}
        )
        self.assertEqual(
            html,
            '<p><span class="keys custom"><kbd class="key-control">Ctrl</kbd><span>+</span><kbd class="key-a">A</kbd></span></p>'  # noqa: E501
        )
