"""Generic blocks extension."""
from __future__ import annotations
from markdown import Extension, Markdown
from markdown.blockprocessors import BlockProcessor
from markdown.treeprocessors import Treeprocessor
from markdown.blockparser import BlockParser
from markdown import util as mutil
from .. import util
import xml.etree.ElementTree as etree
import re
import copy
import yaml
import textwrap
from typing import cast, Any, TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from .block import Block

# Fenced block placeholder for SuperFences
FENCED_BLOCK_RE = re.compile(
    r'^([\> ]*){}({}){}$'.format(
        mutil.HTML_PLACEHOLDER[0],
        mutil.HTML_PLACEHOLDER[1:-1] % r'([0-9]+)',
        mutil.HTML_PLACEHOLDER[-1]
    )
)

# Block start/end
RE_START = re.compile(
    r'(?:^|\n)[ ]{0,3}(/{3,})[ ]*([\w-]+)[ ]*(?:\|[ ]*(.*?)[ ]*)?(?:\n|$)'
)

RE_END = re.compile(
    r'(?m)(?:^|\n)[ ]{0,3}(/{3,})[ ]*(?:\n|$)'
)

# Frontmatter patterns
RE_YAML_START = re.compile(r'(?m)^[ ]{0,3}(-{3})[ ]*(?:\n|$)')

RE_YAML_END = re.compile(
    r'(?m)^[ ]{0,3}(-{3})[ ]*(?:\n|$)'
)

RE_INDENT_YAML_LINE = re.compile(r'(?m)^(?:[ ]{4,}(?!\s).*?(?:\n|$))+')


class BlockEntry:
    """Track Block entries."""

    def __init__(self, block: Block, el: etree.Element, parent: etree.Element) -> None:
        """Block entry."""

        self.block: 'Block' = block
        self.el: etree.Element = el
        self.parent: etree.Element = parent
        self.hungry: bool = False


def get_frontmatter(string: str) -> dict[str, Any] | None:
    """
    Get frontmatter from string.

    YAML-ish key value pairs.
    """

    frontmatter = None

    try:
        frontmatter = yaml.safe_load(string)
        if frontmatter is None:
            frontmatter = {}
        if not isinstance(frontmatter, dict):
            frontmatter = None
    except Exception:
        pass

    return cast('dict[str, Any]', frontmatter)


def reindent(text: str, pos: int, level: int) -> list[str]:
    """Reindent the code to where it is supposed to be."""

    indented = []
    for line in text.split('\n'):
        index = pos - level
        indented.append(line[index:])
    return indented


def unescape_markdown(md: Markdown, blocks: list[str], is_raw: bool) -> list[str]:
    """Look for SuperFences code placeholders and other HTML stash placeholders and revert them back to plain text."""

    superfences = None
    try:
        from ..superfences import SuperFencesBlockPreprocessor
        processor = md.preprocessors['fenced_code_block']
        if isinstance(processor, SuperFencesBlockPreprocessor):
            superfences = processor.extension  # type: ignore[attr-defined]
    except Exception:
        pass

    new_blocks = []
    for block in blocks:
        new_lines = []
        for line in block.split('\n'):
            m = FENCED_BLOCK_RE.match(line)
            if m:
                key = m.group(2)

                # Extract SuperFences content
                indent_level = len(m.group(1))
                original = None
                if superfences is not None:
                    original, pos = superfences.stash.get(key, (None, None))
                    if original is not None:
                        code = reindent(original, pos, indent_level)
                        new_lines.extend(code)
                        superfences.stash.remove(key)

                # Extract other HTML stashed content
                if original is None and is_raw:
                    index = int(key.split(':')[1])
                    if index < len(md.htmlStash.rawHtmlBlocks):
                        original = md.htmlStash.rawHtmlBlocks[index]
                        if isinstance(original, etree.Element):
                            original = etree.tostring(original, encoding='unicode', method='html')
                        new_lines.append(original)

                # Couldn't find anything to extract
                if original is None:  # pragma: no cover
                    new_lines.append(line)
            else:
                new_lines.append(line)
        new_blocks.append('\n'.join(new_lines))

    return new_blocks


