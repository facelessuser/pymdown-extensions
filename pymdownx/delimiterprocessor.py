"""Delimiter processor."""
from __future__ import annotations
import re
from bisect import bisect_left
from markdown import Markdown, util
from markdown.inlinepatterns import InlineProcessor
import xml.etree.ElementTree as etree
from typing import Any, cast

# Unicode punctuation and symbols `\p{P}\p{S}`. These should be placed in regex character class `fr"[{PUNCT}]"`.
# Python seems to be slowly adding Unicode Properties on Python main. It is possible that in the future, we can
# replace this with actual properties that will resolve much faster.
PUNCT = (
    b'!-/:-@\\[-`{-\\~\xc2\xa1-\xc2\xa9\xc2\xab-\xc2\xac\xc2\xae-\xc2\xb1\xc2\xb4\xc2\xb6-\xc2\xb8\xc2\xbb\xc2\xbf\xc3'
    b'\x97\xc3\xb7\xcb\x82-\xcb\x85\xcb\x92-\xcb\x9f\xcb\xa5-\xcb\xab\xcb\xad\xcb\xaf-\xcb\xbf\xcd\xb5\xcd\xbe\xce\x84'
    b'-\xce\x85\xce\x87\xcf\xb6\xd2\x82\xd5\x9a-\xd5\x9f\xd6\x89-\xd6\x8a\xd6\x8d-\xd6\x8f\xd6\xbe\xd7\x80\xd7\x83\xd7'
    b'\x86\xd7\xb3-\xd7\xb4\xd8\x86-\xd8\x8f\xd8\x9b\xd8\x9d-\xd8\x9f\xd9\xaa-\xd9\xad\xdb\x94\xdb\x9e\xdb\xa9\xdb\xbd'
    b'-\xdb\xbe\xdc\x80-\xdc\x8d\xdf\xb6-\xdf\xb9\xdf\xbe-\xdf\xbf\xe0\xa0\xb0-\xe0\xa0\xbe\xe0\xa1\x9e\xe0\xa2\x88'
    b'\xe0\xa5\xa4-\xe0\xa5\xa5\xe0\xa5\xb0\xe0\xa7\xb2-\xe0\xa7\xb3\xe0\xa7\xba-\xe0\xa7\xbb\xe0\xa7\xbd\xe0\xa9\xb6'
    b'\xe0\xab\xb0-\xe0\xab\xb1\xe0\xad\xb0\xe0\xaf\xb3-\xe0\xaf\xba\xe0\xb1\xb7\xe0\xb1\xbf\xe0\xb2\x84\xe0\xb5\x8f'
    b'\xe0\xb5\xb9\xe0\xb7\xb4\xe0\xb8\xbf\xe0\xb9\x8f\xe0\xb9\x9a-\xe0\xb9\x9b\xe0\xbc\x81-\xe0\xbc\x97\xe0\xbc\x9a-'
    b'\xe0\xbc\x9f\xe0\xbc\xb4\xe0\xbc\xb6\xe0\xbc\xb8\xe0\xbc\xba-\xe0\xbc\xbd\xe0\xbe\x85\xe0\xbe\xbe-\xe0\xbf\x85'
    b'\xe0\xbf\x87-\xe0\xbf\x8c\xe0\xbf\x8e-\xe0\xbf\x9a\xe1\x81\x8a-\xe1\x81\x8f\xe1\x82\x9e-\xe1\x82\x9f\xe1\x83\xbb'
    b'\xe1\x8d\xa0-\xe1\x8d\xa8\xe1\x8e\x90-\xe1\x8e\x99\xe1\x90\x80\xe1\x99\xad-\xe1\x99\xae\xe1\x9a\x9b-\xe1\x9a\x9c'
    b'\xe1\x9b\xab-\xe1\x9b\xad\xe1\x9c\xb5-\xe1\x9c\xb6\xe1\x9f\x94-\xe1\x9f\x96\xe1\x9f\x98-\xe1\x9f\x9b\xe1\xa0\x80'
    b'-\xe1\xa0\x8a\xe1\xa5\x80\xe1\xa5\x84-\xe1\xa5\x85\xe1\xa7\x9e-\xe1\xa7\xbf\xe1\xa8\x9e-\xe1\xa8\x9f\xe1\xaa\xa0'
    b'-\xe1\xaa\xa6\xe1\xaa\xa8-\xe1\xaa\xad\xe1\xad\x8e-\xe1\xad\x8f\xe1\xad\x9a-\xe1\xad\xaa\xe1\xad\xb4-\xe1\xad'
    b'\xbf\xe1\xaf\xbc-\xe1\xaf\xbf\xe1\xb0\xbb-\xe1\xb0\xbf\xe1\xb1\xbe-\xe1\xb1\xbf\xe1\xb3\x80-\xe1\xb3\x87\xe1\xb3'
    b'\x93\xe1\xbe\xbd\xe1\xbe\xbf-\xe1\xbf\x81\xe1\xbf\x8d-\xe1\xbf\x8f\xe1\xbf\x9d-\xe1\xbf\x9f\xe1\xbf\xad-\xe1\xbf'
    b'\xaf\xe1\xbf\xbd-\xe1\xbf\xbe\xe2\x80\x90-\xe2\x80\xa7\xe2\x80\xb0-\xe2\x81\x9e\xe2\x81\xba-\xe2\x81\xbe\xe2\x82'
    b'\x8a-\xe2\x82\x8e\xe2\x82\xa0-\xe2\x83\x80\xe2\x84\x80-\xe2\x84\x81\xe2\x84\x83-\xe2\x84\x86\xe2\x84\x88-\xe2'
    b'\x84\x89\xe2\x84\x94\xe2\x84\x96-\xe2\x84\x98\xe2\x84\x9e-\xe2\x84\xa3\xe2\x84\xa5\xe2\x84\xa7\xe2\x84\xa9\xe2'
    b'\x84\xae\xe2\x84\xba-\xe2\x84\xbb\xe2\x85\x80-\xe2\x85\x84\xe2\x85\x8a-\xe2\x85\x8d\xe2\x85\x8f\xe2\x86\x8a-\xe2'
    b'\x86\x8b\xe2\x86\x90-\xe2\x90\xa9\xe2\x91\x80-\xe2\x91\x8a\xe2\x92\x9c-\xe2\x93\xa9\xe2\x94\x80-\xe2\x9d\xb5\xe2'
    b'\x9e\x94-\xe2\xad\xb3\xe2\xad\xb6-\xe2\xae\x95\xe2\xae\x97-\xe2\xaf\xbf\xe2\xb3\xa5-\xe2\xb3\xaa\xe2\xb3\xb9-'
    b'\xe2\xb3\xbc\xe2\xb3\xbe-\xe2\xb3\xbf\xe2\xb5\xb0\xe2\xb8\x80-\xe2\xb8\xae\xe2\xb8\xb0-\xe2\xb9\x9d\xe2\xba\x80-'
    b'\xe2\xba\x99\xe2\xba\x9b-\xe2\xbb\xb3\xe2\xbc\x80-\xe2\xbf\x95\xe2\xbf\xb0-\xe2\xbf\xbf\xe3\x80\x81-\xe3\x80\x84'
    b'\xe3\x80\x88-\xe3\x80\xa0\xe3\x80\xb0\xe3\x80\xb6-\xe3\x80\xb7\xe3\x80\xbd-\xe3\x80\xbf\xe3\x82\x9b-\xe3\x82\x9c'
    b'\xe3\x82\xa0\xe3\x83\xbb\xe3\x86\x90-\xe3\x86\x91\xe3\x86\x96-\xe3\x86\x9f\xe3\x87\x80-\xe3\x87\xa5\xe3\x87\xaf'
    b'\xe3\x88\x80-\xe3\x88\x9e\xe3\x88\xaa-\xe3\x89\x87\xe3\x89\x90\xe3\x89\xa0-\xe3\x89\xbf\xe3\x8a\x8a-\xe3\x8a\xb0'
    b'\xe3\x8b\x80-\xe3\x8f\xbf\xe4\xb7\x80-\xe4\xb7\xbf\xea\x92\x90-\xea\x93\x86\xea\x93\xbe-\xea\x93\xbf\xea\x98\x8d'
    b'-\xea\x98\x8f\xea\x99\xb3\xea\x99\xbe\xea\x9b\xb2-\xea\x9b\xb7\xea\x9c\x80-\xea\x9c\x96\xea\x9c\xa0-\xea\x9c\xa1'
    b'\xea\x9e\x89-\xea\x9e\x8a\xea\xa0\xa8-\xea\xa0\xab\xea\xa0\xb6-\xea\xa0\xb9\xea\xa1\xb4-\xea\xa1\xb7\xea\xa3\x8e'
    b'-\xea\xa3\x8f\xea\xa3\xb8-\xea\xa3\xba\xea\xa3\xbc\xea\xa4\xae-\xea\xa4\xaf\xea\xa5\x9f\xea\xa7\x81-\xea\xa7\x8d'
    b'\xea\xa7\x9e-\xea\xa7\x9f\xea\xa9\x9c-\xea\xa9\x9f\xea\xa9\xb7-\xea\xa9\xb9\xea\xab\x9e-\xea\xab\x9f\xea\xab\xb0'
    b'-\xea\xab\xb1\xea\xad\x9b\xea\xad\xaa-\xea\xad\xab\xea\xaf\xab\xef\xac\xa9\xef\xae\xb2-\xef\xaf\x82\xef\xb4\xbe-'
    b'\xef\xb5\x8f\xef\xb7\x8f\xef\xb7\xbc-\xef\xb7\xbf\xef\xb8\x90-\xef\xb8\x99\xef\xb8\xb0-\xef\xb9\x92\xef\xb9\x94-'
    b'\xef\xb9\xa6\xef\xb9\xa8-\xef\xb9\xab\xef\xbc\x81-\xef\xbc\x8f\xef\xbc\x9a-\xef\xbc\xa0\xef\xbc\xbb-\xef\xbd\x80'
    b'\xef\xbd\x9b-\xef\xbd\xa5\xef\xbf\xa0-\xef\xbf\xa6\xef\xbf\xa8-\xef\xbf\xae\xef\xbf\xbc-\xef\xbf\xbd\xf0\x90\x84'
    b'\x80-\xf0\x90\x84\x82\xf0\x90\x84\xb7-\xf0\x90\x84\xbf\xf0\x90\x85\xb9-\xf0\x90\x86\x89\xf0\x90\x86\x8c-\xf0\x90'
    b'\x86\x8e\xf0\x90\x86\x90-\xf0\x90\x86\x9c\xf0\x90\x86\xa0\xf0\x90\x87\x90-\xf0\x90\x87\xbc\xf0\x90\x8e\x9f\xf0'
    b'\x90\x8f\x90\xf0\x90\x95\xaf\xf0\x90\xa1\x97\xf0\x90\xa1\xb7-\xf0\x90\xa1\xb8\xf0\x90\xa4\x9f\xf0\x90\xa4\xbf'
    b'\xf0\x90\xa9\x90-\xf0\x90\xa9\x98\xf0\x90\xa9\xbf\xf0\x90\xab\x88\xf0\x90\xab\xb0-\xf0\x90\xab\xb6\xf0\x90\xac'
    b'\xb9-\xf0\x90\xac\xbf\xf0\x90\xae\x99-\xf0\x90\xae\x9c\xf0\x90\xb5\xae\xf0\x90\xb6\x8e-\xf0\x90\xb6\x8f\xf0\x90'
    b'\xba\xad\xf0\x90\xbd\x95-\xf0\x90\xbd\x99\xf0\x90\xbe\x86-\xf0\x90\xbe\x89\xf0\x91\x81\x87-\xf0\x91\x81\x8d\xf0'
    b'\x91\x82\xbb-\xf0\x91\x82\xbc\xf0\x91\x82\xbe-\xf0\x91\x83\x81\xf0\x91\x85\x80-\xf0\x91\x85\x83\xf0\x91\x85\xb4-'
    b'\xf0\x91\x85\xb5\xf0\x91\x87\x85-\xf0\x91\x87\x88\xf0\x91\x87\x8d\xf0\x91\x87\x9b\xf0\x91\x87\x9d-\xf0\x91\x87'
    b'\x9f\xf0\x91\x88\xb8-\xf0\x91\x88\xbd\xf0\x91\x8a\xa9\xf0\x91\x8f\x94-\xf0\x91\x8f\x95\xf0\x91\x8f\x97-\xf0\x91'
    b'\x8f\x98\xf0\x91\x91\x8b-\xf0\x91\x91\x8f\xf0\x91\x91\x9a-\xf0\x91\x91\x9b\xf0\x91\x91\x9d\xf0\x91\x93\x86\xf0'
    b'\x91\x97\x81-\xf0\x91\x97\x97\xf0\x91\x99\x81-\xf0\x91\x99\x83\xf0\x91\x99\xa0-\xf0\x91\x99\xac\xf0\x91\x9a\xb9'
    b'\xf0\x91\x9c\xbc-\xf0\x91\x9c\xbf\xf0\x91\xa0\xbb\xf0\x91\xa5\x84-\xf0\x91\xa5\x86\xf0\x91\xa7\xa2\xf0\x91\xa8'
    b'\xbf-\xf0\x91\xa9\x86\xf0\x91\xaa\x9a-\xf0\x91\xaa\x9c\xf0\x91\xaa\x9e-\xf0\x91\xaa\xa2\xf0\x91\xac\x80-\xf0\x91'
    b'\xac\x89\xf0\x91\xaf\xa1\xf0\x91\xb1\x81-\xf0\x91\xb1\x85\xf0\x91\xb1\xb0-\xf0\x91\xb1\xb1\xf0\x91\xbb\xb7-\xf0'
    b'\x91\xbb\xb8\xf0\x91\xbd\x83-\xf0\x91\xbd\x8f\xf0\x91\xbf\x95-\xf0\x91\xbf\xb1\xf0\x91\xbf\xbf\xf0\x92\x91\xb0-'
    b'\xf0\x92\x91\xb4\xf0\x92\xbf\xb1-\xf0\x92\xbf\xb2\xf0\x96\xa9\xae-\xf0\x96\xa9\xaf\xf0\x96\xab\xb5\xf0\x96\xac'
    b'\xb7-\xf0\x96\xac\xbf\xf0\x96\xad\x84-\xf0\x96\xad\x85\xf0\x96\xb5\xad-\xf0\x96\xb5\xaf\xf0\x96\xba\x97-\xf0\x96'
    b'\xba\x9a\xf0\x96\xbf\xa2\xf0\x9b\xb2\x9c\xf0\x9b\xb2\x9f\xf0\x9c\xb0\x80-\xf0\x9c\xb3\xaf\xf0\x9c\xb4\x80-\xf0'
    b'\x9c\xba\xb3\xf0\x9c\xbd\x90-\xf0\x9c\xbf\x83\xf0\x9d\x80\x80-\xf0\x9d\x83\xb5\xf0\x9d\x84\x80-\xf0\x9d\x84\xa6'
    b'\xf0\x9d\x84\xa9-\xf0\x9d\x85\xa4\xf0\x9d\x85\xaa-\xf0\x9d\x85\xac\xf0\x9d\x86\x83-\xf0\x9d\x86\x84\xf0\x9d\x86'
    b'\x8c-\xf0\x9d\x86\xa9\xf0\x9d\x86\xae-\xf0\x9d\x87\xaa\xf0\x9d\x88\x80-\xf0\x9d\x89\x81\xf0\x9d\x89\x85\xf0\x9d'
    b'\x8c\x80-\xf0\x9d\x8d\x96\xf0\x9d\x9b\x81\xf0\x9d\x9b\x9b\xf0\x9d\x9b\xbb\xf0\x9d\x9c\x95\xf0\x9d\x9c\xb5\xf0'
    b'\x9d\x9d\x8f\xf0\x9d\x9d\xaf\xf0\x9d\x9e\x89\xf0\x9d\x9e\xa9\xf0\x9d\x9f\x83\xf0\x9d\xa0\x80-\xf0\x9d\xa7\xbf'
    b'\xf0\x9d\xa8\xb7-\xf0\x9d\xa8\xba\xf0\x9d\xa9\xad-\xf0\x9d\xa9\xb4\xf0\x9d\xa9\xb6-\xf0\x9d\xaa\x83\xf0\x9d\xaa'
    b'\x85-\xf0\x9d\xaa\x8b\xf0\x9e\x85\x8f\xf0\x9e\x8b\xbf\xf0\x9e\x97\xbf\xf0\x9e\xa5\x9e-\xf0\x9e\xa5\x9f\xf0\x9e'
    b'\xb2\xac\xf0\x9e\xb2\xb0\xf0\x9e\xb4\xae\xf0\x9e\xbb\xb0-\xf0\x9e\xbb\xb1\xf0\x9f\x80\x80-\xf0\x9f\x80\xab\xf0'
    b'\x9f\x80\xb0-\xf0\x9f\x82\x93\xf0\x9f\x82\xa0-\xf0\x9f\x82\xae\xf0\x9f\x82\xb1-\xf0\x9f\x82\xbf\xf0\x9f\x83\x81-'
    b'\xf0\x9f\x83\x8f\xf0\x9f\x83\x91-\xf0\x9f\x83\xb5\xf0\x9f\x84\x8d-\xf0\x9f\x86\xad\xf0\x9f\x87\xa6-\xf0\x9f\x88'
    b'\x82\xf0\x9f\x88\x90-\xf0\x9f\x88\xbb\xf0\x9f\x89\x80-\xf0\x9f\x89\x88\xf0\x9f\x89\x90-\xf0\x9f\x89\x91\xf0\x9f'
    b'\x89\xa0-\xf0\x9f\x89\xa5\xf0\x9f\x8c\x80-\xf0\x9f\x9b\x97\xf0\x9f\x9b\x9c-\xf0\x9f\x9b\xac\xf0\x9f\x9b\xb0-\xf0'
    b'\x9f\x9b\xbc\xf0\x9f\x9c\x80-\xf0\x9f\x9d\xb6\xf0\x9f\x9d\xbb-\xf0\x9f\x9f\x99\xf0\x9f\x9f\xa0-\xf0\x9f\x9f\xab'
    b'\xf0\x9f\x9f\xb0\xf0\x9f\xa0\x80-\xf0\x9f\xa0\x8b\xf0\x9f\xa0\x90-\xf0\x9f\xa1\x87\xf0\x9f\xa1\x90-\xf0\x9f\xa1'
    b'\x99\xf0\x9f\xa1\xa0-\xf0\x9f\xa2\x87\xf0\x9f\xa2\x90-\xf0\x9f\xa2\xad\xf0\x9f\xa2\xb0-\xf0\x9f\xa2\xbb\xf0\x9f'
    b'\xa3\x80-\xf0\x9f\xa3\x81\xf0\x9f\xa4\x80-\xf0\x9f\xa9\x93\xf0\x9f\xa9\xa0-\xf0\x9f\xa9\xad\xf0\x9f\xa9\xb0-\xf0'
    b'\x9f\xa9\xbc\xf0\x9f\xaa\x80-\xf0\x9f\xaa\x89\xf0\x9f\xaa\x8f-\xf0\x9f\xab\x86\xf0\x9f\xab\x8e-\xf0\x9f\xab\x9c'
    b'\xf0\x9f\xab\x9f-\xf0\x9f\xab\xa9\xf0\x9f\xab\xb0-\xf0\x9f\xab\xb8\xf0\x9f\xac\x80-\xf0\x9f\xae\x92\xf0\x9f\xae'
    b'\x94-\xf0\x9f\xaf\xaf'
).decode('utf-8')


