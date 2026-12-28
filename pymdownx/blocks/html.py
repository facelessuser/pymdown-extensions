"""HTML."""
import xml.etree.ElementTree as etree
from .block import Block, text_only, type_string_in
from ..blocks import BlocksExtension
from .. import util
import re

# Sub-patterns parts
# Whitespace
WS = r'(?:[ \t])'
# CSS escapes
CSS_ESCAPES = fr'(?:\\(?:[a-f0-9]{{1,6}}{WS}?+|[^\r\n\f]|$))'
# CSS Identifier
IDENT_START = r'[A-Za-z_\x80-\U0010ffff]'
IDENT_CHAR = r'[-0-9A-Za-z_\x80-\U0010ffff]'
# CSS Identifier
IDENTIFIER = fr'''
(?:(?:--|-?+(?:{IDENT_START}|{CSS_ESCAPES}))
(?:{IDENT_CHAR}|{CSS_ESCAPES})*+)
'''
# Value: quoted string or identifier
VALUE = fr'''
(?:"(?:\\.|[^\\"\r\n\f])*+"|'(?:\\.|[^\\'\r\n\f])*+'|{IDENTIFIER}++)
'''
# Attribute value comparison.
ATTR = fr'''
(?:{WS}*+(?P<cmp>=){WS}*+(?P<value>{VALUE}))?+
'''
# Selector patterns
# IDs (`#id`)
PAT_ID = fr'\#{IDENTIFIER}'
# Classes (`.class`)
PAT_CLASS = fr'\.{IDENTIFIER}'
# Attributes (`[attr]`, `[attr=value]`, etc.)
PAT_ATTR_OPEN = fr'\[{WS}*+'
PAT_ATTR_CLOSE = fr'{WS}*+\]'

RE_IDENT = re.compile(IDENTIFIER, flags=re.I | re.X)
RE_CSS_ESC = re.compile(fr'\\(?:([a-f0-9]{{1,6}}){WS}?|([^\r\n\f])|\Z)', flags=re.I)
# Characters an unescaped attribute name can't hold: the serializer writes names as they are
RE_BAD_ATTR_NAME = re.compile(r'[\s"\'<>/=\x00-\x1f]')
# Same for a tag name, which must also start with an ASCII letter or HTML does not treat it as a tag
RE_BAD_TAG_NAME = re.compile(r'^[^A-Za-z]|[\s"\'<>/=\x00-\x1f]')
RE_ID = re.compile(PAT_ID, flags=re.I | re.X)
RE_CLASS = re.compile(PAT_CLASS, flags=re.I | re.X)
RE_ATTR_OPEN = re.compile(PAT_ATTR_OPEN)
RE_ATTR_CLOSE = re.compile(PAT_ATTR_CLOSE)
RE_ATTR = re.compile(fr'{WS}*+(?P<attr_name>{IDENTIFIER}){ATTR}', flags=re.I | re.X)

ATTRIBUTES = {'id': RE_ID, 'class': RE_CLASS, 'attr': RE_ATTR_OPEN}
VALID_MODES = {'auto', 'inline', 'block', 'raw', 'html'}


def css_unescape(value):
    r"""
    Resolve CSS escapes (`\:`, `\31 `) the way a browser reads the selector.

    Unlike a browser, `STX` and `ETX` are replaced with `U+FFFD`. Python Markdown strips them from the source as it
    uses them to mark its placeholders, so an escape must not be able to reintroduce them.
    """

    def replace(m):
        if m.group(1):
            codepoint = int(m.group(1), 16)
            if (
                codepoint in (0x00, 0x02, 0x03)
                or codepoint > 0x10FFFF
                or 0xD800 <= codepoint <= 0xDFFF
            ):
                return '\ufffd'
            return chr(codepoint)
        return m.group(2) or '\ufffd'

    return RE_CSS_ESC.sub(replace, value)