class BlocksTreeprocessor(Treeprocessor):
    """Blocks tree processor."""

    def __init__(self, md: Markdown, blocks: BlocksProcessor):
        """Initialize."""

        super().__init__(md)

        self.blocks = blocks

    def run(self, root: etree.Element) -> None:
        """Update tab IDs."""

        while self.blocks.inline_stack:
            entry = self.blocks.inline_stack.pop(0)
            entry.block.on_inline_end(entry.el)


class BlocksIndentProcessor(BlockProcessor):
    """
    Remove the list indentation from content that belongs to an open Block.

    Python Markdown (and `def_list`) determines how much indentation to remove by looking at the tags of the most recent
    content. It cannot tell its own lists from an open Block that is a list or list item, and it does not look for lists
    inside of an open Block. Blocks do not indent their content, but we know exactly where the content is going, so
    count only the actual list items that are found on the way to the open Block.
    """

    LIST_TYPES = ('ul', 'ol', 'dl')
    ITEM_TYPES = ('li', 'dd')

    def __init__(self, parser: BlockParser, blocks: BlocksProcessor) -> None:
        """Initialize."""

        super().__init__(parser)

        self.blocks = blocks
        # Cache what we found when testing so we can quickly retrieve it when running
        self.cached: tuple[etree.Element, int] | None = None
        self.cached_list: tuple[BlockProcessor, etree.Element] | None = None

    def find_container(self, parent: etree.Element, target: etree.Element) -> tuple[etree.Element, int]:
        """
        Find the container that the content should be parsed under and how many list levels are above it.

        Normally this is right before the first open Block, as the end of multiple Blocks may be found in the content.
        If something else that controls its own indentation is found on the way, such as an old school admonition,
        we should stop there and let it handle the content.
        """

        # Gather the open Blocks once so that we do not search all of them for every element on the way
        opened = {entry.el: entry for entry in self.blocks.stack}
        level = 0
        container: etree.Element | None = None
        while parent is not target:
            child = self.lastChild(parent)
            if child is None:  # pragma: no cover
                break
            entry = opened.get(child)
            if entry is not None:
                # Blocks do not add indentation, continue looking inside the Block
                if container is None:
                    container = parent
                child = entry.block.on_add(entry.el)
            elif child.tag in self.ITEM_TYPES:
                level += 1
            elif child.tag not in self.LIST_TYPES:
                break
            parent = child

        # Blocks will remove the indentation of the list item that directly contains a nested Block
        if parent is target and level:
            level -= self.blocks.get_item_level(target)
        return container if container is not None and parent is target else parent, level

    def test_list_block(self, parent: etree.Element, block: str) -> bool:
        """
        Test if this is indented content for a list that is directly in a Block that is itself a list or list item.

        The normal list handling assumes it is already in the list and will not look for the appropriate list item.
        If we place the list under a different parent, it can be handled like any other list.
        """

        if self.blocks.get_open(parent) is None:
            return False

        child = self.lastChild(parent)
        if child is None:
            return False

        # List items are added directly to the Block if it is a list
        if parent.tag in ('ul', 'ol') and child.tag == 'li':
            child = parent
        elif parent.tag not in self.ITEM_TYPES or child.tag not in self.LIST_TYPES:
            return False

        name = 'defindent' if child.tag == 'dl' else 'indent'
        if name not in self.parser.blockprocessors:
            return False

        indent = self.parser.blockprocessors[name]
        surrogate = etree.Element('div')
        surrogate.append(child)
        if not indent.test(surrogate, block):
            return False
        self.cached_list = (indent, surrogate)
        return True

    def test(self, parent: etree.Element, block: str) -> bool:
        """Test if this is indented content, within a list, that belongs to an open Block."""

        if not block.startswith(' ' * self.tab_length) or self.parser.state.isstate('detabbed'):
            return False

        target = self.blocks.get_parent(parent)
        self.blocks.cached_parent = None
        if target is None:
            return self.test_list_block(parent, block)

        container, level = self.find_container(parent, target)
        if self.parser.state.isstate('list'):
            level += 1

        # Even if there is nothing to remove, do not let the normal list handling do so
        if level or self.parser.blockprocessors['indent'].test(parent, block):
            self.cached = (container, level)
            return True
        return False

    def run(self, parent: etree.Element, blocks: list[str]) -> None:
        """Remove the indentation and send the content back to be handled by the open Block."""

        # Let the normal list handling find the appropriate list item
        if self.cached_list is not None:
            indent, surrogate = self.cached_list
            self.cached_list = None
            indent.run(surrogate, blocks)
            return

        container, level = cast('tuple[etree.Element, int]', self.cached)
        self.cached = None

        # Some lines may be indented less, such as the end of a Block that is higher up
        block = re.sub(rf'(?m)^(?:[ ]{{{self.tab_length}}}){{0,{level}}}', '', blocks.pop(0))

        self.parser.state.set('detabbed')
        self.parser.parseBlocks(container, [block])
        self.parser.state.reset()