class Delimiter:
    """
    Delimiter.

    Handles a specific delimiter instance regarding individual patterns, stacks, and tracking.

    Arguments:
        `token`: should be a single character.

        `tags`: should be specified as a single tag or two tags with the one that requires
                repeated tokens first.

        `smart`: enable if intelligent word logic should be applied.

        `double`: if only one tag is specified, indicate whether it requires repeated tokens.

        `punct`: Enable CommonMark punctuation rules.

        `no_space`: The "no space" option should be enabled only for Pandoc style spans that require
                    spaces to be escaped (e.g. subscript and superscript). This logic is only applied
                    to single token spans.

    """

    def __init__(
        self,
        token: str,
        tags: str,
        smart: bool = False,
        double: bool = False,
        punct: bool = True,
        no_space: bool = False
    ):
        """Initialize."""

        self.token = token
        # An unclosed delimiter.
        #
        # 0. Start position of the (remaining) run in the text.
        # 1. End position of the (remaining) run in the text.
        # 2. Whether the run is ambiguous (could be a start or an end).
        # 3. Original length of the run.
        # 4. Current length of the run.
        self.stack: list[tuple[int, int, bool, int, int]] = []
        # For each kind of closer (see `DelimiterProcessor.find_opener`), how many entries at the bottom of the stack
        # are known not to pair with it. Entries are only ever appended or popped, so they stay that way as long as
        # they are not popped, and `pop` keeps the counts no larger than the stack.
        self.searched: dict[tuple[int, bool, bool], int] = {}
        temp = tags.split(',')
        self.tag_count = len(temp)
        self.tags: tuple[str, str] = (temp[0], temp[1]) if self.tag_count == 2 else (temp[0], temp[0])
        self.double = len(temp) != 2 and double
        self.single = len(temp) != 2 and not double
        self.no_space = no_space and not self.double
        self.smart = smart
        self.punct = punct
        self._build_patterns(token)

    def _build_patterns(self, token: str) -> str:
        """Build regular expression patterns."""

        # Build up patterns
        self.token = token
        etoken = re.escape(token)
        # Avoid at start and end
        xstart = fr'(?:(?<=_)|(?<![\w{etoken}]))' if token != '_' else fr'(?<![\w{etoken}])'
        xend = fr'(?:(?=_)|(?![\w{etoken}]))' if token != '_' else fr'(?![\w{etoken}])'
        # Regex Unicode punctuation and symbols. Must be inserted in `[]`
        self.max_size = 2
        if self.tag_count != 2 and not self.double:
            self.max_size = 1

        # Python Markdown uses `STX` and `ETX` to wrap placeholders for inline elements (emphasis, code, links,
        # HTML, etc.), whose source starts and ends with punctuation, so CommonMark would see punctuation next to
        # the delimiter run. Count them as punctuation. (Escaped spaces and line breaks are handled when matching,
        # see `match_at`.)
        ppunct = PUNCT + util.STX + util.ETX
        # Setup punctuation exclusion unless disabled
        npunct = ppunct if self.punct else ''

        # Patterns for when the larger delimiter is "smart" and the smaller is "dumb".
        if self.smart and self.no_space and len(self.tags) == 2:
            self.boundary = re.compile(
                fr'''(?x)
                (?:
                    (?P<ambiguous3>
                        (?<!^)(?<![\s{etoken}{npunct}]){etoken}{{3,}}(?![\s{etoken}{npunct}])(?!$)|
                        (?<!^)(?<=[{ppunct}])(?<!{etoken}){etoken}{{3,}}(?!{etoken})(?=[{ppunct}])(?!$)
                    )|
                    (?P<end3>
                        (?<!^)(?<![\s{etoken}{npunct}]){etoken}{{3,}}|
                        (?<=[{ppunct}])(?<!{etoken}){etoken}{{3,}}(?!{etoken})(?=[\s{ppunct}]|$)
                    )|
                    (?P<start3>
                        {etoken}{{3,}}(?![\s{etoken}{npunct}])(?!$)|
                        (?:(?<=[\s{ppunct}])|^)(?<!{etoken}){etoken}{{3,}}(?!{etoken})(?=[{ppunct}])
                    )
                )|
                (?:
                    (?P<ambiguous2>
                        (?<!^)(?<![\s{etoken}{npunct}]){xstart}{etoken}{{2}}{xend}(?![\s{etoken}{npunct}])(?!$)|
                        (?<!^)(?<=[{ppunct}])(?<!{etoken}){etoken}{{2}}(?!{etoken})(?=[{ppunct}])(?!$)
                    )|
                    (?P<end2>
                        (?<!^)(?<![\s{etoken}{npunct}]){etoken}{{2}}{xend}|
                        (?<=[{ppunct}])(?<!{etoken}){etoken}{{2}}(?!{etoken})(?=[\s{ppunct}]|$)
                    )|
                    (?P<start2>
                        {xstart}{etoken}{{2}}(?![\s{etoken}{npunct}])(?!$)|
                        (?:(?<=[\s{ppunct}])|^)(?<!{etoken}){etoken}{{2}}(?!{etoken})(?=[{ppunct}])
                    )
                )|
                (?:
                    (?P<ambiguous1>
                        (?<!^)(?<![\s{etoken}{npunct}]){etoken}{{1}}(?![\s{etoken}{npunct}])(?!$)|
                        (?<!^)(?<=[{ppunct}])(?<!{etoken}){etoken}{{1}}(?!{etoken})(?=[{ppunct}])(?!$)
                    )|
                    (?P<end1>
                        (?<!^)(?<![\s{etoken}{npunct}]){etoken}{{1}}|
                        (?<=[{ppunct}])(?<!{etoken}){etoken}{{1}}(?!{etoken})(?=[\s{ppunct}]|$)
                    )|
                    (?P<start1>
                        {etoken}{{1}}(?![\s{etoken}{npunct}])(?!$)|
                        (?:(?<=[\s{ppunct}])|^)(?<!{etoken}){etoken}{{1}}(?!{etoken})(?=[{ppunct}])
                    )
                )
                ''',
                flags=re.UNICODE
            )
        # Patterns for "smart" cases.
        elif self.smart:
            self.boundary = re.compile(
                fr'''(?x)
                (?P<ambiguous>
                    (?<!^)(?<![\s{etoken}{npunct}]){xstart}{etoken}{{1,}}{xend}(?![\s{etoken}{npunct}])(?!$)|
                    (?<!^)(?<=[{ppunct}])(?<!{etoken}){etoken}{{1,}}(?!{etoken})(?=[{ppunct}])(?!$)
                )|
                (?P<end>
                    (?<!^)(?<![\s{etoken}{npunct}]){etoken}{{1,}}{xend}|
                    (?<=[{ppunct}])(?<!{etoken}){etoken}{{1,}}(?!{etoken})(?=[\s{ppunct}]|$)
                )|
                (?P<start>
                    {xstart}{etoken}{{1,}}(?![\s{etoken}{npunct}])(?!$)|
                    (?:(?<=[\s{ppunct}])|^)(?<!{etoken}){etoken}{{1,}}(?!{etoken})(?=[{ppunct}])
                )
                ''',
                flags=re.UNICODE
            )
        # Patterns for "dumb" cases.
        else:
            self.boundary = re.compile(
                fr'''(?x)
                (?P<ambiguous>
                    (?<!^)(?<![\s{etoken}{npunct}]){etoken}{{1,}}(?![\s{etoken}{npunct}])(?!$)|
                    (?<!^)(?<=[{ppunct}])(?<!{etoken}){etoken}{{1,}}(?!{etoken})(?=[{ppunct}])(?!$)
                )|
                (?P<end>
                    (?<!^)(?<![\s{etoken}{npunct}]){etoken}{{1,}}|
                    (?<=[{ppunct}])(?<!{etoken}){etoken}{{1,}}(?!{etoken})(?=[\s{ppunct}]|$)
                )|
                (?P<start>
                    {etoken}{{1,}}(?![\s{etoken}{npunct}])(?!$)|
                    (?:(?<=[\s{ppunct}])|^)(?<!{etoken}){etoken}{{1,}}(?!{etoken})(?=[{ppunct}])
                )
                ''',
                flags=re.UNICODE
            )

        self.bad = re.compile(fr'{etoken}+')

        return fr'{etoken}'

    def reset(self) -> None:
        """Reset."""

        # Cache info
        self.stack.clear()
        self.searched.clear()

    def pop(self) -> tuple[int, int, bool, int, int]:
        """Pop the last entry of the stack."""

        entry = self.stack.pop()
        size = len(self.stack)
        for key, depth in self.searched.items():
            if depth > size:
                self.searched[key] = size
        return entry


