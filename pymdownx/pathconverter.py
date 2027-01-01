"""
Path Converter.

pymdownx.pathconverter
An extension for Python Markdown.

An extension to covert tag paths to relative or absolute:

Given an absolute base and a target relative path, this extension searches for file
references that are relative and converts them to a path relative
to the base path.

-or-

Given an absolute base path, this extension searches for file
references that are relative and converts them to absolute paths.

MIT license.

Copyright (c) 2014 - 2017 Isaac Muse <isaacmuse@gmail.com>

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions
of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED
TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL
THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF
CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.
"""
from markdown import Extension
from markdown.postprocessors import Postprocessor
from . import util
import os
import posixpath
import re
from html import escape
from urllib.parse import unquote, urlunsplit

RE_TAG_HTML = r'''(?xusi)
    (?:
        (?P<avoid>
            (?P<script_open><\s*(?P<script_name>script|style))(?=[ \t\n\r\f/>])
            (?P<script_attr>(?:{attr})*)
            (?:
                (?P<script_self_close>[ \t\n\r\f/]*/>)|
                (?P<script_close>[ \t\n\r\f/]*>).*?(?:</\s*(?P=script_name)\s*>|\Z)
            )|
            <!--[\s\S]*?(?:-->|\Z)
        )|
        (?P<open><\s*(?P<tag>(?:%s)))
        (?P<attr>(?:{attr})*)
        (?P<close>[ \t\n\r\f/]*>)
    )
    '''.format(attr=util.HTML_ATTR)


# A `.` or `..` segment, which browsers also recognize if percent-encoded
RE_DOT_SEGMENT = re.compile(r'(?i)(?<![^/])(?:\.|%2e){1,2}(?![^/])')


def is_directory(path):
    """Check if the normalized link path ends with a separator or a dot segment."""

    return path.rpartition('/')[2] in ('', '.', '..')


def normalize_link(path):
    """
    Normalize the path of a link, but keep it as a URL.

    Links are never decoded to a file path and encoded again as that can change where they point: `a%2Fb` is not `a/b`.
    """

    if util.is_win():
        path = path.replace('\\', '/')
    return RE_DOT_SEGMENT.sub(lambda m: re.sub('(?i)%2e', '.', m.group(0)), util.quote_url_path(path))


def join_url(base_path, path):
    """Join the normalized link path to the base file path. The base's drive, if any, is returned separately."""

    drive, root = os.path.splitdrive(os.path.normpath(base_path))
    # `splitdrive` consumes the entire UNC share, leaving no separator for the link.
    if drive and not root and os.path.isabs(drive):
        root = os.sep
    return drive, posixpath.normpath(posixpath.join(util.path2url(root), path))


def split_segments(path):
    """Split the URL path into segments."""

    return [segment for segment in path.split('/') if segment]


def relative_url(path, start, directory):
    """Get the URL path relative to the start, comparing segments the way the file system does."""

    segments = split_segments(path)
    start_segments = split_segments(start)
    # Only directories can be shared. A link to /guide from /guide/ needs ../guide, not a dot.
    directories = segments if directory else segments[:-1]
    common = 0
    for s1, s2 in zip(directories, start_segments, strict=False):
        if os.path.normcase(unquote(s1)) != os.path.normcase(unquote(s2)):
            break
        common += 1

    relative = ['..'] * (len(start_segments) - common) + segments[common:]
    # Ensure a `:` in the first segment is not mistaken for the end of a scheme
    if not relative or ':' in relative[0]:
        relative.insert(0, '.')
    return '/'.join(relative)


def build_url(original, scheme, netloc, path, query, fragment):
    """Build the converted URL, escaped for use in an attribute, from its parts and the original, unescaped URL."""

    # An empty query or fragment is dropped when parsing, so check the original to see if there was one.
    start, has_fragment, _ = original.partition('#')
    url = urlunsplit((scheme, netloc, path, query, ''))
    if not query and start.endswith('?'):
        url += '?'
    if has_fragment:
        url += '#' + fragment
    return escape(url, quote=True)


def repl_relative(m, base_path, relative_path):
    """Replace path with relative path."""

    link = m.group(0)
    path = m.group('value')
    name = link[:-len(path)]
    if path[0] in ("'", '"'):
        path = path[1:-1]

    try:
        original = util.unescape_attribute(path).strip(util.URL_STRIP)
        scheme, netloc, path, _, query, fragment, is_url, is_absolute = util.parse_url(original, unescape=False)

        if (not is_absolute and not is_url):
            path = normalize_link(path)
            directory = is_directory(path)
            drive, path = join_url(os.path.abspath(base_path), path)
            start_drive, start = join_url(os.path.abspath(relative_path), '')
            # There is no relative path between different drives
            if os.path.normcase(drive) == os.path.normcase(start_drive):
                path = relative_url(path, start, directory)
                if directory:
                    path += '/'
                link = '{}"{}"'.format(
                    name,
                    build_url(original, scheme, netloc, path, query, fragment)
                )
    except Exception:  # pragma: no cover
        # Parsing crashed and burned; no need to continue.
        pass

    return link