class BlocksProcessor(BlockProcessor):
    """Generic block processor."""

    def __init__(self, parser: BlockParser, md: Markdown) -> None:
        """Initialization."""

        self.md = md

        # The Block classes indexable by name
        self.blocks: dict[str, type[Block]] = {}
        self.config: dict[str, dict[str, Any]] = {}
        self.empty_tags = {'hr',}
        self.block_level_tags = set(md.block_level_elements.copy())
        self.block_level_tags.add('html')

        # Block-level tags in which the content only gets span level parsing
        self.span_tags = {
            'address', 'dd', 'dt', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'legend', 'li', 'p', 'summary', 'td', 'th'
        }
        # Block-level tags which never get their content parsed.
        self.raw_tags = {'canvas', 'math', 'option', 'pre', 'script', 'style', 'textarea', 'code'}
        # Block-level tags in which the content gets parsed as blocks
        self.block_tags = set(self.block_level_tags) - (self.span_tags | self.raw_tags | self.empty_tags)
        self.span_and_blocks_tags = self.block_tags | self.span_tags

        super().__init__(parser)

        # Persistent storage across a document for blocks
        self.trackers: dict[str, dict[str, Any]] = {}
        # Currently queued up blocks
        self.stack: list[BlockEntry] = []
        # Blocks that should be processed after inline.
        self.inline_stack: list[BlockEntry] = []
        # When set, the assigned block is actively parsing blocks.
        self.working: BlockEntry | None = None
        # Cached the found parent when testing
        # so we can quickly retrieve it when running
        self.cached_parent: etree.Element | None = None
        self.cached_block: tuple['Block', str] | None = None
        # Cached remaining content when the text before a new block left another block open
        self.cached_content: str | None = None
        # Cache the last parsed header as a rejected Block is tested again for every line removed before it
        self.cached_header: tuple[str, int, dict[str, Any] | None, str] | None = None
        # The start of the last Block that was rejected only due to its text
        self.rejected: re.Match[str] | None = None

        # Used during the alpha/beta stage
        self.start = RE_START
        self.start_search = util.BlockSearch(self.start)
        self.end = RE_END
        self.yaml_line = RE_INDENT_YAML_LINE

    def detab_by_length(self, text: str, length: int) -> tuple[str, str]:
        """Remove a tab from the front of each line of the given text."""

        # `text` can be the entire remainder of the document, and this is called for every block,
        # so avoid processing all the lines if there is nothing to remove.
        if not length:
            return text, ''

        end = text.find('\n')
        first = text if end == -1 else text[:end]
        if first.strip() and not first.startswith(' ' * length):
            return text, ''

        newtext = []
        lines = text.split('\n')
        for line in lines:
            if line.startswith(' ' * length):
                newtext.append(line[length:])
            elif not line.strip():
                newtext.append('')  # pragma: no cover
            else:
                break
        if newtext:
            return '\n'.join(newtext), '\n'.join(lines[len(newtext):])
        return '\n'.join(lines[len(newtext):]), ''

    def register(self, b: type[Block], config: dict[str, Any]) -> None:
        """Register a block."""

        if b.NAME in self.blocks:
            raise ValueError(f'The block name {b.NAME} is already registered!')
        self.blocks[b.NAME] = b
        self.config[b.NAME] = config
        self.trackers[b.NAME] = {}

    def test(self, parent: etree.Element, block: str) -> bool:
        """Test to see if we should process the block."""

        # Are we hungry for more?
        if self.get_parent(parent) is not None:
            return True

        # Is this the start of a new block?
        m, offset = self.start_search.search(block)

        # The search returns the very same match if only lines before it were removed
        if m and m is self.rejected:
            return False

        # Stop short of the recursion limit and let the content be handled by other processors.
        if m and util.nearing_depth_limit(self.parser, parent):
            return False

        if m:

            start = m.start() - offset
            pre_text = block[:start] if start > 0 else None
            content = block[start:]

            # Create a block object
            name = m.group(2).lower()
            if name in self.blocks:
                generic_block = self.blocks[name](len(m.group(1)), self.trackers[name], self, self.config[name])

                # Remove first line
                block = block[m.end() - offset:]

                # Get frontmatter and argument(s)
                options, the_rest = self.get_header(block, generic_block.length)
                arguments = m.group(3)

                # Options must be valid and known
                status = options is not None and all(k in generic_block.option_spec for k in options)

                text_only = True

                # Update the config for the Block. Validation can alter the options, so always provide a copy.
                if status:
                    options = copy.deepcopy(options)
                    status = generic_block._validate(parent, arguments, **options)  # type: ignore[arg-type]
                    text_only = generic_block._text_only

                # Validation can also depend on things like the parent. Only remember rejections that do not.
                if not status and text_only:
                    self.rejected = m

                # Cache the found Block and any remaining content
                if status:
                    # Any text before the block should get handled.
                    # This can run other Blocks, so do it before we cache anything.
                    if pre_text is not None:
                        self.parser.parseBlocks(parent, [pre_text])

                        # The text opened a Block, such as in a list item, that is still open.
                        # Everything that follows is content of that Block.
                        if self.get_parent(parent) is not None:
                            self.cached_content = content
                            return True

                    self.cached_block = (generic_block, the_rest)

                return status
        return False

    def _reset(self) -> None:
        """Reset."""

        self.stack.clear()
        self.inline_stack.clear()
        self.working = None
        self.start_search.reset()
        self.cached_header = None
        self.rejected = None
        self.trackers = {d: {} for d in self.blocks.keys()}

    def split_end(self, block: str, length: int) -> tuple[str | None, str | None, bool]:
        """Search for end and split the blocks while removing the end."""

        good = None
        bad = None
        end = False

        # Find the end of the Block
        m = None
        for match in self.end.finditer(block):
            if len(match.group(1)) == length:
                m = match
                break

        # Separate everything from before the "end" and after
        if m:
            temp = block[:m.start(0)]
            if temp:
                good = temp[:-1] if temp.endswith('\n') else temp
            end = True

            # Since we found our end, everything after is unwanted
            temp = block[m.end(0):]
            if temp:
                bad = temp
        else:
            # Gather blocks until we find our end
            good = block

        # Send back the new list of blocks to parse and note whether we found our end
        return good, bad, end

    def get_header(self, block: str, length: int) -> tuple[dict[str, Any] | None, str]:
        """Get the header, only parsing it if it is not the one that was last parsed. Options must not be altered."""

        if self.cached_header is None or self.cached_header[:2] != (block, length):
            self.cached_header = (block, length, *self.split_header(block, length))
        return self.cached_header[2:]

    def split_header(self, block: str, length: int) -> tuple[dict[str, Any] | None, str]:
        """Split, YAML-ish header out."""

        # Search for end in first block
        m = None
        blocks: list[str] = []
        for match in self.end.finditer(block):
            if len(match.group(1)) == length:
                m = match
                break

        # Move block ending to be parsed later
        if m:
            end = block[m.start(0):]
            blocks.insert(0, end)
            block = block[:m.start(0)]

        m = self.yaml_line.match(block)
        if m is not None:
            config = textwrap.dedent(m.group(0))
            blocks.insert(0, block[m.end():])
            if config.strip():
                return get_frontmatter(config), '\n'.join(blocks)

        blocks.insert(0, block)

        return {}, '\n'.join(blocks)

    def get_parent(self, parent: etree.Element) -> etree.Element | None:
        """Get parent."""

        # Returned the cached parent from our last attempt
        if self.cached_parent is not None:
            parent = self.cached_parent
            self.cached_parent = None
            return parent

        temp: etree.Element | None = parent
        while temp is not None:
            if not self.stack:
                break
            if self.stack[-1].hungry and self.stack[-1].parent is temp:
                self.cached_parent = temp
                return temp
            if temp is not None:
                temp = self.lastChild(temp)
        return None

    def get_open(self, el: etree.Element) -> BlockEntry | None:
        """Get the entry of the open Block that created the element."""

        for entry in self.stack:
            if entry.el is el:
                return entry
        return None

    def get_item_level(self, parent: etree.Element) -> int:
        """Get the list level that is removed from content when the innermost Block is directly under the parent."""

        # Blocks do not indent their content, even if they are a list item.
        return int(len(self.stack) > 1 and parent.tag in ('li', 'dd') and self.get_open(parent) is None)

    def is_raw(self, tag: etree.Element) -> bool:
        """Is tag raw."""

        return tag.tag in self.raw_tags

    def is_block(self, tag: etree.Element) -> bool:
        """Is tag block."""

        return tag.tag in self.block_tags

    def parse_blocks(self, blocks: list[str], current_parent: etree.Element) -> None:
        """Parse the blocks."""

        # Get the target element and parse
        while blocks and self.stack:
            b: str | None = blocks.pop(0)

            # Get the latest block on the stack
            # This is required to avoid some issues with `md_in_html`
            entry = self.stack[-1]
            target = entry.block.on_add(entry.el)

            # Since we are juggling the block parsers on the stack, the pipeline
            # has not fully adjusted list indentation, so look at how many
            # list item parents we have on the stack and adjust the content
            # accordingly.
            # Only need to count lists between nested blocks
            li = 0
            if len(self.stack) > 1 and self.stack[-1].el is not current_parent:
                # Find the path to the innermost block, searching the most recent content first
                # as that is where the open block will almost always be.
                target_el = self.stack[-1].el
                path = [current_parent]
                iters = [reversed(current_parent)]
                while iters:
                    child = next(iters[-1], None)
                    if child is None:  # pragma: no cover
                        # The open block is in the most recent content, so we should not need to backtrack,
                        # but continue searching to stay correct if it is ever elsewhere.
                        iters.pop()
                        path.pop()
                    elif child is target_el:
                        # Blocks do not indent their content, even if they are a list item.
                        opened = {e.el for e in self.stack}
                        li = sum(1 for e in path if e.tag in ('li', 'dd') and e not in opened)
                        break
                    else:
                        path.append(child)
                        iters.append(reversed(child))

            b, a = self.detab_by_length(cast(str, b), li * self.tab_length)
            if a:
                blocks.insert(0, a)

            # Split out blocks we care about
            b, bad, end = self.split_end(b, entry.block.length)
            if bad is not None:
                blocks.insert(0, bad)

            # Parse the block under the given target
            if b is not None and target is not None:
                # Resolve modes
                mode = entry.block.on_markdown()
                if mode not in ('block', 'inline', 'raw'):
                    mode = 'auto'
                is_block = mode == 'block' or (mode == 'auto' and self.is_block(target))
                is_atomic = mode == 'raw' or (mode == 'auto' and self.is_raw(target))

                # We should revert fenced code in spans or atomic tags.
                # Make sure atomic tags have content wrapped as `AtomicString`.
                if is_atomic or not is_block:
                    child = list(target)[-1] if len(target) else None
                    text = target.text if child is None else child.tail
                    b = '\n\n'.join(unescape_markdown(self.md, [b], is_atomic)).strip('\n')

                    if text:
                        text += b if not b else '\n\n' + b
                    else:
                        text = b

                    if child is None:
                        target.text = mutil.AtomicString(text) if is_atomic else text
                    else:  # pragma: no cover
                        # TODO: We would need to build a special plugin to test this,
                        # as none of the default ones do this, but we have verified this
                        # locally. Once we've written a test, we can remove this.
                        child.tail = mutil.AtomicString(text) if is_atomic else text

                # Block tags should have content go through the normal block processor
                else:
                    self.parser.state.set('blocks')
                    working = self.working
                    self.working = entry
                    self.parser.parseChunk(target, b)
                    self.parser.state.reset()
                    self.working = working

            # Run "on end" event when we finish a block
            if end:
                # The content may have opened a nested Block that is still open.
                # An end always closes the innermost Block.
                innermost = self.stack[-1]
                innermost.block._end(innermost.el)
                self.inline_stack.append(innermost)
                del self.stack[-1]

                # We are no longer in the Block, so what remains is relative to the parent of the Block.
                if target is current_parent:
                    current_parent = entry.parent

                # The Block was opened inside a container of the parent Block, such as a list item:
                # the rest of the chunk belongs to that container, not to the parent Block.
                # Also, if the parent Block is the one actively being parsed, let its parser loop handle
                # the rest of the chunk instead of recursing deeper for every sibling.
                if self.stack and (
                    self.working is self.stack[-1] or
                    entry.parent is not self.stack[-1].block.on_add(self.stack[-1].el)
                ):
                    break

            # The Block does not or no longer accepts more content
            if target is None:  # pragma: no cover
                break

        if self.stack:
            self.stack[-1].hungry = True

    def capture_leaked_content(self, parent: etree.Element, entry: BlockEntry) -> None:
        """
        Capture leaked content.

        Old school, non-block admonitions, details,
        and content tabs strongly control where there content is inserted and
        can cause content leakage outside of the Blocks container.
        Look for such content and pull it back into the container if found.
        """

        last_child = self.lastChild(parent)
        if last_child is not None and last_child is not entry.el:
            # The content may already contain the Block if it, or a parent, was previously moved.
            # Never move a Block into itself as following the last child would then never end.
            child = self.lastChild(last_child)
            while child is not None:
                if child is entry.el:
                    return
                child = self.lastChild(child)

            target = entry.block.on_add(entry.el)
            parent.remove(last_child)
            target.append(last_child)

    def run(self, parent: etree.Element, blocks: list[str]) -> None:
        """Convert to details/summary block."""

        # Get the appropriate parent for this Block
        temp = self.get_parent(parent)
        if temp is not None:
            parent = temp

        # Text before the content has already been processed
        if self.cached_content is not None:
            blocks[0] = self.cached_content
            self.cached_content = None

        # Did we find a new Block?
        if self.cached_block:
            # Get cached Block and reset the cache
            generic_block, block = self.cached_block
            self.cached_block = None

            # Discard first block as we've already processed what we need from it
            blocks.pop(0)
            if block:
                blocks.insert(0, block)

            # Ensure a "tight" parent list item is converted to "loose".
            if parent is not None and parent.tag in ('li', 'dd') and parent.text:
                # Keep the item's opening text before any nested list.
                p = etree.Element('p')
                p.text = parent.text
                parent.text = ''
                parent.insert(0, p)

            # Create the block element
            el = generic_block._create(parent)

            # Push a Block entry on the stack.
            self.stack.append(BlockEntry(generic_block, el, parent))

            # Parse the text blocks under the Block
            self.parse_blocks(blocks, parent)

        else:
            for r in range(len(self.stack)):
                entry = self.stack[r]
                if entry.hungry and parent is entry.parent:

                    # Capture leaked content from old-school extensions: admonition, details, tabbed, etc.
                    self.capture_leaked_content(parent, entry)

                    # Get the target element and parse
                    entry.hungry = False
                    self.parse_blocks(blocks, parent)

                    break


