"""
General utilities.

MIT license.

Copyright (c) 2017 Isaac Muse <isaacmuse@gmail.com>
"""
from __future__ import annotations
from markdown import Markdown
from markdown.blockparser import BlockParser
import xml.etree.ElementTree as etree
from types import FrameType
import sys
import copy
import re
import html
from html.entities import html5
from urllib.request import pathname2url, url2pathname
from urllib.parse import quote, urlsplit
from functools import wraps
import warnings
from typing import Sequence, Callable, Any

if sys.platform.startswith('win'):
    _PLATFORM = "windows"
elif sys.platform == "darwin":  # pragma: no cover
    _PLATFORM = "osx"
else:
    _PLATFORM = "linux"

PY39 = (3, 9) <= sys.version_info
PY314 = (3, 14) <= sys.version_info

RE_ATTR_CHAR_REF = re.compile(r'&(?:#[0-9]+;?|#[xX][0-9a-fA-F]+;?|[a-zA-Z][a-zA-Z0-9]*[;=]?)')

# White space as defined by HTML
HTML_WS = r' \t\n\r\f'

# HTML attributes are matched the way browsers read them: they can be separated by `/` as well as white space, need no
# separator at all after a quoted value, and names and unquoted values can contain any character that does not end them.
# The lookaheads keep names and unquoted values from being split, so there is only one way to match a run of attributes.
# `name` and `value` are what opens the respective group. The pattern requires verbose mode.
_HTML_ATTR = r"""
(?:[{ws}/]+|(?<=["']))
{{name}}[^{ws}/>][^{ws}/>=]*(?![^{ws}/>=]))
(?:
    [{ws}]*=[{ws}]*
    (?:{{value}}"[^"]*"|'[^']*'|[^{ws}>"'][^{ws}>]*(?![^{ws}>]))|["'][^{ws}>]*(?![^{ws}>])|(?=>))
)?
""".format(ws=HTML_WS)

# For use within other patterns. A run of attributes can span anything up to a `>`, so to avoid scanning to the end of
# the content for every start of a tag, content after the last `>` should not be searched.
HTML_ATTR = _HTML_ATTR.format(name='(?:', value='(?:')

# For walking the attributes of a tag in order. `value` includes the quotes, if any, and is `None` if there is no value
# or if the value has an opening quote that is never closed.
RE_HTML_ATTR = re.compile(r'(?x)' + _HTML_ATTR.format(name='(?P<name>', value='(?P<value>'))

# HTML only ignores the case of ASCII letters in tag and attribute names
ASCII_LOWER = str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')

# Stop this many levels short of the recursion limit (the same margin Python Markdown uses)
RECURSION_MARGIN = 100


def ascii_lower(string: str) -> str:
    """Lower ASCII letters only."""

    return string.translate(ASCII_LOWER)


def nearing_depth_limit(parser: BlockParser, parent: etree.Element | None = None) -> bool:
    """
    Check if we are nearing the recursion limit, either on the call stack or in the element tree.

    Python Markdown's `nearing_recursion_limit` only considers the current call stack. Extensions that nest content
    without recursing (e.g. by tracking nested blocks or lists via state) can build an element tree that is deeper than
    the recursion limit even though the call stack stays shallow. The tree is later recursively walked by tree
    processors and the serializer, which will raise a `RecursionError` if it is too deep.

    Parsing is append only, so `parent` is always on the chain of last children from the root of the tree. We can
    determine the depth of the tree at `parent` by following that chain. Both the depth of the call stack and the
    depth of the tree are considered together, which is conservative as the tree gets walked from a shallower stack.
    """

    stack_depth = 0
    frame: FrameType | None = sys._getframe(1)
    while frame:
        stack_depth += 1
        frame = frame.f_back

    tree_depth = 0
    node = getattr(parser, 'root', None)
    while node is not None and node is not parent:
        tree_depth += 1
        node = node[-1] if len(node) else None

    return sys.getrecursionlimit() - (stack_depth + tree_depth) < RECURSION_MARGIN


