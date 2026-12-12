"""
Caret.

pymdownx.caret
Really simple plugin to add support for

`<ins>test</ins>` tags as `^^test^^` and
`<sup>test</sup>` tags as `^test^`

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
from . import util
from .delimiterprocessor import DelimiterProcessor, Delimiter
from typing import cast


class InsertSupExtension(Extension):
    """Add insert and/or superscript extension to Markdown class."""

    def __init__(self, *args, **kwargs):
        """Initialize."""

        self.config = {
            'smart_insert': [False, "Treat ^^connected^^words^^ intelligently - Default: False"],
            'insert': [True, "Enable insert - Default: True"],
            'superscript': [True, "Enable superscript - Default: True"],
            'no_space': [True, "Pandoc style 'no space' requirement - Default: True"],
            'punctuation': [
                None,
                "Enable or disable CommonMark punctuation rules. If None, they are only enabled when superscript is "
                "disabled - Default: None"
            ]
        }

        super().__init__(*args, **kwargs)

    def extendMarkdown(self, md):
        """Insert `<ins>test</ins>` tags as `^^test^^` and `<sup>test</sup>` tags as `^test^`."""

        config = self.getConfigs()
        insert = bool(config.get('insert', True))
        superscript = bool(config.get('superscript', True))
        smart = bool(config.get('smart_insert', True))
        no_space = bool(config.get('no_space', True))
        punct = config.get('punctuation')
        # Punctuation rules are surprising with superscript, so only use them by default when it is disabled.
        punct = not superscript if punct is None else bool(punct)

        if not insert and not superscript:  # pragma: no cover
            return

        md.registerExtension(self)

        escape_chars = []
        if insert or superscript:
            escape_chars.append('^')
        if superscript and no_space:
            escape_chars.append(' ')
        util.escape_chars(md, escape_chars)

        double = False
        if insert and superscript:
            tags = 'ins,sup'
        elif insert:
            tags = 'ins'
            double = True
        else:
            tags = 'sup'

        delim = Delimiter('^', tags, smart=smart, no_space=no_space, double=double, punct=punct)
        if (
            'delimiter' not in md.inlinePatterns or
            not isinstance(md.inlinePatterns['delimiter'], DelimiterProcessor)
        ):
            self.processor = DelimiterProcessor(delim, md)
            md.inlinePatterns.register(self.processor, "delimiter", 60)
        else:
            self.processor = cast('DelimiterProcessor', md.inlinePatterns['delimiter'])
            self.processor.add(delim)

    def reset(self):
        """Reset."""

        self.processor.reset()


def makeExtension(*args, **kwargs):
    """Return extension."""

    return InsertSupExtension(*args, **kwargs)
