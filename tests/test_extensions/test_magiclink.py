"""Test cases for MagicLink."""
from .. import util
import markdown
import warnings


class TestMagicLink(util.MdCase):
    """Test cases for direct links."""

    extension = [
        'pymdownx.magiclink'
    ]

    def test_unmatched_closing_parenthesis(self):
        """Keep an unmatched closing parenthesis outside the link."""

        self.check_markdown(
            '(see http://foo.com/blah_blah)',
            '<p>(see <a href="http://foo.com/blah_blah">http://foo.com/blah_blah</a>)</p>'
        )

    def test_balanced_parentheses(self):
        """Keep a matching closing parenthesis in the link."""

        self.check_markdown(
            '(see http://foo.com/blah_(wikipedia))',
            '<p>(see <a href="http://foo.com/blah_(wikipedia)">http://foo.com/blah_(wikipedia)</a>)</p>'
        )

    def test_nested_parentheses(self):
        """Keep nested matching parentheses in a domain link."""

        self.check_markdown(
            'www.example.com/blah_(wikipedia_(again))',
            '<p><a href="http://www.example.com/blah_(wikipedia_(again))">www.example.com/blah_(wikipedia_(again))</a></p>'
        )

    def test_balanced_brackets(self):
        """Keep a matching closing bracket in the link."""

        self.check_markdown(
            '(see http://foo.com/blah_[1])',
            '<p>(see <a href="http://foo.com/blah_[1]">http://foo.com/blah_[1]</a>)</p>'
        )

    def test_unmatched_closing_bracket(self):
        """Keep an unmatched closing bracket outside the link."""

        self.check_markdown(
            '[see http://foo.com/blah_blah]',
            '<p>[see <a href="http://foo.com/blah_blah">http://foo.com/blah_blah</a>]</p>'
        )

    def test_mixed_balanced_closers(self):
        """Keep matching closing parentheses and brackets."""

        self.check_markdown(
            'http://foo.com/blah_[(1)]',
            '<p><a href="http://foo.com/blah_[(1)]">http://foo.com/blah_[(1)]</a></p>'
        )

    def test_more_closers_than_openers(self):
        """Only include as many closing characters as there are openers."""

        self.check_markdown(
            'http://foo.com/blah_(1))]',
            '<p><a href="http://foo.com/blah_(1)">http://foo.com/blah_(1)</a>)]</p>'
        )

    def test_inline_placeholders(self):
        """A link must stop at inline placeholders such as hard breaks and code spans."""

        self.check_markdown(
            'https://example.com/abc  \nnext',
            '<p><a href="https://example.com/abc">https://example.com/abc</a><br />\nnext</p>'
        )
        self.check_markdown(
            'https://example.com/a`code`',
            '<p><a href="https://example.com/a">https://example.com/a</a><code>code</code></p>'
        )

    def test_short_domain(self):
        """Hosts without a period are allowed for protocol links, but a protocol alone is not a link."""

        self.check_markdown(
            'http://a http://',
            '<p><a href="http://a">http://a</a> http://</p>'
        )