class BlocksMgrExtension(Extension):
    """Add generic Blocks extension."""

    def extendMarkdown(self, md: Markdown) -> None:
        """Add Blocks to Markdown instance."""

        md.registerExtension(self)
        util.escape_chars(md, ['/'])
        self.extension = BlocksProcessor(md.parser, md)
        # We want to be right after list indentations are processed
        md.parser.blockprocessors.register(self.extension, "blocks", 89.99)
        # Content of open blocks must have list indentation removed by us, not by the normal list handling
        md.parser.blockprocessors.register(BlocksIndentProcessor(md.parser, self.extension), "blocks-indent", 90.01)

        tree = BlocksTreeprocessor(md, self.extension)
        md.treeprocessors.register(tree, 'blocks_on_inline_end', 19.99)

    def reset(self) -> None:
        """Reset."""

        self.extension._reset()


class BlocksExtension(Extension):
    """Blocks Extension."""

    def register_block_mgr(self, md: Markdown) -> BlocksProcessor:
        """Add Blocks to Markdown instance."""

        if 'blocks' not in md.parser.blockprocessors:
            ext = BlocksMgrExtension()
            ext.extendMarkdown(md)
            mgr = ext.extension
        else:
            mgr = cast('BlocksProcessor', md.parser.blockprocessors['blocks'])
        return mgr

    def extendMarkdown(self, md: Markdown) -> None:
        """Extend markdown."""

        mgr = self.register_block_mgr(md)
        self.extendMarkdownBlocks(md, mgr)

    def extendMarkdownBlocks(self, md: Markdown, block_mgr: BlocksProcessor) -> None:
        """Extend Markdown blocks."""