class BlockSearch:
    r"""
    Search a block for a line, reusing the last result if only lines from the start of the block were removed.

    Python Markdown's header and rule processors handle one line and put the rest of the block back, so the same text is
    tested again and again. Searching all of it every time takes quadratic time.

    The pattern must start with `(?:^|\n)`, not use multi-line mode, and not look at anything before that. The result
    then only depends on the text: anything found in the remaining lines would have been found in the original block.
    """

    def __init__(self, pattern: re.Pattern[str]) -> None:
        """Initialize."""

        self.pattern = pattern
        self.reset()

    def reset(self) -> None:
        """Forget the last result."""

        self.text = ''
        self.match: re.Match[str] | None = None

    def search(self, text: str) -> tuple[re.Match[str] | None, int]:
        """Return the match, if any, and the offset to subtract from its positions to get positions in `text`."""

        offset = len(self.text) - len(text)
        if (
            offset > 0 and
            # The remaining text must start at the beginning of a line
            self.text[offset - 1] == '\n' and
            # What was found must not have been removed
            (self.match is None or self.match.start() >= offset) and
            self.text.endswith(text)
        ):
            return self.match, offset

        self.text = text
        self.match = self.pattern.search(text)
        return self.match, 0


def escape_attribute_quotes(value: Any) -> str:
    """Escape double quotes without re-encoding existing character references."""

    return str(value).replace('"', '&quot;')


def unescape_attribute(value: str) -> str:
    """
    Resolve character references the way a browser does in an attribute value.

    `html.unescape` follows the rules for text, where a legacy name is resolved even when it is only the start of a
    longer word: `&region=us` becomes `\u00aeion=us`. In an attribute, a name with no semicolon is left alone if it
    is followed by `=` or an alphanumeric character.
    """

    def replace(m: re.Match[str]) -> str:
        """Resolve numeric references and exact names."""

        ref = m.group(0)
        return html.unescape(ref) if ref.startswith('&#') or ref[1:] in html5 else ref

    return RE_ATTR_CHAR_REF.sub(replace, value)


def clamp(value: float, mn: float, mx: float) -> float:
    """Clamp the value to the given minimum and maximum."""

    if mn is not None and mx is not None:
        return max(min(value, mx), mn)
    elif mn is not None:
        return max(value, mn)
    elif mx is not None:
        return min(value, mx)
    else:
        return value


def is_win() -> bool:  # pragma: no cover
    """Is Windows."""

    return _PLATFORM == "windows"


def is_linux() -> bool:  # pragma: no cover
    """Is Linux."""

    return _PLATFORM == "linux"


def is_mac() -> bool:  # pragma: no cover
    """Is macOS."""

    return _PLATFORM == "osx"


RE_WIN_DRIVE_LETTER = re.compile(r"^[A-Za-z]$")
RE_WIN_DRIVE_PATH = re.compile(r"^[A-Za-z]:(?:\\.*)?$")
RE_URL = re.compile('(http|ftp)s?|data|mailto|tel|news')
RE_WIN_DEFAULT_PROTOCOL = re.compile(r"^///[A-Za-z]:(?:/.*)?$")
# Windows file URL that uses backslashes: `file://c:\path` or `file://\c:\path`
RE_WIN_FILE_BACKSLASH = re.compile(r'\s*file://(?=(?:[a-z]:)?\\)[^?#]*', re.IGNORECASE | re.ASCII)

# Browsers ignore C0 control characters and spaces around a URL
URL_STRIP = ''.join(chr(c) for c in range(0x21))
# A `%` that is not the start of a percent-encoded character
RE_STRAY_PERCENT = re.compile(r'%(?![0-9a-fA-F]{2})')


def url2path(path: str) -> str:
    """Path to URL."""

    return url2pathname(path)


def path2url(url: str) -> str:
    """URL to path."""

    path = pathname2url(url)
    # If on windows, replace the notation to use a default protocol `///` with nothing.
    if is_win() and RE_WIN_DEFAULT_PROTOCOL.match(path):
        path = path.replace('///', '', 1)
    if PY314:
        path = path.replace('///', '/')
    return path


