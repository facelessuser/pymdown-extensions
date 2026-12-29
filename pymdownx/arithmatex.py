r"""
Arithmatex.

pymdownx.arithmatex
Extension that preserves the following for MathJax use:

```
$Equation$, \(Equation\)

$$
  Display Equations
$$

\[
  Display Equations
\]

\begin{align}
  Display Equations
\end{align}
```

and `$Inline MathJax Equations$`

Inline and display equations are converted to scripts tags. You can optionally generate previews.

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
from markdown.inlinepatterns import InlineProcessor
from markdown.blockprocessors import BlockProcessor
from markdown import util as md_util
from functools import partial
import xml.etree.ElementTree as etree
from . import util
import re

# Inline escapes and openers. The content and closer of an opener are found by `InlineArithmatexPattern.find_close`.
RE_SMART_DOLLAR_INLINE = r'(?:(?<!\\)(?P<dollar_escapes>(?:\\{2})+)(?=\$)|(?<!\\)(?P<dollar>\$)(?!\s))'
RE_DOLLAR_INLINE = r'(?:(?<!\\)(?P<dollar_escapes>(?:\\{2})+)(?=\$)|(?<!\\)(?P<dollar>\$))'
RE_BRACKET_INLINE = r'(?:(?<!\\)(?P<round_escapes>(?:\\{2})+?)(?=\\\()|(?<!\\)(?P<round>\\\())'

# Inline content: as much as an opener can contain. A closer is only valid directly after it.
RE_DOLLAR_CONTENT = re.compile(r'(?:\\.|[^\\$\x02\x03])*+', re.DOTALL)
RE_BRACKET_CONTENT = re.compile(r'(?:\\[^)]|[^\\\x02\x03])*+', re.DOTALL)
RE_SPACE = re.compile(r'\s')

RE_DOLLAR_BLOCK = r'(?P<dollar>[$]{2})(?P<math>((?:\\.|[^\\])+?))(?P=dollar)'
RE_TEX_BLOCK = r'(?P<math2>\\begin\{(?P<env>[a-z]+\*?)\}(?:\\.|[^\\])+?\\end\{(?P=env)\})'
RE_BRACKET_BLOCK = r'\\\[(?P<math3>(?:\\[^\]]|[^\\])+?)\\\]'


def _escape(txt):
    """Basic html escaping."""

    txt = txt.replace('&', '&amp;')
    txt = txt.replace('<', '&lt;')
    txt = txt.replace('>', '&gt;')
    txt = txt.replace('"', '&quot;')
    return txt


def _inline_mathjax_format(math, language='math', class_name='arithmatex', md=None, tag='span', preview=False):
    """Inline math formatter."""

    el = etree.Element(tag, {'class': 'arithmatex'})
    if preview:
        pre = etree.SubElement(el, 'span', {'class': 'MathJax_Preview'})
        pre.text = md_util.AtomicString(_escape(math))
    script = etree.SubElement(el, 'script', {'type': 'math/tex'})
    script.text = md_util.AtomicString(_escape(math))
    return el


def _inline_generic_format(math, language='math', class_name='arithmatex', md=None, wrap='\\({}\\)', tag='span'):
    """Inline generic formatter."""

    el = etree.Element(tag, {'class': class_name})
    el.text = md_util.AtomicString(wrap.format(math))
    return el


def arithmatex_inline_format(**kwargs):
    """Specify which type of formatter you want and the wrapping tag."""

    mode = kwargs.get('mode', 'generic')
    tag = kwargs.get('tag', 'span')
    preview = kwargs.get('preview', False)

    if mode == 'generic':
        return partial(_inline_generic_format, tag=tag)
    elif mode == 'mathjax':
        return partial(_inline_mathjax_format, preview=preview)


def _fence_mathjax_format(
    math, language='math', class_name='arithmatex', options=None, md=None, preview=False, tag="div", **kwargs
):
    """Block math formatter."""

    text = f'<{tag} class="arithmatex">\n'
    if preview:
        text += (
            '<div class="MathJax_Preview">\n' +
            _escape(math) +
            '\n</div>\n'
        )

    text += (
        '<script type="math/tex; mode=display">\n' +
        _escape(math) +
        '\n</script>\n'
    )
    text += '</div>'

    return text


def _fence_generic_format(
    math, language='math', class_name='arithmatex', options=None, md=None, wrap='\\[\n{}\n\\]', tag='div', **kwargs
):
    """Generic block formatter."""

    classes = kwargs['classes']
    id_value = kwargs['id_value']
    attrs = kwargs['attrs']

    classes.insert(0, class_name)

    id_value = f' id="{util.escape_attribute_quotes(id_value)}"' if id_value else ''
    classes = ' class="{}"'.format(util.escape_attribute_quotes(' '.join(classes)))
    attrs = ' ' + ' '.join(f'{k}="{util.escape_attribute_quotes(v)}"' for k, v in attrs.items()) if attrs else ''

    return f'<{tag}{id_value}{classes}{attrs}>{wrap.format(_escape(math))}</{tag}>'


def arithmatex_fenced_format(**kwargs):
    """Specify which type of formatter you want and the wrapping tag."""

    mode = kwargs.get('mode', 'generic')
    tag = kwargs.get('tag', 'div')
    preview = kwargs.get('preview', False)

    if mode == 'generic':
        return partial(_fence_generic_format, tag=tag)
    elif mode == 'mathjax':
        return partial(_fence_mathjax_format, tag=tag, preview=preview)



def _validate_wrap(name, wrap):
    """Return the wrap as an (open, close) pair, rejecting anything else with a clear error."""

    if not isinstance(wrap, (list, tuple)) or len(wrap) != 2 or not all(isinstance(part, str) for part in wrap):
        raise ValueError(f"{name} must be a list of two strings ['open', 'close'], got {wrap!r}")
    return wrap

class InlineArithmatexPattern(InlineProcessor):
    """Arithmatex inline pattern handler."""

    ESCAPED_BSLASH = '{}{}{}'.format(md_util.STX, ord('\\'), md_util.ETX)

    def __init__(self, pattern, config):
        """Initialize."""

        # Generic setup
        self.generic = config.get('generic', False)
        wrap = _validate_wrap('tex_inline_wrap', config.get('tex_inline_wrap', ["\\(", "\\)"]))
        self.wrap = (
            wrap[0].replace('{', '{{').replace('}', '}}') + '{}' + wrap[1].replace('{', '{{').replace('}', '}}')
        )
        self.inline_tag = config.get('inline_tag', 'span')

        # Default setup
        self.preview = config.get('preview', True)
        self.smart_dollar = config.get('smart_dollar', True)

        # For each opener type, the last failed search for a closer: `(data, start, stop)`.
        self.unclosed = {}
        InlineProcessor.__init__(self, pattern)

    def find_close(self, data, start, opener):
        r"""
        Find the closer for inline math content starting at `start`, returning the closer's index or -1.

        The content is matched up to the first place a closer could appear, and the closer must be there.

        This is intentionally not a single regular expression. Searching for a closer that does not exist fails only
        after scanning all the content that could precede it, and a regular expression repeats that scan for every
        opener. As `\(` is valid content for round math, a run of unclosed `\(` resulted in quadratic (or worse)
        time.

        Here, the content is matched once without backtracking. If no closer follows it, we record where the content
        stopped. A later opener that starts within that content is at a boundary of the same content, so its content
        stops in the same place and it can not be closed either.

        Python-Markdown creates a new `data` every time a match is replaced, but the text after the match does not
        change. A failed search is therefore still good for a new `data` if, measured from the end, the opener lands in
        the recorded content and everything from the opener on is the same. The opener must be part of the comparison:
        it guarantees that the content after it does not start in the middle of an escape. As this compares text and
        not just positions, a record left over from unrelated text can not give a wrong result.
        The comparison is needed at most once per replaced match and costs less than the copy Python-Markdown makes.
        """

        last = self.unclosed.get(opener)
        if last is not None:
            previous, first, stop = last
            offset = len(data) - len(previous)
            if first <= start - offset <= stop:
                if previous is data:
                    return -1
                index = start - len(opener)
                if previous[index - offset:] == data[index:]:
                    # Keep the record current so that the next openers in this `data` do not need a comparison.
                    self.unclosed[opener] = (data, start, stop + offset)
                    return -1

        if opener == '$':
            stop = RE_DOLLAR_CONTENT.match(data, start).end(0)
            closed = (
                stop > start and data.startswith('$', stop) and
                not (self.smart_dollar and RE_SPACE.match(data, stop - 1))
            )
        else:
            stop = RE_BRACKET_CONTENT.match(data, start).end(0)
            closed = stop > start and data.startswith('\\)', stop)

        if not closed:
            self.unclosed[opener] = (data, start, stop)
            return -1
        return stop

    def handleMatch(self, m, data):
        """Handle notations and switch them to something that will be more detectable in HTML."""

        # Handle escapes
        groups = m.groupdict()
        escapes = groups.get('dollar_escapes') or groups.get('round_escapes')
        if escapes:
            return escapes.replace('\\\\', self.ESCAPED_BSLASH), m.start(0), m.end(0)

        # Find the content and closer
        opener = m.group(0)
        start = m.end(0)
        end = self.find_close(data, start, opener)
        if end == -1:
            return None, None, None

        # Handle Tex, the closer is as long as the opener: `$` or `\)`
        math = data[start:end]
        end += len(opener)

        if self.generic:
            return _inline_generic_format(math, wrap=self.wrap, tag=self.inline_tag), m.start(0), end
        else:
            return _inline_mathjax_format(math, tag=self.inline_tag, preview=self.preview), m.start(0), end


class BlockArithmatexProcessor(BlockProcessor):
    """MathJax block processor to find $$MathJax$$ content."""

    def __init__(self, pattern, config, md):
        """Initialize."""

        # Generic setup
        self.generic = config.get('generic', False)
        wrap = _validate_wrap('tex_block_wrap', config.get('tex_block_wrap', ['\\[', '\\]']))
        self.wrap = (
            wrap[0].replace('{', '{{').replace('}', '}}') + '{}' + wrap[1].replace('{', '{{').replace('}', '}}')
        )
        self.block_tag = config.get('block_tag', 'div')

        # Default setup
        self.preview = config.get('preview', False)

        self.match = None
        self.pattern = re.compile(pattern)

        BlockProcessor.__init__(self, md.parser)

    def test(self, parent, block):
        """Return 'True' for future Python Markdown block compatibility."""

        self.match = self.pattern.match(block) if self.pattern is not None else None
        return self.match is not None

    def mathjax_output(self, parent, math):
        """Default MathJax output."""

        grandparent = parent
        parent = etree.SubElement(grandparent, self.block_tag, {'class': 'arithmatex'})
        if self.preview:
            preview = etree.SubElement(parent, 'div', {'class': 'MathJax_Preview'})
            preview.text = md_util.AtomicString(math)
        el = etree.SubElement(parent, 'script', {'type': 'math/tex; mode=display'})
        el.text = md_util.AtomicString(_escape(math))

    def generic_output(self, parent, math):
        """Generic output."""

        el = etree.SubElement(parent, self.block_tag, {'class': 'arithmatex'})
        el.text = md_util.AtomicString(self.wrap.format(_escape(math)))

    def run(self, parent, blocks):
        """Find and handle block content."""

        blocks.pop(0)

        groups = self.match.groupdict()
        math = groups.get('math', '')
        if not math:
            math = groups.get('math2', '')
        if not math:
            math = groups.get('math3', '')

        if self.generic:
            self.generic_output(parent, math)
        else:
            self.mathjax_output(parent, math)

        return True


class ArithmatexExtension(Extension):
    """Adds delete extension to Markdown class."""

    def __init__(self, *args, **kwargs):
        """Initialize."""

        self.config = {
            'tex_inline_wrap': [
                ["\\(", "\\)"],
                "Wrap inline content with the provided text ['open', 'close'] - Default: ['', '']"
            ],
            'tex_block_wrap': [
                ["\\[", "\\]"],
                "Wrap blick content with the provided text ['open', 'close'] - Default: ['', '']"
            ],
            "smart_dollar": [True, "Use Arithmatex's smart dollars - Default True"],
            "block_syntax": [
                ['dollar', 'square', 'begin'],
                'Enable block syntax: "dollar" ($$...$$), "square" (\\[...\\]), and '
                '"begin" (\\begin{env}...\\end{env}). - Default: ["dollar", "square", "begin"]'
            ],
            "inline_syntax": [
                ['dollar', 'round'],
                'Enable block syntax: "dollar" ($$...$$), "bracket" (\\(...\\)) '
                ' - Default: ["dollar", "round"]'
            ],
            'generic': [False, "Output in a generic format for non MathJax libraries - Default: False"],
            'preview': [
                True,
                "Insert a preview for scripts. - Default: False"
            ],
            'block_tag': ['div', "Specify wrapper tag - Default 'div'"],
            'inline_tag': ['span', "Specify wrapper tag - Default 'span'"]
        }

        super().__init__(*args, **kwargs)

    def extendMarkdown(self, md):
        """Extend the inline and block processor objects."""

        md.registerExtension(self)
        util.escape_chars(md, ['$'])

        config = self.getConfigs()

        # Inline patterns
        allowed_inline = set(config.get('inline_syntax', ['dollar', 'round']))
        smart_dollar = config.get('smart_dollar', True)
        inline_patterns = []
        if 'dollar' in allowed_inline:
            inline_patterns.append(RE_SMART_DOLLAR_INLINE if smart_dollar else RE_DOLLAR_INLINE)
        if 'round' in allowed_inline:
            inline_patterns.append(RE_BRACKET_INLINE)
        if inline_patterns:
            inline = InlineArithmatexPattern('(?:%s)' % '|'.join(inline_patterns), config)
            md.inlinePatterns.register(inline, 'arithmatex-inline', 189.9)

        # Block patterns
        allowed_block = set(config.get('block_syntax', ['dollar', 'square', 'begin']))
        block_pattern = []
        if 'dollar' in allowed_block:
            block_pattern.append(RE_DOLLAR_BLOCK)
        if 'square' in allowed_block:
            block_pattern.append(RE_BRACKET_BLOCK)
        if 'begin' in allowed_block:
            block_pattern.append(RE_TEX_BLOCK)
        if block_pattern:
            block = BlockArithmatexProcessor(r'(?s)^(?:%s)[ ]*$' % '|'.join(block_pattern), config, md)
            md.parser.blockprocessors.register(block, "arithmatex-block", 79.9)


def makeExtension(*args, **kwargs):
    """Return extension."""

    return ArithmatexExtension(*args, **kwargs)
