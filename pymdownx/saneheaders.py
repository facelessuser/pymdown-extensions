"""
Sane headers.

Allow for a header implementation that requires `#` headers to have a space
after the `#` portion. This allows for things like Magiclink issues to work
at the beginning of lines, and potentially other things like tag extensions
etc.
"""
import re
from markdown import Extension
from markdown.blockprocessors import HashHeaderProcessor

RE_HEADER = re.compile(r'(?:^|\n)(?P<level>#{1,6})(?=[ ])(?P<header>(?:\\.|[^\\#]|#+(?=[^#\n]))*?)#*(?:\n|$)')
# Heading pattern for titles when Sane Headers is not enabled. As above, `#` must only be matched by one alternative
# in the repeated group or titles that fail to match can take exponential time.
RE_NORMAL_HEADING = re.compile(r'^(?P<level>#{1,6})(?P<header>(?:\\.|[^\\#]|#+(?=[^#\n]))*?)#*$')


class SaneHeadersProcessor(HashHeaderProcessor):
    """Process hash headers syntax."""

    RE = RE_HEADER


class SaneHeadersExtension(Extension):
    """Adds the sane headers extension."""

    def extendMarkdown(self, md):
        """Extend the inline and block processor objects."""

        md.parser.blockprocessors.register(SaneHeadersProcessor(md.parser), 'hashheader', 70)
        md.registerExtension(self)


def makeExtension(*args, **kwargs):
    """Return extension."""

    return SaneHeadersExtension(*args, **kwargs)