class TestMagicLinkGFM(util.MdCase):
    """Test bare links against the GFM extended autolink rules."""

    extension = [
        'pymdownx.magiclink'
    ]

    @staticmethod
    def encode_mail(email):
        """Encode an email the way MagicLink does."""

        return ''.join(f'&#{ord(c)};' for c in email)

    def check_link(self, md, href, text=None, before='', after=''):
        """Check a single link in a paragraph."""

        text = href if text is None else text
        self.check_markdown(md, f'<p>{before}<a href="{href}">{text}</a>{after}</p>')

    def check_email(self, md, email, before='', after=''):
        """Check a single email link in a paragraph."""

        self.check_markdown(
            md,
            f'<p>{before}<a href="{self.encode_mail("mailto:" + email)}">{self.encode_mail(email)}</a>{after}</p>'
        )

    def test_www(self):
        """Test `www` autolinks."""

        self.check_link('www.commonmark.org', 'http://www.commonmark.org', 'www.commonmark.org')
        self.check_link(
            'Visit www.commonmark.org/help for more information.',
            'http://www.commonmark.org/help',
            'www.commonmark.org/help',
            before='Visit ',
            after=' for more information.'
        )

    def test_trailing_punctuation(self):
        """Test trailing punctuation is not part of the link."""

        self.check_link('Visit www.commonmark.org.', 'http://www.commonmark.org', 'www.commonmark.org', 'Visit ', '.')
        self.check_link(
            'Visit www.commonmark.org/a.b.', 'http://www.commonmark.org/a.b', 'www.commonmark.org/a.b', 'Visit ', '.'
        )
        for char in '?!.,:*_~':
            self.check_link(
                f'www.commonmark.org/a{char}', 'http://www.commonmark.org/a', 'www.commonmark.org/a', '', char
            )
        self.check_link('www.commonmark.org/a?b!', 'http://www.commonmark.org/a?b', 'www.commonmark.org/a?b', '', '!')

    def test_parentheses(self):
        """Test unbalanced trailing parentheses."""

        url = 'www.google.com/search?q=Markup+(business)'
        href = 'http://' + url
        self.check_link(url, href, url)
        self.check_link(url + '))', href, url, after='))')
        self.check_link(f'({url})', href, url, '(', ')')
        self.check_link(f'({url}', href, url, '(')
        self.check_link(
            'www.google.com/search?q=(business))+ok',
            'http://www.google.com/search?q=(business))+ok',
            'www.google.com/search?q=(business))+ok'
        )
        self.check_link('(Visit https://a.com/search?q=(b))', 'https://a.com/search?q=(b)', before='(Visit ', after=')')

    def test_brackets(self):
        """Test unbalanced trailing brackets."""

        self.check_link('www.a.com/x[1]', 'http://www.a.com/x[1]', 'www.a.com/x[1]')
        self.check_link('[www.a.com/x]', 'http://www.a.com/x', 'www.a.com/x', '[', ']')

    def test_entity(self):
        """Test entity like suffixes are not part of the link."""

        self.check_link(
            'www.google.com/search?q=commonmark&hl=en',
            'http://www.google.com/search?q=commonmark&amp;hl=en',
            'www.google.com/search?q=commonmark&amp;hl=en'
        )
        self.check_link(
            'www.google.com/search?q=commonmark&hl;',
            'http://www.google.com/search?q=commonmark',
            'www.google.com/search?q=commonmark',
            after='&hl;'
        )

    def test_less_than(self):
        """Test `<` ends a link."""

        self.check_link(
            'www.commonmark.org/he<lp', 'http://www.commonmark.org/he', 'www.commonmark.org/he', '', '&lt;lp'
        )

    def test_protocol(self):
        """Test protocol autolinks."""

        self.check_link('http://commonmark.org', 'http://commonmark.org')
        self.check_link('https://commonmark.org/a_b', 'https://commonmark.org/a_b')

    def test_domain_underscores(self):
        """Test underscores are not allowed in the last two segments of a domain."""

        self.check_markdown('www.foo_bar.com', '<p>www.foo_bar.com</p>')
        self.check_markdown('http://foo.bar_baz.com', '<p>http://foo.bar_baz.com</p>')
        self.check_markdown('www.foo.bar_baz', '<p>www.foo.bar_baz</p>')
        self.check_link('www.foo_bar.baz.com', 'http://www.foo_bar.baz.com', 'www.foo_bar.baz.com')

    def test_boundaries(self):
        """Test a link must follow the start of a line, whitespace, or one of `*_~(`."""

        self.check_markdown('xwww.commonmark.org', '<p>xwww.commonmark.org</p>')
        self.check_markdown('xwww.commonmark.org.x', '<p>xwww.commonmark.org.x</p>')
        self.check_markdown('xhttp://commonmark.org', '<p>xhttp://commonmark.org</p>')
        self.check_link('a\nwww.commonmark.org', 'http://www.commonmark.org', 'www.commonmark.org', 'a\n')
        self.check_link('"www.commonmark.org"', 'http://www.commonmark.org', 'www.commonmark.org', '"', '"')
        self.check_link("'http://commonmark.org/a'", 'http://commonmark.org/a', before="'", after="'")
        self.check_link('~www.commonmark.org', 'http://www.commonmark.org', 'www.commonmark.org', '~')
        self.check_link('`a`www.commonmark.org', 'http://www.commonmark.org', 'www.commonmark.org', '<code>a</code>')

    def test_emphasis(self):
        """Test links wrapped in emphasis."""

        self.check_markdown(
            '*www.commonmark.org* _www.commonmark.org_ **www.commonmark.org**',
            '<p><em><a href="http://www.commonmark.org">www.commonmark.org</a></em> '
            '<em><a href="http://www.commonmark.org">www.commonmark.org</a></em> '
            '<strong><a href="http://www.commonmark.org">www.commonmark.org</a></strong></p>'
        )

    def test_email(self):
        """Test emails."""

        self.check_email('foo@bar.baz', 'foo@bar.baz')
        self.check_markdown(
            "hello@mail+xyz.example isn't valid, but hello+xyz@mail.example is.",
            f'<p>hello@mail+xyz.example isn\'t valid, but <a href="{self.encode_mail("mailto:hello+xyz@mail.example")}">'  # noqa: E501
            f'{self.encode_mail("hello+xyz@mail.example")}</a> is.</p>'
        )
        self.check_email('a.b-c_d@a.b', 'a.b-c_d@a.b')
        self.check_email('a.b-c_d@a.b.', 'a.b-c_d@a.b', after='.')
        self.check_markdown('a.b-c_d@a.b-', '<p>a.b-c_d@a.b-</p>')
        self.check_markdown('a.b-c_d@a.b_', '<p>a.b-c_d@a.b_</p>')