class ShiftedMatch:
    """A match made in a copy of part of the text, with positions in the text itself."""

    def __init__(self, m: re.Match[str], offset: int) -> None:
        """Initialize."""

        self.m = m
        self.offset = offset
        self.lastgroup = m.lastgroup

    def start(self, group: int = 0) -> int:
        """Start of the group in the text."""

        return self.m.start(group) + self.offset

    def end(self, group: int = 0) -> int:
        """End of the group in the text."""

        return self.m.end(group) + self.offset

    def group(self, group: int = 0) -> str:
        """Text of the group."""

        return self.m.group(group)


Match = re.Match[str] | ShiftedMatch


class DelimiterProcessor(InlineProcessor):
    """Processor for handling complex nested patterns such as strong and em matches."""

    SPACE = re.compile(r'\s')
    PLACEHOLDER = re.compile(fr'{re.escape(util.INLINE_PLACEHOLDER_PREFIX)}([0-9]+){util.ETX}')
    ESCAPED = re.compile(fr'{util.STX}([0-9]+){util.ETX}')
    PUNCTUATION = re.compile(fr'[{PUNCT}]')

    def __init__(
        self,
        delimiter: Delimiter,
        md: Markdown,
    ) -> None:
        """
        Initialize.

        Arguments:
            `delimiter`: A delimiter object.

            `md`: the Markdown object.

        """

        # Found regions delimiter regions.
        self.regions: list[tuple[int, int, int, int, tuple[str, str], int]] = []
        # HTML element cache of valid regions. Each entry holds the element, the location it replaces,
        # and the location of the token Python Markdown will call us for once the element has been replaced.
        self.cache: list[tuple[etree.Element | None, int, int, int]] = []
        # Unpaired delimiter runs collected from all delimiters. The entries are the same as `Delimiter.stack`.
        self.stack: list[tuple[int, int, bool, int, int]] = []
        # Position of every delimiter token (valid or not) encountered while pairing, in ascending order.
        # Python Markdown will call us for each one, so this lets us predict where the next call will land.
        self.positions: list[int] = []
        self.tokens: list[str] = []
        self.delimiters: dict[str, Delimiter] = {}
        self.cache_index = 0
        self.cache_pos = 0
        # Info about the unused part of a closing delimiter run that directly follows the last returned element
        self.remainder: tuple[str, str] | None = None
        # Placeholders that do not count as punctuation, what they count as instead, and the stash they were
        # found in. See `find_special`. Line breaks are also kept on their own, as they are white space.
        self.special: dict[str, str] = {}
        self.breaks: set[str] = set()
        self.special_nodes: dict[str, etree.Element | str] | None = None
        self.special_seen = 0
        self.md = md
        # API for Markdown to pass `safe_mode` into instance
        self.safe_mode = False
        self.add(delimiter)

    def add(self, delimiter: Delimiter) -> None:
        """Add a delimiter."""

        token = delimiter.token
        if token not in self.tokens:
            self.tokens.append(token)
        self.delimiters[token] = delimiter
        self.pattern = '|'.join([re.escape(t) for t in self.tokens])
        self.compiled_re = re.compile(self.pattern, re.DOTALL | re.UNICODE)

    def remove(self, token: str) -> None:
        """Remove a token."""

        try:
            i = self.tokens.index(token)
            del self.tokens[i]
            del self.delimiters[token]
        except Exception:
            pass
        self.pattern = '|'.join([re.escape(t) for t in self.tokens])
        self.compiled_re = re.compile(self.pattern, re.DOTALL | re.UNICODE) if self.pattern else re.compile(r'(?!)')

    def reset(self) -> None:
        """Reset."""

        # Cache info
        for v in self.delimiters.values():
            v.reset()
        self.regions.clear()
        self.cache.clear()
        self.stack.clear()
        self.positions.clear()
        self.cache_index = 0
        self.cache_pos = 0
        self.remainder = None

    def literal(self, text: str) -> str:
        """
        Mark the delimiters in text that ended up inside an element as literal text.

        Every delimiter inside an element was already evaluated, and anything left unpaired cannot pair with
        anything outside the element, but Python Markdown will hand the element's text back to us to process
        again. Escape them the same way Python Markdown escapes characters so they are not parsed again; they are
        restored when escapes are restored.
        """

        return self.compiled_re.sub(lambda m: f'\x02{ord(m.group(0))}\x03', text)

    def _build_element(
        self,
        data: str,
        start: int = 0
    ) -> tuple[etree.Element, int]:
        """Element builder."""

        regions = self.regions
        el: etree.Element | None = None
        last: Any = None
        previous: Any = None

        outer: list[etree.Element] = []
        outer_r: list[tuple[int, int, int, int, tuple[str, str], int]] = []

        # Iterate regions creating the elements they represent
        end = len(regions)
        idx = 0
        for idx, i in enumerate(range(start, end), 1):
            r = regions[i]
            # Not contained within region
            if idx and r[0] >= regions[start][3]:
                idx -= 1
                break

            # Get the appropriate element(s)
            if r[-1] == 2:
                el1 = etree.Element(r[4][0])
            else:
                el1 = etree.Element(r[4][1])

            # Populate the elements with their text
            if idx > 1:
                if last.text is None:
                    if previous[2] < r[0]:
                        last.text = self.literal(data[previous[1]:previous[2]])
                    else:
                        last.text = self.literal(data[previous[1]:r[0]])
                # Close the elements that end before this one starts. Each one's tail runs up to where the
                # element containing it closes, and the last one's runs up to where this one starts.
                node, pos = last, previous[3]
                while len(outer_r) > 1 and r[0] >= outer_r[-1][3]:
                    if node is not outer[-1] and node.tail is None:
                        node.tail = self.literal(data[pos:outer_r[-1][2]])
                    node = outer.pop()
                    pos = outer_r.pop()[3]
                if node is not outer[-1] and node.tail is None:
                    node.tail = self.literal(data[pos:r[0]])

            # First element
            if el is None:
                el = el1
                last = el
                outer.append(el)
                outer_r.append(r)

            # Subsequent elements
            else:
                outer[-1].append(el1)

                # Is this element wrapping the next?
                if i + 1 < end:
                    if r[3] > regions[i + 1][3]:
                        outer.append(el1)
                        outer_r.append(r)

                # Track the last element we parsed.
                last = el1

            # Track the previous region.
            previous = r

        # Populate remaining elements with their text
        while outer:
            if last.text is None:
                last.text = self.literal(data[previous[1]:previous[2]])
            if last.tail is None and last is not outer[-1]:
                last.tail = self.literal(data[previous[3]:outer_r[-1][2]])
            last = outer.pop()
            previous = outer_r.pop()

        return cast('etree.Element', el), idx

    def build_cache(self, data: str, complete: bool = False) -> None:
        """
        Build the elements for all the regions we found.

        Elements are built from the data as it is now, so there is nothing to recalculate when Python Markdown
        asks for them one at a time after replacing the previous one.

        While pairing, we encounter every token between the regions we found, whether it was useful or not.
        Python Markdown will call us for each of them, so the call after an element is replaced will be for the first
        token at or after the end of that element. If an element only used part of a delimiter run, the rest
        of the run is that token.
        """

        regions = self.regions
        index = 0
        position = 0
        while index < len(regions):
            el, count = self._build_element(data, index)
            start, end = regions[index][0], regions[index][3]
            if data[end:end + 1] in self.delimiters:
                anchor = end
            else:
                position = bisect_left(self.positions, end, position)
                anchor = self.positions[position] if position < len(self.positions) else end
            self.cache.append((el, start, end, anchor))
            index += count

        # If all tokens to the end of the text were evaluated, those after the last element are known not to pair.
        # Python Markdown will call us for the first of them, so skip them all. Evaluating them again on their own
        # would lose what came before them.
        if complete and self.cache:
            anchor = self.cache[-1][3]
            if anchor < len(data) and data[anchor] in self.delimiters:
                self.cache.append((None, anchor, len(data), len(data)))

        regions.clear()
        self.positions.clear()
        self.cache_index = 0

    def get_cached_result(self, pos: int | None = None) -> tuple[etree.Element | None, int, int]:
        """Get the next element from the cache."""

        el, start, end, anchor = self.cache[self.cache_index]
        offset = 0 if pos is None else pos - self.cache_pos
        self.cache_index += 1

        if self.cache_index < len(self.cache):
            self.cache_pos = anchor
        # Nothing left to process
        else:
            self.reset()

        return el, start + offset, end + offset

    def check_space(self, data: str, s: int, e: int) -> bool:
        """Check if the region `data[s:e]` contains white space, which includes line breaks."""

        if self.SPACE.search(data, s, e) is not None:
            return True
        if self.breaks:
            for m in self.PLACEHOLDER.finditer(data, s, e):
                if m.group(1) in self.breaks:
                    return True
        return False

    @staticmethod
    def rule_of_3(opener: int, closer: int) -> bool:
        """
        Check the "rule of 3" which prevents an open delimiter from pairing with an ambiguous one.

        The original lengths of the delimiter must be used, not what is left of them after partial pairing.
        """

        return (opener + closer) % 3 == 0 and (opener % 3 != 0 or closer % 3 != 0)

    def is_blocked(self, opener: tuple[int, int, bool, int, int], closer: int, ambiguous: bool) -> bool:
        """
        Check if the "rule of 3" prevents an opener from pairing with a closer.

        The rule applies if either the opener or the closer could both open and close.
        `closer` is the original length of the closing run.
        """

        return (opener[2] or ambiguous) and self.rule_of_3(opener[3], closer)

    def find_special(self) -> None:
        """
        Find the placeholders that do not count as punctuation and what they count as instead.

        Placeholders count as punctuation, as the source of the elements they replace starts and ends with it,
        except line breaks, which are white space. Escaped punctuation is still punctuation, but any other escaped
        character counts as neither punctuation, white space, nor a word character, so that escaping a space lets it
        be part of content that cannot contain white space.

        The stash only grows while a tree is processed, and a new one is used for each tree,
        so only the entries added since the last time need to be looked at.
        """

        inline = self.md.treeprocessors['inline'] if 'inline' in self.md.treeprocessors else None
        nodes: dict[str, etree.Element | str] = getattr(inline, 'stashed_nodes', {})
        if nodes is not self.special_nodes:
            self.special_nodes = nodes
            self.special = {}
            self.breaks = set()
            self.special_seen = 0

        # Python Markdown numbers the entries in the order they are added.
        for i in range(self.special_seen, len(nodes)):
            key = '%04d' % i
            node = nodes.get(key)
            if isinstance(node, str):
                m = self.ESCAPED.fullmatch(node)
                if m is not None and self.PUNCTUATION.match(chr(int(m.group(1)))) is None:
                    self.special[key] = '\x01'
            elif isinstance(node, etree.Element) and node.tag == 'br':
                self.special[key] = ' '
                self.breaks.add(key)
        self.special_seen = len(nodes)

    def neighbor(self, data: str, start: int, end: int) -> str | None:
        """
        Get what the placeholder `data[start:end]` counts as next to a delimiter, if not punctuation.

        `start` must be the position of `STX` and `end` the position after `ETX`.
        """

        if not self.special or start < 0 or not data.startswith(util.INLINE_PLACEHOLDER_PREFIX, start):
            return None
        return self.special.get(data[start + len(util.INLINE_PLACEHOLDER_PREFIX):end - 1])

    def match_at(self, data: str, i: int, before: str | None = None) -> Match | None:
        """
        Match the delimiter run at `i`, classifying it by its neighbors.

        The patterns see placeholders as punctuation. If a neighbor is a placeholder that counts as something else,
        match a copy of just the run and its neighbors, with the neighbor replaced by what it counts as. Only the
        characters directly around the run decide how it is classified. `before` overrides the character before.
        """

        d = self.delimiters[data[i]]

        # Matching may start inside a run, where the character before is part of the run.
        if i and data[i - 1] == data[i]:
            before = None
        elif before is None and i and data[i - 1] == util.ETX:
            before = self.neighbor(data, data.rfind(util.STX, 0, i - 1), i)

        run = d.bad.match(data, i)
        j = run.end(0) if run is not None else i + 1
        after = None
        if j < len(data) and data[j] == util.STX:
            k = data.find(util.ETX, j)
            if k != -1:
                after = self.neighbor(data, j, k + 1)
        if before is None and after is None:
            return d.boundary.match(data, i)

        a = i - 1 if i else i
        head = data[a:i] if before is None or not i else before
        tail = data[j:j + 1] if after is None else after
        local = head + data[i:j] + tail
        m = d.boundary.match(local, i - a)
        return None if m is None else ShiftedMatch(m, a)

    def search(self, data: str, start: int) -> Match | None:
        """Search."""

        for i in range(start, len(data)):
            if data[i] in self.delimiters:
                self.positions.append(i)
                d = self.delimiters[data[i]]
                m = self.match_at(data, i)
                if m is not None:
                    if not d.stack and m.lastgroup[0] == 'e':  # type: ignore[index]
                        continue
                    return m
        return None

    def add_region(self, delim: Delimiter, a: int, b: int, c: int, d: int, size: int) -> None:
        """Add region."""

        self.regions.append((a, b, c, d, delim.tags, size))
        # Unpaired delimiters inside the new region can no longer be used, drop them.
        for other in self.delimiters.values():
            while other.stack:
                p = other.stack[-1][0]
                if max(p, a) <= min(p, d - 1):
                    other.pop()
                    continue
                break

    def can_pair(
        self,
        delim: Delimiter,
        data: str,
        opener: tuple[int, int, bool, int, int],
        start: int,
        current: int,
        original: int,
        ambiguous: bool
    ) -> bool:
        """
        Check if an opener can pair with what is left of a closer that starts at `start`.

        The "rule of 3" is checked with the original lengths of the delimiter runs. With the "no space" rule,
        a single token span (e.g. superscript) cannot contain white space, which includes any nested spans.
        """

        if self.is_blocked(opener, original, ambiguous):
            return False
        return not (
            delim.no_space and min(opener[-1], current, delim.max_size) == 1 and
            self.check_space(data, opener[1], start)
        )

    def find_opener(
        self,
        delim: Delimiter,
        data: str,
        start: int,
        current: int,
        original: int,
        ambiguous: bool
    ) -> bool:
        """
        Make the nearest opener that can pair with the closer the last entry on the stack.

        Openers in between are dropped, as a pair cannot contain unpaired delimiters.
        If there is no such opener, the stack is left alone.

        Returns whether an opener was found.
        """

        stack = delim.stack
        if not stack or (delim.double and current < 2):
            return False
        if self.can_pair(delim, data, stack[-1], start, current, original, ambiguous):
            return True

        # Skip the entries an earlier search for the same kind of closer already ruled out.
        #
        # An opener ruled out by the "rule of 3" depends on nothing but the original lengths. An opener ruled out by
        # the "no space" rule stays ruled out for any later closer, as the content would only get longer, as long as
        # the closer would still only make a single token span with it, which it always does if one token is left.
        key = (original, ambiguous, delim.no_space and current == 1)
        lowest = delim.searched.get(key, 0)
        for i in range(len(stack) - 2, lowest - 1, -1):
            if self.can_pair(delim, data, stack[i], start, current, original, ambiguous):
                while len(stack) > i + 1:
                    delim.pop()
                return True
        delim.searched[key] = len(stack)
        return False

    def handleMatch(  # type: ignore[override]
        self,
        m: re.Match[str],
        data: str
    ) -> tuple[etree.Element | None, int | None, int | None]:
        """Parse delimiter pattern."""

        remainder = self.remainder
        self.remainder = None
        el, start, end = self._handle_match(m, data, remainder)

        # If the element did not consume the entire closing delimiter run, the rest of the run directly follows
        # the placeholder that will replace the element. The placeholder will hide what preceded the run, which
        # is needed to correctly classify the rest of the run, so save it for the next match.
        if el is not None and end is not None and end < len(data) and data[end] == data[end - 1]:
            run = end - 1
            while run > 0 and data[run - 1] == data[end]:
                run -= 1
            if run > 0:
                before = data[run - 1]
                if before == util.ETX:
                    before = self.neighbor(data, data.rfind(util.STX, 0, run - 1), run) or before
                self.remainder = (data[end], before)

        return el, start, end

    def _handle_match(
        self,
        m: re.Match[str],
        data: str,
        remainder: tuple[str, str] | None
    ) -> tuple[etree.Element | None, int | None, int | None]:
        """Parse delimiter pattern."""

        # Do we have entries we haven't returned yet?
        if self.cache:
            return self.get_cached_result(m.start(0))

        self.find_special()

        # If token is not an opening, quit
        # If this is the rest of a closing run that was partially consumed, the placeholder directly before it is
        # treated as punctuation by the patterns, but the run should be classified by what actually preceded it.
        pos = m.start(0)
        before = None
        if remainder is not None and pos and data[pos - 1] == util.ETX and data[pos] == remainder[0]:
            before = remainder[1]

        m2 = self.match_at(data, pos, before)
        if m2 is None or m2.lastgroup[0] == 'e':  # type: ignore[index]
            if m2 is None:
                # The pattern found a token here, so the run of it always matches.
                m2 = self.delimiters[m.group(0)].bad.match(data, m.start(0))
                assert m2 is not None
            # Advance past the full length of the delimiter found
            return None, m2.start(0), m2.end(0)

        # Get the stack and regions
        token = data[m.start(0)]
        delim = self.delimiters[token]
        stack = delim.stack

        start = m2.start(0)
        end = m2.end(0)
        l = end - start

        # Double needs at least a size of 2
        if delim.double and l < 2:
            return None, m.start(0), m.end(0)

        is_ambiguous = m2.lastgroup[0] != 's'  # type: ignore[index]
        stack.append((start, start + l, is_ambiguous, l, l))

        # Whether every token to the end of the text has been evaluated.
        complete = False

        # Pair tokens until the stack is empty or we can no longer find tokens.
        while any(d.stack for d in self.delimiters.values()):
            m2 = self.search(data, end)
            if m2 is None:
                complete = True
                break

            token = data[m2.start(0)]
            delim = self.delimiters[token]
            stack = delim.stack

            start = m2.start(0)
            end = m2.end(0)

            # Get current and last delimiter size
            current = len(m2.group(0))

            # Some delimiters may be ambiguous and look like both a start or an end
            is_start = m2.lastgroup[0] != 'e'  # type: ignore[index]
            is_end = not is_start or m2.lastgroup[0] != 's'  # type: ignore[index]
            is_ambiguous = is_start and is_end

            # Pair the closer with openers, in the same order as CommonMark: the nearest opener that can pair
            # with it is used, and the innermost span is created first. If the closer is not used up, the
            # next opener that can pair with what is left is used.
            # - `*em*`
            # - `**strong**`
            # - `***strong,em***`
            # - `*em**`
            # - `**strong*`
            original = current
            if is_end:
                while current and self.find_opener(delim, data, start, current, original, is_ambiguous):
                    is_start = False
                    opener = delim.pop()
                    size = min(opener[-1], current, delim.max_size)
                    self.add_region(delim, opener[1] - size, opener[1], start, start + size, size)
                    start += size
                    current -= size
                    left = opener[-1] - size
                    if left and (not delim.double or left != 1):
                        stack.append((opener[0], opener[1] - size, opener[2], opener[3], left))

                # What is left of a closer that was partially used becomes an opener if it can be one.
                if not is_start and current and is_ambiguous:
                    is_start = True

            # Add opener
            if is_start and current and (not delim.double or current != 1):
                stack.append((start, end, is_ambiguous, original, current))

        # Build the HTML elements
        for delim in self.delimiters.values():
            self.stack.extend(delim.stack)
        self.stack.sort(key=lambda x: x[0])
        if self.regions:
            # Regions may be out of order.
            self.regions.sort(key=lambda x: x[0])
            self.build_cache(data, complete)
            return self.get_cached_result()

        # We failed to pair any valid start/end delimiters. The opener we started with is never dropped unless
        # something pairs, so everything to the end was evaluated and none of it can pair. Skip it all.
        start = m.start(0)
        end = len(data)
        self.reset()
        return None, start, end