def repl_absolute(m, base_path, file_scheme):
    """Replace path with absolute path."""

    link = m.group(0)
    path = m.group('value')
    name = link[:-len(path)]
    if path[0] in ("'", '"'):
        path = path[1:-1]

    try:
        original = util.unescape_attribute(path).strip(util.URL_STRIP)
        scheme, netloc, path, _, query, fragment, is_url, is_absolute = util.parse_url(original, unescape=False)

        if (not is_absolute and not is_url):
            path = normalize_link(path)
            directory = is_directory(path)
            drive, path = join_url(base_path, path)
            path = util.path2url(drive) + path
            if directory and not path.endswith('/'):
                path += '/'
            if file_scheme:
                if not path.startswith('/'):
                    path = '/' + path
                link = '{}"{}"'.format(
                    name,
                    build_url(original, "file", netloc, path, query, fragment)
                )
            else:
                start = '/' if not path.startswith('/') else ''
                link = '{}"{}{}"'.format(
                    name,
                    start,
                    build_url(original, scheme, netloc, path, query, fragment)
                )
    except Exception:  # pragma: no cover
        # Parsing crashed and burned; no need to continue.
        pass

    return link


def repl(m, base_path, rel_path=None, file_scheme=None, tags=()):
    """Replace."""

    if m.group('avoid'):
        tag = m.group('avoid')
        # Content of `script` and `style` tags and comments is not parsed, but the attributes
        # of the `script` or `style` tag itself are if they are one of the specified tags.
        if m.group('script_attr') is not None and m.group('script_name').lower() in tags:
            close = m.group('script_self_close') or m.group('script_close')
            start = len(m.group('script_open')) + len(m.group('script_attr')) + len(close)
            tag = (
                m.group('script_open') +
                convert_attrs(m.group('script_attr'), base_path, rel_path, file_scheme) +
                close +
                tag[start:]
            )
    else:
        tag = m.group('open')
        tag += convert_attrs(m.group('attr'), base_path, rel_path, file_scheme)
        tag += m.group('close')
    return tag


def convert_attrs(attrs, base_path, rel_path=None, file_scheme=None):
    """Convert the `href` and `src` attributes."""

    def convert(m):
        """Convert the attribute if it is a link with a value."""

        if not m.group('value') or m.group('name').lower() not in ('href', 'src'):
            return m.group(0)
        if rel_path is None:
            return repl_absolute(m, base_path, file_scheme)
        return repl_relative(m, base_path, rel_path)

    # Walk the attributes in order so that only real `href`/`src` attributes are converted
    # and never something that merely looks like one inside another attribute's value.
    return util.RE_HTML_ATTR.sub(convert, attrs)


class PathConverterPostprocessor(Postprocessor):
    """Post process to find tag lings to convert."""

    def run(self, text):
        """Find and convert paths."""

        basepath = self.config['base_path']
        relativepath = self.config['relative_path']
        absolute = bool(self.config['absolute'])
        filescheme = bool(self.config['file_scheme'])
        tag_names = self.config['tags'].split()
        tags = re.compile(RE_TAG_HTML % '|'.join(tag_names))
        tag_set = frozenset(t.lower() for t in tag_names)
        # There are no tags after the last `>`, see `HTML_ATTR`
        limit = text.rfind('>') + 1
        if not absolute and basepath and relativepath:
            text = tags.sub(
                lambda m: repl(m, basepath, rel_path=relativepath, tags=tag_set),
                text[:limit]
            ) + text[limit:]
        elif absolute and basepath:
            text = tags.sub(
                lambda m: repl(m, basepath, file_scheme=filescheme, tags=tag_set),
                text[:limit]
            ) + text[limit:]
        return text


class PathConverterExtension(Extension):
    """PathConverter extension."""

    def __init__(self, *args, **kwargs):
        """Initialize."""

        self.config = {
            'base_path': ["", "Base path used to find files - Default: \"\""],
            'relative_path': ["", "Path that files will be relative to (not needed if using absolute) - Default: \"\""],
            'absolute': [False, "Paths are absolute by default; disable for relative - Default: False"],
            'tags': ["img script a link", "tags to convert src and/or href in - Default: 'img scripts a link'"],
            'file_scheme': [False, "Use file:// scheme for absolute paths - Default: False"],
        }

        super().__init__(*args, **kwargs)

    def extendMarkdown(self, md):
        """Add post processor to Markdown instance."""

        rel_path = PathConverterPostprocessor(md)
        rel_path.config = self.getConfigs()
        md.postprocessors.register(rel_path, "path-converter", 2)
        md.registerExtension(self)


def makeExtension(*args, **kwargs):
    """Return extension."""

    return PathConverterExtension(*args, **kwargs)