class TestMagicLinkShortner(util.MdCase):
    """Test cases for repo link shortening."""

    extension = [
        'pymdownx.magiclink',
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shortener': True
        }
    }

    def test_user(self):
        """Test user shortening."""

        # Test #! original syntax
        self.check_markdown(
            r'https://github.com/facelessuser',
            r'<p><a class="magiclink magiclink-github magiclink-mention" href="https://github.com/facelessuser" title="GitHub User: facelessuser">@facelessuser</a></p>'  # noqa: E501
        )

    def test_repo(self):
        """Test repository shortening."""

        # Test #! original syntax
        self.check_markdown(
            r'https://github.com/facelessuser/pymdown-extensions',
            r'<p><a class="magiclink magiclink-github magiclink-repository" href="https://github.com/facelessuser/pymdown-extensions" title="GitHub Repository: facelessuser/pymdown-extensions">facelessuser/pymdown-extensions</a></p>'  # noqa: E501
        )

    def test_no_social(self):
        """Test that social shortening does not happen."""

        self.check_markdown(
            r'https://x.com/someuser',
            r'<p><a href="https://x.com/someuser">https://x.com/someuser</a></p>'
        )

    def test_excluded_user(self):
        """Test excluded."""

        self.check_markdown(
            r'https://github.com/support',
            r'<p><a href="https://github.com/support">https://github.com/support</a></p>'
        )

    def test_excluded_user_repo(self):
        """Test excluded."""

        self.check_markdown(
            r'https://github.com/support/repo',
            r'<p><a href="https://github.com/support/repo">https://github.com/support/repo</a></p>'
        )

    def test_discuss(self):
        """Test discuss."""

        self.check_markdown(
            r'https://github.com/facelessuser/pymdown-extensions/discussions/1173',
            r'<p><a class="magiclink magiclink-github magiclink-discussion" href="https://github.com/facelessuser/pymdown-extensions/discussions/1173" title="GitHub Discussion: facelessuser/pymdown-extensions #1173">facelessuser/pymdown-extensions?1173</a></p>'  # noqa: E501
        )


class TestMagicLinkShorthand(util.MdCase):
    """Test cases for repo link shortening."""

    extension = [
        'pymdownx.magiclink',
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shorthand': True,
            'user': 'facelessuser',
            'repo': 'pymdown-extensions'
        }
    }

    def test_discuss(self):
        """Test discuss."""

        self.check_markdown(
            r'?1173',
            r'<p><a class="magiclink magiclink-github magiclink-discussion" href="https://github.com/facelessuser/pymdown-extensions/discussions/1173" title="GitHub Discussion: facelessuser/pymdown-extensions #1173">?1173</a></p>'  # noqa: E501
        )

    def test_bad_discss(self):
        """Test repo that doesn't support discussions."""

        self.check_markdown(
            r'gitlab:user/repo?1173',
            r'<p>gitlab:user/repo?1173</p>'
        )

    def test_no_partial_repo_after_path(self):
        """Test that a reference is not matched from the middle of a path segment."""

        self.check_markdown(
            r'aa/bb/cc#1 and path/to/file.py#1',
            r'<p>aa/bb/cc#1 and path/to/file.py#1</p>'
        )

    def test_no_partial_repo_after_path_commit(self):
        """Test that a commit reference is not matched from the middle of a path segment."""

        self.check_markdown(
            r'aa/bb/cc@181c06d1f11fa29961b334e90606ed1f1ec7a7cc',
            r'<p>aa/bb/cc@181c06d1f11fa29961b334e90606ed1f1ec7a7cc</p>'
        )


class TestMagicLinkExternalShorthand(util.MdCase):
    """Test cases for repo link shortening."""

    extension = [
        'pymdownx.magiclink',
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shorthand': True,
            'user': 'facelessuser',
            'repo': 'pymdown-extensions',
            'provider': 'gitlab'
        }
    }

    def test_bad_discss(self):
        """Test repo that doesn't support discussions."""

        self.check_markdown(
            r'?1173',
            r'<p>?1173</p>'
        )


class TestMagicLinkShortnerSocial(util.MdCase):
    """Test cases for social link shortener."""

    extension = [
        'pymdownx.magiclink'
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'social_url_shortener': True
        }
    }

    def test_user(self):
        """Test user shortening."""

        # Test #! original syntax
        self.check_markdown(
            r'https://x.com/someuser',
            r'<p><a class="magiclink magiclink-x magiclink-mention" href="https://x.com/someuser" title="X User: someuser">@someuser</a></p>'  # noqa: E501
        )

    def test_no_repo(self):
        """Test that repository shortening does not happen."""

        self.check_markdown(
            r'https://github.com/facelessuser',
            r'<p><a href="https://github.com/facelessuser">https://github.com/facelessuser</a></p>'
        )

    def test_excluded(self):
        """Test excluded user."""

        self.check_markdown(
            r'https://x.com/home',
            r'<p><a href="https://x.com/home">https://x.com/home</a></p>'
        )


class TestMagicLinkSocialHideProtocol(util.MdCase):
    """Test social shortening without repository shortening."""

    extension = ['pymdownx.magiclink']
    extension_configs = {
        'pymdownx.magiclink': {
            'social_url_shortener': True,
            'hide_protocol': True
        }
    }

    def test_user(self):
        """Shorten both bare URLs and angle-bracket autolinks."""

        for source in ('https://x.com/someuser', '<https://x.com/someuser>'):
            with self.subTest(source=source):
                self.check_markdown(
                    source,
                    '<p><a class="magiclink magiclink-x magiclink-mention" href="https://x.com/someuser" '
                    'title="X User: someuser">@someuser</a></p>'
                )

    def test_no_repo(self):
        """Repository URLs should still only lose their protocol."""

        self.check_markdown(
            'https://github.com/facelessuser',
            '<p><a href="https://github.com/facelessuser">github.com/facelessuser</a></p>'
        )