def quote_url_path(path: str) -> str:
    """Quote what is not allowed in the path of a URL. What is already percent-encoded is left alone."""

    return quote(RE_STRAY_PERCENT.sub('%25', path), safe="/%:@!$&'()*+,;=")


def get_code_points(s: str) -> list[str]:
    """Get the Unicode code points."""

    return list(s)


def get_ord(c: str) -> int:
    """Get Unicode ord."""

    return ord(c)


def get_char(value: int) -> str:
    """Get the Unicode char."""

    return chr(value)


def escape_chars(md: Markdown, echrs: Sequence[str]) -> None:
    """
    Add chars to the escape list.

    Don't just append as it modifies the global list permanently.
    Make a copy and extend **that** copy so that only this Markdown
    instance gets modified.
    """

    escaped = copy.copy(md.ESCAPED_CHARS)
    for ec in echrs:
        if ec not in escaped:
            escaped.append(ec)
    md.ESCAPED_CHARS = escaped


def parse_url(url: str, unescape: bool = True) -> tuple[str, str, str, str, str, str, bool, bool]:
    """
    Parse the URL.

    Try to determine if the following is a file path or
    (as we will call anything else) a URL.

    We return it slightly modified and combine the path parts.

    We also assume if we see something like c:/ it is a Windows path.
    We don't bother checking if this **is** a Windows system, but
    'nix users really shouldn't be creating weird names like c: for their folder.

    Character references are resolved first. Disable `unescape` if this has already been done.

    Browsers do not treat `;` in a path as special, so it is left in the path. The path parameters are always empty and
    are only returned for compatibility.
    """

    is_url = False
    is_absolute = False
    unescaped = (unescape_attribute(url) if unescape else url).strip(URL_STRIP)

    # Python 3.16+ rejects backslashes after a colon in the network location as an invalid port,
    # so normalize them in Windows file URLs before parsing.
    win_file = RE_WIN_FILE_BACKSLASH.match(unescaped)
    if win_file:
        unescaped = win_file[0].replace('\\', '/') + unescaped[win_file.end():]

    scheme, netloc, path, query, fragment = urlsplit(unescaped)

    if RE_URL.match(scheme):
        # Clearly a URL
        is_url = True
    elif scheme == '' and netloc == '' and path == '':
        # Maybe just a URL fragment
        is_url = True
    elif scheme == 'file' and (RE_WIN_DRIVE_PATH.match(netloc)):
        # file://c:/path or file://c:\path
        path = '/' + (netloc + path).replace('\\', '/')
        netloc = ''
        is_absolute = True
    elif scheme == 'file':
        # file:///path
        is_absolute = True
    elif RE_WIN_DRIVE_LETTER.match(scheme):
        # c:/path
        path = '/{}:{}'.format(scheme, path.replace('\\', '/'))
        scheme = 'file'
        netloc = ''
        is_absolute = True
    elif scheme == '' and netloc != '':
        # //file/path
        path = '//' + netloc + path
        scheme = 'file'
        netloc = ''
        is_absolute = True
    elif scheme != '':
        # A non-file path or strange URL (`magnet:?xt=...`, `sms:+123`, etc.)
        is_url = True
    elif path.startswith(('/', '\\')):
        # /root path
        is_absolute = True

    return (scheme, netloc, path, '', query, fragment, is_url, is_absolute)


def deprecated(message: str, stacklevel: int = 2) -> Callable[..., Any]:  # pragma: no cover
    """
    Raise a `DeprecationWarning` when wrapped function/method is called.

    Usage:

        @deprecated("This method will be removed in version X; use Y instead.")
        def some_method()"
            pass
    """

    def _wrapper(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def _deprecated_func(*args: Any, **kwargs: Any) -> Any:
            warnings.warn(
                f"'{func.__name__}' is deprecated. {message}",
                category=DeprecationWarning,
                stacklevel=stacklevel
            )
            return func(*args, **kwargs)
        return _deprecated_func
    return _wrapper


def warn_deprecated(message: str, stacklevel: int = 2) -> None:  # pragma: no cover
    """Warn deprecated."""

    warnings.warn(
        message,
        category=DeprecationWarning,
        stacklevel=stacklevel
    )
