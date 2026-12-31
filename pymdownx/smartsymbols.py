"""
Smart Symbols.

pymdownx.smartsymbols
Really simple plugin to add support for:
  copyright, trademark, and registered symbols
  plus/minus, not equal, arrows via:

    copyright  = `(c)`
    trademark  = `(tm)`
    registered = `(r)`
    plus/minus = `+/-`
    care/of    = `c/o`
    fractions  = `1/2` etc.
        (only certain available unicode fractions)
    arrows:
        left   = `<--`
        right  = `-->`
        both   = `<-->`
    not equal  = `=/=`
       (maybe this could be =/= in the future as this might be more
        intuitive to non-programmers)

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
import re
from markdown import Extension
from markdown.treeprocessors import Treeprocessor
from markdown.util import AtomicString

RE_TRADE = ("smart-trademark", r'\(tm\)', r'&trade;')
RE_COPY = ("smart-copyright", r'\(c\)', r'&copy;')
RE_REG = ("smart-registered", r'\(r\)', r'&reg;')
RE_PLUSMINUS = ("smart-plus-minus", r'\+/-', r'&plusmn;')
RE_NOT_EQUAL = ("smart-not-equal", r'=/=', r'&ne;')
RE_CARE_OF = ("smart-care-of", r'\bc/o\b', r'&#8453;')
# After a thousands separator, the last group can start with zeros: `1,000th`, `10,001st`.
RE_ORDINAL_NUMBERS = (
    "smart-ordinal-numbers",
    r'''(?x)
    \b
    (?P<leading>(?:(?<=[0-9],)[0-9]{2}|[1-9][0-9]*)?)
    (?P<tail>(?<=1)(?:1|2|3)th|(?<!1)1st|(?<!1)2nd|(?<!1)3rd|[04-9]th)
    \b
    ''',
    lambda m: '{}{}<sup>{}</sup>'.format(
        m.group('leading') if m.group('leading') else '',
        m.group('tail')[:-2], m.group('tail')[1:]
    )
)
RE_ARROWS = (
    "smart-arrows",
    r'(?P<arrows>\<-{2}\>|(?<!-)-{2}\>|\<-{2}(?!-))',
    lambda m: ARR[m.group('arrows')]
)
# Fractions must stand alone and not be part of a larger number, path, or identifier:
# - They cannot touch an ASCII letter, digit, `_`, or `/`. Only ASCII letters are considered as some languages, such as
#   Chinese and Japanese, do not put spaces between words.
# - They cannot be joined to something by `.`, `,`, or `:`. After the fraction, these only join if followed by an ASCII
#   letter, digit, or `_`, otherwise they are just normal punctuation.
RE_FRACTIONS = (
    "smart-fractions",
    r'''(?x)
    (?<![\dA-Za-z_/.,:])
    (?P<fractions>1/4|1/2|3/4|1/3|2/3|1/5|2/5|3/5|4/5|1/6|5/6|1/8|3/8|5/8|7/8)
    (?![\dA-Za-z_/]|[.,:][\dA-Za-z_])
    ''',
    lambda m: FRAC[m.group('fractions')]
)

REPL = {
    'trademark': RE_TRADE,
    'copyright': RE_COPY,
    'registered': RE_REG,
    'plusminus': RE_PLUSMINUS,
    'arrows': RE_ARROWS,
    'notequal': RE_NOT_EQUAL,
    'fractions': RE_FRACTIONS,
    'ordinal_numbers': RE_ORDINAL_NUMBERS,
    'care_of': RE_CARE_OF
}

FRAC = {
    "1/4": "&frac14;",
    "1/2": "&frac12;",
    "3/4": "&frac34;",
    "1/3": "&#8531;",
    "2/3": "&#8532;",
    "1/5": "&#8533;",
    "2/5": "&#8534;",
    "3/5": "&#8535;",
    "4/5": "&#8536;",
    "1/6": "&#8537;",
    "5/6": "&#8538;",
    "1/8": "&#8539;",
    "3/8": "&#8540;",
    "5/8": "&#8541;",
    "7/8": "&#8542;"
}

ARR = {
    '-->': "&rarr;",
    '<--': "&larr;",
    '<-->': "&harr;"
}


class SmartSymbolsTreeprocessor(Treeprocessor):
    """
    Replace symbols in the text of the tree.

    Symbols are only ever replaced with stashed HTML, so each pattern is applied to a given text in one pass. Python
    Markdown's `InlineProcessor` rebuilds the entire text for every match, which is slow when a text has many symbols.
    """

    def __init__(self, md):
        """Initialize."""

        super().__init__(md)
        self.patterns = []

    def add(self, pattern, replace):
        """Add a pattern and its replacement, patterns are applied in the order they are added."""

        self.patterns.append((re.compile(pattern), replace))

    def replace(self, text):
        """Replace all symbols in the text with placeholders."""

        # Things like code and automatic links are atomic and should not be altered
        if not text or isinstance(text, AtomicString):
            return text

        for pattern, replace in self.patterns:
            text = pattern.sub(
                lambda m, replace=replace: self.md.htmlStash.store(
                    m.expand(replace(m) if callable(replace) else replace)
                ),
                text
            )
        return text

    def run(self, root):
        """Replace symbols in all elements under the root."""

        for el in root.iter():
            if el is not root:
                el.text = self.replace(el.text)
                el.tail = self.replace(el.tail)


class SmartSymbolsExtension(Extension):
    """Smart Symbols extension."""

    def __init__(self, *args, **kwargs):
        """Setup config of which symbols are enabled."""

        self.config = {
            'trademark': [True, 'Trademark'],
            'copyright': [True, 'Copyright'],
            'registered': [True, 'Registered'],
            'plusminus': [True, 'Plus/Minus'],
            'arrows': [True, 'Arrows'],
            'notequal': [True, 'Not Equal'],
            'fractions': [True, 'Fractions'],
            'ordinal_numbers': [True, 'Ordinal Numbers'],
            'care_of': [True, 'Care/of']
        }
        super().__init__(*args, **kwargs)

    def extendMarkdown(self, md):
        """Add the tree processor with the enabled symbols."""

        configs = self.getConfigs()
        processor = SmartSymbolsTreeprocessor(md)

        for k, v in REPL.items():
            if configs[k]:
                processor.add(v[1], v[2])

        md.treeprocessors.register(processor, "smart-symbols", 6.1)


def makeExtension(*args, **kwargs):
    """Return extension."""

    return SmartSymbolsExtension(*args, **kwargs)