class TestMagicLinkSocialCustom(util.MdCase):
    """Test that social shortening does not shorten links to custom repository providers."""

    extension = ['pymdownx.magiclink']
    extension_configs = {
        'pymdownx.magiclink': {
            'social_url_shortener': True,
            'custom': {
                'test': {
                    'host': 'http://test.com',
                    'label': 'Test',
                    'type': 'github'
                }
            }
        }
    }

    def test_no_repo(self):
        """Test that user, repository, and issue links are not shortened."""

        for path in ('user', 'user/repo', 'user/repo/issues/1'):
            with self.subTest(path=path):
                self.check_markdown(
                    f'http://test.com/{path}',
                    f'<p><a href="http://test.com/{path}">http://test.com/{path}</a></p>'
                )

    def test_social(self):
        """Test that social links are still shortened."""

        self.check_markdown(
            'https://x.com/someuser',
            '<p><a class="magiclink magiclink-x magiclink-mention" href="https://x.com/someuser" '
            'title="X User: someuser">@someuser</a></p>'
        )


class TestMagicLinkSocialCustomHideProtocol(util.MdCase):
    """Test that custom repository providers only lose their protocol with social shortening."""

    extension = ['pymdownx.magiclink']
    extension_configs = {
        'pymdownx.magiclink': {
            **TestMagicLinkSocialCustom.extension_configs['pymdownx.magiclink'],
            'hide_protocol': True
        }
    }

    def test_no_repo(self):
        """Test that bare and angle-bracket links are not shortened."""

        for path in ('user', 'user/repo', 'user/repo/issues/1'):
            for source in (f'http://test.com/{path}', f'<http://test.com/{path}>'):
                with self.subTest(source=source):
                    self.check_markdown(
                        source,
                        f'<p><a href="http://test.com/{path}">test.com/{path}</a></p>'
                    )