def parse_selectors(selector, require_tag=True):
    """Parse the selector."""

    eol = len(selector)
    tag = None
    attrs = {}
    end = 0
    m = None

    if require_tag:
        m = RE_IDENT.match(selector)
        if m is None:
            raise ValueError('No defined tag')
        tag = util.ascii_lower(css_unescape(m.group(0)))
        if RE_BAD_TAG_NAME.search(tag):
            raise ValueError('Invalid tag name')
        end = m.end()

    found_id = False
    while end < eol:
        for atype, pat in ATTRIBUTES.items():
            m = pat.match(selector, end)
            if m is not None:
                if atype == 'id':
                    if not found_id:
                        attrs[atype] = css_unescape(m.group(0)[1:])
                        end = m.end()
                        found_id = True
                    else:
                        raise ValueError('Only one ID is allowed')
                elif atype == 'class':
                    if atype not in attrs:
                        attrs[atype] = [css_unescape(m.group(0)[1:])]
                    else:
                        attrs[atype].append(css_unescape(m.group(0)[1:]))
                    end = m.end()
                else:
                    start = m.end()
                    m2 = RE_ATTR.match(selector, start)
                    while m2:
                        name = util.ascii_lower(css_unescape(m2.group('attr_name')))
                        if RE_BAD_ATTR_NAME.search(name):
                            raise ValueError('Invalid attribute name')
                        value = m2.group('value')
                        if value is None:
                            value = name if name != 'class' else ''
                        else:
                            value = css_unescape(value[1:-1] if value.startswith(('"', "'")) else value)

                        if name == 'class':
                            value = [v for v in value.split(' ') if v]
                            if value:
                                if name in attrs:
                                    attrs[name].extend(value)
                                else:
                                    attrs[name] = value
                        else:
                            value = value
                            attrs[name] = value
                        start = m2.end()
                        m2 = RE_ATTR.match(selector, start)
                    m = RE_ATTR_CLOSE.match(selector, start)
                    if not m:
                        raise ValueError('Invalid selector')
                    end = m.end()

                break

        if m is None:
            raise ValueError('Invalid selector')

    if 'class' in attrs:
        attrs['class'] = ' '.join(sorted(attrs['class']))

    return tag, attrs


class HTML(Block):
    """
    HTML.

    Arguments (1 required):
    - HTML tag name

    Options:
    - `markdown` (string): specify how content inside the element should be treated:
      - `auto`: will automatically determine how an element's content should be handled.
      - `inline`: treat content as an inline element's content.
      - `block`: treat content as a block element's content.
      - `raw`: treat the content as raw content (atomic).

    Content:
    HTML element content.
    """

    NAME = 'html'
    ARGUMENT = True
    OPTIONS = {
        'markdown': ('auto', type_string_in(VALID_MODES))
    }

    def __init__(self, length, tracker, md, config):
        """Initialize."""

        self.markdown = None
        self.custom = {}
        for entry in config.get('custom'):
            mode = entry.get('mode', 'auto')
            self.custom[entry['tag']] = mode if mode in VALID_MODES else 'auto'
        super().__init__(length, tracker, md, config)

    @text_only
    def on_validate(self, parent):
        """Handle argument parsing."""

        try:
            self.tag, self.attr = parse_selectors(self.argument)
        except ValueError:
            return False

        return True

    def on_markdown(self):
        """Check if this is atomic."""

        mode = self.options['markdown']
        if mode == 'auto':
            mode = self.custom.get(self.tag, mode)

        if mode == 'html':
            mode = 'raw'
        return mode

    def on_create(self, parent):
        """Create the element."""

        # Create element
        return etree.SubElement(parent, self.tag, self.attr)

    def is_html(self, tag):
        """Does tag require no processing and no HTML escaping."""

        return tag.tag in ('script', 'style')

    def on_end(self, block):
        """On end event."""

        mode = self.options['markdown']
        if mode == 'auto':
            mode = self.custom.get(self.tag, mode)

        if (mode == 'auto' and self.is_html(block)) or mode == 'html':
            block.text = self.md.htmlStash.store(block.text)
        elif (mode == 'auto' and self.is_raw(block)) or mode == 'raw':
            block.text = self.md.htmlStash.store(self.html_escape(block.text))


class HTMLExtension(BlocksExtension):
    """HTML Blocks Extension."""

    def __init__(self, *args, **kwargs):
        """Initialize."""

        self.config = {
            "custom": [
                [],
                "Specify handling for custom blocks."
            ]
        }

        super().__init__(*args, **kwargs)

    def extendMarkdownBlocks(self, md, block_mgr):
        """Extend Markdown blocks."""

        block_mgr.register(HTML, self.getConfigs())


def makeExtension(*args, **kwargs):
    """Return extension."""

    return HTMLExtension(*args, **kwargs)