class TestMagicLinkCustom(util.MdCase):
    """Test cases for custom provider."""

    extension = [
        'pymdownx.magiclink',
        'pymdownx.saneheaders'
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shorthand': True,
            'repo_url_shortener': True,
            'user': 'facelessuser',
            'repo': 'pymdown-extensions',
            'provider': 'test',
            'custom': {
                'test': {
                    'host': 'http://test.com',
                    'label': 'Test',
                    'type': 'github'
                }
            }
        }
    }

    def test_user(self):
        """Test user in custom repo."""

        self.check_markdown(
            '@facelessuser',
            '<p><a class="magiclink magiclink-test magiclink-mention" href="http://test.com/facelessuser" title="Test User: facelessuser">@facelessuser</a></p>'  # noqa: E501
        )

    def test_repo(self):
        """Test repo in custom repo."""

        self.check_markdown(
            '@facelessuser/pymdown-extensions',
            '<p><a class="magiclink magiclink-test magiclink-repository" href="http://test.com/facelessuser/pymdown-extensions" title="Test Repository: facelessuser/pymdown-extensions">facelessuser/pymdown-extensions</a></p>'  # noqa: E501
        )

    def test_default_issue(self):
        """Test default issue case."""

        self.check_markdown(
            '#2',
            '<p><a class="magiclink magiclink-test magiclink-issue" href="http://test.com/facelessuser/pymdown-extensions/issues/2" title="Test Issue: facelessuser/pymdown-extensions #2">#2</a></p>'  # noqa: E501
        )

    def test_default_pull(self):
        """Test default pull case."""

        self.check_markdown(
            '!2',
            '<p><a class="magiclink magiclink-test magiclink-pull" href="http://test.com/facelessuser/pymdown-extensions/pull/2" title="Test Pull Request: facelessuser/pymdown-extensions #2">!2</a></p>'  # noqa: E501
        )

    def test_default_discussion(self):
        """Test default discussion case."""

        self.check_markdown(
            '?2',
            '<p><a class="magiclink magiclink-test magiclink-discussion" href="http://test.com/facelessuser/pymdown-extensions/discussions/2" title="Test Discussion: facelessuser/pymdown-extensions #2">?2</a></p>'  # noqa: E501
        )

    def test_default_commit(self):
        """Test default commit case."""

        self.check_markdown(
            '3f6b07a8eeaa9d606115758d90f55fec565d4e2a',
            '<p><a class="magiclink magiclink-test magiclink-commit" href="http://test.com/facelessuser/pymdown-extensions/commit/3f6b07a8eeaa9d606115758d90f55fec565d4e2a" title="Test Commit: facelessuser/pymdown-extensions@3f6b07a">3f6b07a</a></p>'  # noqa: E501
        )

    def test_default_compare(self):
        """Test default compare case."""

        self.check_markdown(
            'e2ed7e0b3973f3f9eb7a26b8ef7ae514eebfe0d2...90b6fb8711e75732f987982cc024e9bb0111beac',
            '<p><a class="magiclink magiclink-test magiclink-compare" href="http://test.com/facelessuser/pymdown-extensions/compare/e2ed7e0b3973f3f9eb7a26b8ef7ae514eebfe0d2...90b6fb8711e75732f987982cc024e9bb0111beac" title="Test Compare: facelessuser/pymdown-extensions@e2ed7e0...90b6fb8">e2ed7e0...90b6fb8</a></p>'  # noqa: E501
        )

    def test_user_link(self):
        """Test user link."""

        self.check_markdown(
            'http://test.com/facelessuser',
            '<p><a class="magiclink magiclink-test magiclink-mention" href="http://test.com/facelessuser" title="Test User: facelessuser">@facelessuser</a></p>'  # noqa: E501
        )

    def test_repo_link(self):
        """Test repository link."""

        self.check_markdown(
            'http://test.com/facelessuser/pymdown-extensions',
            '<p><a class="magiclink magiclink-test magiclink-repository" href="http://test.com/facelessuser/pymdown-extensions" title="Test Repository: facelessuser/pymdown-extensions">facelessuser/pymdown-extensions</a></p>'  # noqa: E501
        )

    def test_issue_link(self):
        """Test issue link."""

        self.check_markdown(
            'http://test.com/facelessuser/pymdown-extensions/issues/2',
            '<p><a class="magiclink magiclink-test magiclink-issue" href="http://test.com/facelessuser/pymdown-extensions/issues/2" title="Test Issue: facelessuser/pymdown-extensions #2">#2</a></p>'  # noqa: E501
        )

    def test_pull_link(self):
        """Test issue link."""

        self.check_markdown(
            'http://test.com/facelessuser/pymdown-extensions/pull/2',
            '<p><a class="magiclink magiclink-test magiclink-pull" href="http://test.com/facelessuser/pymdown-extensions/pull/2" title="Test Pull Request: facelessuser/pymdown-extensions #2">!2</a></p>'  # noqa: E501
        )

    def test_discussion_link(self):
        """Test discussion link."""

        self.check_markdown(
            'http://test.com/facelessuser/pymdown-extensions/discussions/2',
            '<p><a class="magiclink magiclink-test magiclink-discussion" href="http://test.com/facelessuser/pymdown-extensions/discussions/2" title="Test Discussion: facelessuser/pymdown-extensions #2">?2</a></p>'  # noqa: E501
        )

    def test_commit_link(self):
        """Test commit link."""

        self.check_markdown(
            'http://test.com/facelessuser/pymdown-extensions/commit/3f6b07a8eeaa9d606115758d90f55fec565d4e2a',
            '<p><a class="magiclink magiclink-test magiclink-commit" href="http://test.com/facelessuser/pymdown-extensions/commit/3f6b07a8eeaa9d606115758d90f55fec565d4e2a" title="Test Commit: facelessuser/pymdown-extensions@3f6b07a">3f6b07a</a></p>'  # noqa: E501
        )

    def test_compare_link(self):
        """Test compare link."""

        self.check_markdown(
            'http://test.com/facelessuser/pymdown-extensions/compare/e2ed7e0b3973f3f9eb7a26b8ef7ae514eebfe0d2...90b6fb8711e75732f987982cc024e9bb0111beac',
            '<p><a class="magiclink magiclink-test magiclink-compare" href="http://test.com/facelessuser/pymdown-extensions/compare/e2ed7e0b3973f3f9eb7a26b8ef7ae514eebfe0d2...90b6fb8711e75732f987982cc024e9bb0111beac" title="Test Compare: facelessuser/pymdown-extensions@e2ed7e0...90b6fb8">e2ed7e0...90b6fb8</a></p>'  # noqa: E501
        )

    def test_external_user(self):
        """Test external user in custom repo."""

        self.check_markdown(
            '@github:facelessuser',
            '<p><a class="magiclink magiclink-github magiclink-mention" href="https://github.com/facelessuser" title="GitHub User: facelessuser">@facelessuser</a></p>'  # noqa: E501
        )

        self.check_markdown(
            '@test:facelessuser',
            '<p><a class="magiclink magiclink-test magiclink-mention" href="http://test.com/facelessuser" title="Test User: facelessuser">@facelessuser</a></p>'  # noqa: E501
        )

    def test_custom_exclusions(self):
        """Inherit the provider's exclusions unless the custom host overrides them."""

        url = 'http://test.com/settings/profile'
        plain = f'<p><a href="{url}">{url}</a></p>'
        short = (
            f'<p><a class="magiclink magiclink-test magiclink-repository" href="{url}" '
            'title="Test Repository: settings/profile">settings/profile</a></p>'
        )
        for excludes, expected in (
            ({'gitlab': ['docs']}, plain),
            ({'github': []}, short),
            ({'test': []}, short)
        ):
            with self.subTest(excludes=excludes):
                config = {**self.extension_configs['pymdownx.magiclink'], 'shortener_user_exclude': excludes}
                self.assertEqual(
                    markdown.markdown(url, extensions=self.extension, extension_configs={'pymdownx.magiclink': config}),
                    expected
                )

    def test_bad_name(self):
        """Test bad name."""

        extension = [
            'pymdownx.magiclink',
            'pymdownx.saneheaders'
        ]

        extension_configs = {
            'pymdownx.magiclink': {
                'repo_url_shorthand': True,
                'repo_url_shortener': True,
                'user': 'facelessuser',
                'repo': 'pymdown-extensions',
                'provider': 'bad-name',
                'custom': {
                    'bad-name': {
                        'host': 'http://bad.com',
                        'label': 'Bad',
                        'type': 'github'
                    }
                }
            }
        }

        with self.assertRaises(ValueError):
            markdown.markdown('', extensions=extension, extension_configs=extension_configs)

class TestMagicLinkUserLabel(util.MdCase):
    """Test the custom `mention` label on shortened user links."""

    extension = [
        'pymdownx.magiclink',
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shortener': True,
            'labels': {'mention': 'Utilisateur'}
        }
    }

    def test_user_label(self):
        """Test that the `mention` label is used in the title of a shortened user link."""

        self.check_markdown(
            r'https://github.com/facelessuser',
            r'<p><a class="magiclink magiclink-github magiclink-mention" href="https://github.com/facelessuser" title="GitHub Utilisateur: facelessuser">@facelessuser</a></p>'  # noqa: E501
        )


class TestMagicLinkWarning(util.MdCase):
    """Test cases for social link shortener."""

    extension = [
        'pymdownx.magiclink'
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'social_url_shortener': True,
            'social_url_shorthand': True
        }
    }

    def test_deprecated_twitter(self):
        """Test deprecation warning."""

        with warnings.catch_warnings(record=True) as w:
            # Cause all warnings to always be triggered.

            # Trigger a warning.
            warnings.simplefilter("always")
            self.check_markdown(
                '@twitter:user',
                '<p><a class="magiclink magiclink-twitter magiclink-mention" href="https://twitter.com/user" title="Twitter User: user">@user</a></p>'  # noqa: E501
            )
            target = "The 'twitter' social provider has been deprecated, please use 'x' instead"
            for warn in w:
                if target in str(warn.message):
                    found = True
                    break
            # Verify some things
            self.assertTrue(len(w) == 1)
            self.assertTrue(issubclass(w[-1].category, DeprecationWarning))
            self.assertTrue(found)

    def test_deprecated_twitter_shortener(self):
        """Test shortener deprecation warning."""

        with warnings.catch_warnings(record=True) as w:
            # Cause all warnings to always be triggered.

            # Trigger a warning.
            warnings.simplefilter("always")
            self.check_markdown(
                'https://twitter.com/user',
                '<p><a class="magiclink magiclink-twitter magiclink-mention" href="https://twitter.com/user" title="Twitter User: user">@user</a></p>'  # noqa: E501
            )
            target = "The 'twitter' social provider has been deprecated, please use 'x' instead"
            for warn in w:
                if target in str(warn.message):
                    found = True
                    break
            # Verify some things
            self.assertTrue(len(w) == 1)
            self.assertTrue(issubclass(w[-1].category, DeprecationWarning))
            self.assertTrue(found)


class TestMagicLinkHttpShortener(util.MdCase):
    """Test that `http` links to the built-in providers are shortened like `https` links."""

    extension = [
        'pymdownx.magiclink',
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shortener': True,
            'social_url_shortener': True
        }
    }

    def test_http_issue(self):
        """Test shortening an `http` issue link."""

        self.check_markdown(
            r'http://github.com/facelessuser/pymdown-extensions/issues/1',
            r'<p><a class="magiclink magiclink-github magiclink-issue" href="http://github.com/facelessuser/pymdown-extensions/issues/1" title="GitHub Issue: facelessuser/pymdown-extensions #1">facelessuser/pymdown-extensions#1</a></p>'  # noqa: E501
        )

    def test_http_user(self):
        """Test shortening an `http` user link."""

        self.check_markdown(
            r'http://github.com/facelessuser',
            r'<p><a class="magiclink magiclink-github magiclink-mention" href="http://github.com/facelessuser" title="GitHub User: facelessuser">@facelessuser</a></p>'  # noqa: E501
        )

    def test_http_gitlab_and_bitbucket(self):
        """Test shortening `http` GitLab and Bitbucket links."""

        self.check_markdown(
            r'http://gitlab.com/pycqa/flake8-engine/-/issues/21',
            r'<p><a class="magiclink magiclink-gitlab magiclink-issue" href="http://gitlab.com/pycqa/flake8-engine/-/issues/21" title="GitLab Issue: pycqa/flake8-engine #21">pycqa/flake8-engine#21</a></p>'  # noqa: E501
        )
        self.check_markdown(
            r'http://bitbucket.org/user/repo/issues/3',
            r'<p><a class="magiclink magiclink-bitbucket magiclink-issue" href="http://bitbucket.org/user/repo/issues/3" title="Bitbucket Issue: user/repo #3">user/repo#3</a></p>'  # noqa: E501
        )

    def test_http_social(self):
        """Test shortening an `http` X link."""

        self.check_markdown(
            r'http://x.com/someuser',
            r'<p><a class="magiclink magiclink-x magiclink-mention" href="http://x.com/someuser" title="X User: someuser">@someuser</a></p>'  # noqa: E501
        )


class TestMagicLinkRepoTrailingSlash(util.MdCase):
    """Test shortening of repository links with a trailing slash."""

    extension = [
        'pymdownx.magiclink'
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shortener': True,
            'custom': {
                'test': {
                    'host': 'http://bucket.test.com',
                    'label': 'Test',
                    'type': 'bitbucket'
                }
            }
        }
    }

    def test_bitbucket(self):
        """Test that the slash is not part of the Bitbucket repository name."""

        self.check_markdown(
            r'https://bitbucket.org/user/repo/',
            r'<p><a class="magiclink magiclink-bitbucket magiclink-repository" href="https://bitbucket.org/user/repo/" title="Bitbucket Repository: user/repo">user/repo</a></p>'  # noqa: E501
        )

    def test_custom_bitbucket(self):
        """Test that the slash is not part of the repository name for a custom Bitbucket host."""

        self.check_markdown(
            r'http://bucket.test.com/user/repo/',
            r'<p><a class="magiclink magiclink-test magiclink-repository" href="http://bucket.test.com/user/repo/" title="Test Repository: user/repo">user/repo</a></p>'  # noqa: E501
        )

    def test_github_and_gitlab(self):
        """Test that GitHub and GitLab behave the same way."""

        self.check_markdown(
            r'https://github.com/user/repo/',
            r'<p><a class="magiclink magiclink-github magiclink-repository" href="https://github.com/user/repo/" title="GitHub Repository: user/repo">user/repo</a></p>'  # noqa: E501
        )
        self.check_markdown(
            r'https://gitlab.com/user/repo/',
            r'<p><a class="magiclink magiclink-gitlab magiclink-repository" href="https://gitlab.com/user/repo/" title="GitLab Repository: user/repo">user/repo</a></p>'  # noqa: E501
        )


class TestMagicLinkHttpShortenerHideProtocol(util.MdCase):
    """Test `http` shortening when the protocol is hidden."""

    extension = [
        'pymdownx.magiclink',
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shortener': True,
            'hide_protocol': True
        }
    }

    def test_http_issue_hide_protocol(self):
        """Test shortening an `http` issue link with `hide_protocol`."""

        self.check_markdown(
            r'http://github.com/facelessuser/pymdown-extensions/issues/1',
            r'<p><a class="magiclink magiclink-github magiclink-issue" href="http://github.com/facelessuser/pymdown-extensions/issues/1" title="GitHub Issue: facelessuser/pymdown-extensions #1">facelessuser/pymdown-extensions#1</a></p>'  # noqa: E501
        )

    def test_mixed_case_protocol(self):
        """Hiding the protocol should not prevent shortening when its case varies."""

        for url, source in (
            ('HTTP://github.com/user/repo/issues/1', '{}'),
            ('HtTpS://github.com/user/repo/issues/1', '<{}>')
        ):
            with self.subTest(url=url):
                self.check_markdown(
                    source.format(url),
                    f'<p><a class="magiclink magiclink-github magiclink-issue" href="{url}" '
                    'title="GitHub Issue: user/repo #1">user/repo#1</a></p>'
                )

    def test_http_www_hide_protocol(self):
        """Test shortening an explicit `http://www.` link with `hide_protocol`."""

        self.check_markdown(
            r'http://www.github.com/facelessuser/pymdown-extensions/issues/1',
            r'<p><a class="magiclink magiclink-github magiclink-issue" href="http://www.github.com/facelessuser/pymdown-extensions/issues/1" title="GitHub Issue: facelessuser/pymdown-extensions #1">facelessuser/pymdown-extensions#1</a></p>'  # noqa: E501
        )

    def test_bare_www_hide_protocol(self):
        """Test that a bare `www.` link is not shortened with `hide_protocol`."""

        self.check_markdown(
            r'www.github.com/facelessuser/pymdown-extensions/issues/1',
            r'<p><a href="http://www.github.com/facelessuser/pymdown-extensions/issues/1">www.github.com/facelessuser/pymdown-extensions/issues/1</a></p>'
        )


class TestMagicLinkRepoQueryFragment(util.MdCase):
    """Test repository links with a query or fragment."""

    extension = [
        'pymdownx.magiclink'
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shortener': True,
            'custom': {
                'test': {
                    'host': 'http://test.com',
                    'label': 'Test',
                    'type': 'github'
                }
            }
        }
    }

    def check_not_shortened(self, link):
        """Check that the link is left as it is."""

        self.check_markdown(link, f'<p><a href="{link}">{link}</a></p>')

    def test_query(self):
        """Test that a query is not treated as part of the repository name."""

        self.check_not_shortened('https://github.com/user/repo?tab=readme-ov-file')
        self.check_not_shortened('https://gitlab.com/user/repo?ref_type=heads')
        self.check_not_shortened('https://bitbucket.org/user/repo?at=main')

    def test_fragment(self):
        """Test that a fragment is not treated as part of the repository name."""

        self.check_not_shortened('https://github.com/user/repo#installation')
        self.check_not_shortened('https://gitlab.com/user/repo#installation')
        self.check_not_shortened('https://bitbucket.org/user/repo#installation')

    def test_custom(self):
        """Test custom providers."""

        self.check_not_shortened('http://test.com/user/repo?tab=readme-ov-file')
        self.check_not_shortened('http://test.com/user/repo#installation')

    def test_bitbucket_title(self):
        """Test that a query or fragment is not treated as part of an issue or pull request title."""

        self.check_not_shortened('https://bitbucket.org/user/repo/issues/3/title#comment-9')
        self.check_not_shortened('https://bitbucket.org/user/repo/issues/3/title?x=1')
        self.check_not_shortened('https://bitbucket.org/user/repo/pull-requests/3/title#comment-9')
        self.check_not_shortened('https://bitbucket.org/user/repo/pull-requests/3/diff#chg-a.py')

    def test_issue_in_query(self):
        """Test that a query that looks like an issue is not treated as part of the repository name."""

        self.check_not_shortened('https://github.com/user/repo?q=a/issues/3')
        self.check_not_shortened('https://gitlab.com/user/repo?q=a/issues/3')
        self.check_not_shortened('https://bitbucket.org/user/repo?q=a/issues/3')
        self.check_not_shortened('http://test.com/user/repo?q=a/issues/3')

    def test_bitbucket(self):
        """Test that Bitbucket titles, and compare links that require a fragment, are still shortened."""

        self.check_markdown(
            r'https://bitbucket.org/user/repo/issues/3/title',
            r'<p><a class="magiclink magiclink-bitbucket magiclink-issue" href="https://bitbucket.org/user/repo/issues/3/title" title="Bitbucket Issue: user/repo #3">user/repo#3</a></p>'  # noqa: E501
        )
        self.check_markdown(
            r'https://bitbucket.org/user/repo/pull-requests/3/title/diff',
            r'<p><a class="magiclink magiclink-bitbucket magiclink-pull" href="https://bitbucket.org/user/repo/pull-requests/3/title/diff" title="Bitbucket Pull Request: user/repo #3">user/repo!3</a></p>'  # noqa: E501
        )
        self.check_markdown(
            r'https://bitbucket.org/user/repo/branches/compare/bbbbbbb..aaaaaaa#diff',
            r'<p><a class="magiclink magiclink-bitbucket magiclink-compare" href="https://bitbucket.org/user/repo/branches/compare/bbbbbbb..aaaaaaa#diff" title="Bitbucket Compare: user/repo@aaaaaaa...bbbbbbb">user/repo@aaaaaaa...bbbbbbb</a></p>'  # noqa: E501
        )

    def test_repo(self):
        """Test that a link to just the repository is still shortened."""

        self.check_markdown(
            r'https://github.com/user/repo',
            r'<p><a class="magiclink magiclink-github magiclink-repository" href="https://github.com/user/repo" title="GitHub Repository: user/repo">user/repo</a></p>'  # noqa: E501
        )


class TestMagicLinkHttpShortenerInternal(util.MdCase):
    """Test that links to the specified user and repository are internal regardless of `http` and `www.`."""

    extension = [
        'pymdownx.magiclink',
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shortener': True,
            'user': 'facelessuser',
            'repo': 'pymdown-extensions'
        }
    }

    def test_my_repo(self):
        """Test links to the specified repository."""

        for base in ('https://', 'http://', 'https://www.', 'http://www.'):
            with self.subTest(base=base):
                self.check_markdown(
                    f'{base}github.com/facelessuser/pymdown-extensions/issues/1',
                    f'<p><a class="magiclink magiclink-github magiclink-issue" href="{base}github.com/facelessuser/pymdown-extensions/issues/1" title="GitHub Issue: facelessuser/pymdown-extensions #1">#1</a></p>'  # noqa: E501
                )

    def test_my_user(self):
        """Test links to another repository of the specified user."""

        for base in ('https://', 'http://', 'https://www.', 'http://www.'):
            with self.subTest(base=base):
                self.check_markdown(
                    f'{base}github.com/facelessuser/Rummage/issues/1',
                    f'<p><a class="magiclink magiclink-github magiclink-issue" href="{base}github.com/facelessuser/Rummage/issues/1" title="GitHub Issue: facelessuser/Rummage #1">Rummage#1</a></p>'  # noqa: E501
                )

    def test_mixed_case_host(self):
        """Match the configured repository and user regardless of host casing."""

        for repo, text in (('pymdown-extensions', '#1'), ('Rummage', 'Rummage#1')):
            with self.subTest(repo=repo):
                url = f'https://GitHub.com/facelessuser/{repo}/issues/1'
                self.check_markdown(
                    url,
                    f'<p><a class="magiclink magiclink-github magiclink-issue" href="{url}" '
                    f'title="GitHub Issue: facelessuser/{repo} #1">{text}</a></p>'
                )

    def test_other_user(self):
        """Test that links to other users and providers are not internal."""

        self.check_markdown(
            r'http://github.com/facelessuser2/pymdown-extensions/issues/1',
            r'<p><a class="magiclink magiclink-github magiclink-issue" href="http://github.com/facelessuser2/pymdown-extensions/issues/1" title="GitHub Issue: facelessuser2/pymdown-extensions #1">facelessuser2/pymdown-extensions#1</a></p>'  # noqa: E501
        )
        self.check_markdown(
            r'http://gitlab.com/facelessuser/pymdown-extensions/-/issues/1',
            r'<p><a class="magiclink magiclink-gitlab magiclink-issue" href="http://gitlab.com/facelessuser/pymdown-extensions/-/issues/1" title="GitLab Issue: facelessuser/pymdown-extensions #1">facelessuser/pymdown-extensions#1</a></p>'  # noqa: E501
        )

    def test_bare_www(self):
        """Test that a bare `www.` link is not shortened."""

        self.check_markdown(
            r'www.github.com/facelessuser/pymdown-extensions/issues/1',
            r'<p><a href="http://www.github.com/facelessuser/pymdown-extensions/issues/1">www.github.com/facelessuser/pymdown-extensions/issues/1</a></p>'
        )


class TestMagicLinkHttpCustomHideProtocol(util.MdCase):
    """Test `http` custom provider shortening when the protocol is hidden."""

    extension = [
        'pymdownx.magiclink',
    ]

    extension_configs = {
        'pymdownx.magiclink': {
            'repo_url_shortener': True,
            'hide_protocol': True,
            'custom': {
                'test': {
                    'host': 'http://test.com',
                    'label': 'Test',
                    'type': 'github'
                }
            }
        }
    }

    def test_custom_http(self):
        """Test shortening an `http` custom provider link with `hide_protocol`."""

        self.check_markdown(
            r'http://test.com/user/repo/issues/1',
            r'<p><a class="magiclink magiclink-test magiclink-issue" href="http://test.com/user/repo/issues/1" title="Test Issue: user/repo #1">user/repo#1</a></p>'  # noqa: E501
        )
