"""Using the "tab" Blocks extension, test general cases for Blocks."""
from ... import util
import time
import unittest
from unittest import mock
from pymdownx.blocks import block, BlocksExtension, get_frontmatter
from pymdownx.blocks.caption import Caption
from pymdownx.blocks.html import HTML
import markdown
import xml.etree.ElementTree as etree


class TestTypeFunctions(unittest.TestCase):
    """Validate various type functions."""

    def test_type_any(self):
        """Test `type_any`."""

        self.assertEqual(3, block.type_any(3))
        self.assertEqual({}, block.type_any({}))
        self.assertEqual('string', block.type_any('string'))

    def test_type_number(self):
        """Test `type_number`."""

        self.assertEqual(3, block.type_number(3))
        self.assertEqual(3.0, block.type_number(3.0))
        with self.assertRaises(ValueError):
            block.type_number('string')
        with self.assertRaises(ValueError):
            block.type_number(True)
        with self.assertRaises(ValueError):
            block.type_number(False)

    def test_type_integer(self):
        """Test `type_integer`."""

        self.assertEqual(3, block.type_integer(3))
        self.assertEqual(3, block.type_integer(3.0))
        with self.assertRaises(ValueError):
            block.type_integer(3.3)
        with self.assertRaises(ValueError):
            block.type_integer(True)
        with self.assertRaises(ValueError):
            block.type_integer(False)

    def test_type_html_identifier_values(self):
        """Test which values `type_html_identifier` accepts."""

        for value in ('a', 'abc', 'a-b', 'a1_', '-a', '-a-1', '--', '--1', '_', '\u00e9a'):
            with self.subTest(value=value):
                self.assertEqual(value, block.type_html_identifier(value))
        for value in ('', '-', '1', '1a', '-1', 'a b', 'a!', ' a', 'a\n', 3, None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    block.type_html_identifier(value)

    def test_type_html_identifier_long(self):
        """Test that long, invalid values do not backtrack. This takes far longer than the limit if they do."""

        start = time.perf_counter()
        with self.assertRaises(ValueError):
            block.type_html_identifier('a' * 100000 + '!')
        self.assertLess(time.perf_counter() - start, 5)

    def test_type_ranged_number(self):
        """Test `type_ranged_number`."""

        self.assertEqual(4.7, block.type_ranged_number(3, 8)(4.7))
        with self.assertRaises(ValueError):
            block.type_ranged_number(3, 8)(2.7)
        with self.assertRaises(ValueError):
            block.type_ranged_number(3, 8)(9.2)
        self.assertEqual(-4.7, block.type_ranged_number(None, 8)(-4.7))
        with self.assertRaises(ValueError):
            block.type_ranged_number(None, 8)(9.2)
        self.assertEqual(1004.7, block.type_ranged_number(3, None)(1004.7))
        with self.assertRaises(ValueError):
            block.type_ranged_number(3, None)(2.3)
        with self.assertRaises(ValueError):
            block.type_ranged_number(3, 8)('string')
        with self.assertRaises(ValueError):
            block.type_ranged_number(3, 8)(float('nan'))
        with self.assertRaises(ValueError):
            block.type_ranged_number(None, 8)(float('nan'))
        with self.assertRaisesRegex(ValueError, '8'):
            block.type_ranged_number(None, 8)(9.2)
        with self.assertRaises(ValueError):
            block.type_ranged_number(0, 8)(True)

    def test_type_ranged_integer(self):
        """Test `type_ranged_integer`."""

        self.assertEqual(4, block.type_ranged_integer(3, 8)(4))
        self.assertEqual(4, block.type_ranged_integer(3, 8)(4.0))
        with self.assertRaises(ValueError):
            block.type_ranged_integer(3, 8)(4.3)
        with self.assertRaises(ValueError):
            block.type_ranged_integer(3, 8)(2)
        with self.assertRaises(ValueError):
            block.type_ranged_integer(3, 8)(9)
        with self.assertRaises(ValueError):
            block.type_ranged_integer(0, 8)(True)

    def test_type_html_identifier(self):
        """Test `type_html_tag`."""

        self.assertEqual('div', block.type_html_identifier('div'))
        with self.assertRaises(ValueError):
            block.type_html_identifier('3bad')

    def test_type_boolean(self):
        """Test `type_boolean`."""

        self.assertEqual(True, block.type_boolean(True))
        self.assertEqual(False, block.type_boolean(False))
        with self.assertRaises(ValueError):
            block.type_boolean(None)

    def test_type_ternary(self):
        """Test `type_ternary`."""

        self.assertEqual(True, block.type_ternary(True))
        self.assertEqual(False, block.type_ternary(False))
        self.assertEqual(None, block.type_ternary(None))
        with self.assertRaises(ValueError):
            block.type_ternary(3)

    def test_type_string(self):
        """Test `type_string`."""

        self.assertEqual('string', block.type_string('string'))
        with self.assertRaises(ValueError):
            block.type_string(3)

    def test_type_string_insensitive(self):
        """Test `type_string_insensitive`."""

        self.assertEqual('string', block.type_string_insensitive('STRING'))
        with self.assertRaises(ValueError):
            block.type_string_insensitive(3)

    def test_type_string_in(self):
        """Test `type_string_in`."""

        self.assertEqual('this', block.type_string_in(['this', 'that'])('this'))
        self.assertEqual('this', block.type_string_in(['this', 'that'])('This'))
        self.assertEqual('this', block.type_string_in(['this', 'that'], insensitive=False)('this'))
        with self.assertRaises(ValueError):
            block.type_string_in(['this', 'that'], insensitive=False)('This')
        with self.assertRaises(ValueError):
            block.type_string_in(['this', 'that'])('bad')

    def test_type_string_delimiter(self):
        """Test `type_string_delimiter`."""

        self.assertEqual(['this', 'that'], block.type_string_delimiter(';')('this; that'))
        self.assertEqual(['this', 'that'], block.type_string_delimiter(' ')('this  that'))

    def test_type_html_classes(self):
        """Test `type_html_classes`."""

        self.assertEqual(['this', 'that'], block.type_html_classes('this that'))

    def test_type_multi(self):
        """Test `type_multi`."""

        t = block.type_multi(block.type_ternary, block.type_string_in(['this', 'that']))
        self.assertEqual(True, t(True))
        self.assertEqual(False, t(False))
        self.assertEqual(None, t(None))
        self.assertEqual('this', t('this'))
        with self.assertRaises(ValueError):
            t(3)
        with self.assertRaises(ValueError):
            t('other')
        with self.assertRaises(ValueError):
            block.type_multi()(True)


class TestRegister(unittest.TestCase):
    """Test registration cases."""

    def test_duplicates(self):
        """Test duplicates."""

        with self.assertRaises(ValueError):
            markdown.markdown('test', extensions=['pymdownx.blocks.admonition', 'pymdownx.blocks.admonition'])


class TestBlockUndefinedOption(util.MdCase):
    """Test Blocks with undefined options."""

    extension = ['pymdownx.blocks.html', 'pymdownx.blocks.definition']

    def test_undefined_option(self):
        """An undefined option will cause the block parsing to fail."""

        self.check_markdown(
            R'''
            /// html | div
                option: whatever

            content
            ///
            ''',
            '''
            <p>/// html | div
                option: whatever</p>
            <p>content
            ///</p>
            ''',
            True
        )

    def test_bad_option(self):
        """An undefined option will cause the block parsing to fail."""

        self.check_markdown(
            R'''
            /// html | div
                attrs: whatever

            content
            ///
            ''',
            '''
            <p>/// html | div
                attrs: whatever</p>
            <p>content
            ///</p>
            ''',
            True
        )

    def test_no_arg(self):
        """Test no options."""

        self.check_markdown(
            R'''
            /// html
                attrs: whatever

            content
            ///
            ''',
            '''
            <p>/// html
                attrs: whatever</p>
            <p>content
            ///</p>
            ''',
            True
        )

    def test_too_many_args(self):
        """Test too many options."""

        self.check_markdown(
            R'''
            /// define
                option: whatever

            content
            ///
            ''',
            '''
            <p>/// define
                option: whatever</p>
            <p>content
            ///</p>
            ''',
            True
        )

    def test_bad_frontmatter(self):
        """Test bad frontmatter."""

        self.check_markdown(
            R'''
            /// define
                bad()

            content
            ///
            ''',
            '''
            <p>/// define
                bad()</p>
            <p>content
            ///</p>
            ''',
            True
        )

    def test_bad_frontmatter2(self):
        """Test bad frontmatter."""

        self.check_markdown(
            R'''
            /// define
                &

            content
            ///
            ''',
            '''
            <p>/// define
                &amp;</p>
            <p>content
            ///</p>
            ''',
            True
        )

    def test_commented_frontmatter(self):
        """Test commented frontmatter."""

        self.check_markdown(
            R'''
            /// html | div
                # attrs: {class: test}

            content
            ///
            ''',
            '''
            <div>
            <p>content</p>
            </div>
            ''',
            True
        )


class TestCodeHandling(util.MdCase):
    """Test some code related cases."""

    extension = ['pymdownx.blocks.html', 'pymdownx.superfences']

    def test_superfence_block(self):
        """Test blocks with fenced code content."""

        self.check_markdown(
            R'''
            /// html | div
            ```python
            import foo
            ```
            ///
            ''',
            '''
            <div>
            <div class="highlight"><pre><span></span><code><span class="kn">import</span><span class="w"> </span><span class="nn">foo</span>
            </code></pre></div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_superfence_inline(self):
        """Test blocks with fenced code content."""

        self.check_markdown(
            R'''
            /// html | span
            ```python
            import foo
            ```

            Other content
            ///
            ''',
            '''
            <span><code>python
            import foo</code>

            Other content</span>
            ''',
            True
        )


class TestAttributes(util.MdCase):
    """Test Blocks tab cases."""

    extension = ['pymdownx.blocks.admonition']

    def test_attributes(self):
        """Test attributes."""

        self.check_markdown(
            R'''
            /// admonition | Title
                attrs: {class: some classes, id: an-id, name: some value}

            content
            ///
            ''',
            '''
            <div class="admonition some classes" id="an-id" name="some value">
            <p class="admonition-title">Title</p>
            <p>content</p>
            </div>
            ''',
            True
        )

    def test_duplicate_classes(self):
        """Test that duplicate classes are removed and that order is preserved."""

        self.check_markdown(
            R'''
            /// admonition | Title
                attrs: {class: some admonition classes some}

            content
            ///
            ''',
            '''
            <div class="admonition some classes">
            <p class="admonition-title">Title</p>
            <p>content</p>
            </div>
            ''',
            True
        )

    def test_bad_attributes(self):
        """Test no attributes."""

        self.check_markdown(
            R'''
            /// admonition | Title
                attrs: {'+': 'value'}
            content
            ///
            ''',
            '''
            <p>/// admonition | Title
                attrs: {'+': 'value'}
            content
            ///</p>
            ''',
            True
        )


class TestNestedBlocksAndLists(util.MdCase):
    """Test Nested blocks and lists."""

    extension = [
        'pymdownx.blocks.tab',
        'pymdownx.blocks.html',
        'markdown.extensions.def_list',
        'markdown.extensions.admonition'
    ]
    extension_configs = {
        'pymdownx.blocks.tab': {'alternate_style': True}
    }

    def test_nested_blocks_in_lists(self):
        """Test a nested blocks case with lists."""

        self.check_markdown(
            R"""
            //// html | div.my-div

            - List

                - List

                    /// tab | TEST1

                    Content

                    ///

                    /// tab | TEST2

                    - A list

                        Paragraph

                            Code

                    ///

            ////
            """,
            """
            <div class="my-div">
            <ul>
            <li>
            <p>List</p>
            <ul>
            <li>
            <p>List</p>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:2"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><input id="__tabbed_1_2" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">TEST1</label><label for="__tabbed_1_2">TEST2</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Content</p>
            </div>
            <div class="tabbed-block">
            <ul>
            <li>
            <p>A list</p>
            <p>Paragraph</p>
            <pre><code>Code
            </code></pre>
            </li>
            </ul>
            </div>
            </div>
            </div>
            </li>
            </ul>
            </li>
            </ul>
            </div>
            """,  # noqa: E501
            True
        )

    def test_nested_block_in_later_list_item(self):
        """Test a nested block in a list item that follows other list items and nested blocks."""

        self.check_markdown(
            R"""
            //// html | div.outer

            - First

                /// html | div.done
                Done
                ///

            - Second

                - Inner

                    /// html | div.open
                    Paragraph

                        Code

                    - Nested

                        More
                    ///

            Last
            ////
            """,
            """
            <div class="outer">
            <ul>
            <li>
            <p>First</p>
            <div class="done">
            <p>Done</p>
            </div>
            </li>
            <li>
            <p>Second</p>
            <ul>
            <li>
            <p>Inner</p>
            <div class="open">
            <p>Paragraph</p>
            <pre><code>Code
            </code></pre>
            <ul>
            <li>
            <p>Nested</p>
            <p>More</p>
            </li>
            </ul>
            </div>
            </li>
            </ul>
            </li>
            </ul>
            <p>Last</p>
            </div>
            """,
            True
        )

    def test_nested_block_in_def_list_after_content(self):
        """Test a nested block in a definition that follows other content."""

        self.check_markdown(
            R"""
            //// html | div.outer
            Intro

            Term 1
            :   Definition 1

            Term 2
            :   Definition 2

                /// html | div.open
                Paragraph

                    Code
                ///
            ////
            """,
            """
            <div class="outer">
            <p>Intro</p>
            <dl>
            <dt>Term 1</dt>
            <dd>Definition 1</dd>
            <dt>Term 2</dt>
            <dd>
            <p>Definition 2</p>
            <div class="open">
            <p>Paragraph</p>
            <pre><code>Code
            </code></pre>
            </div>
            </dd>
            </dl>
            </div>
            """,
            True
        )

    def test_many_adjacent_blocks_in_block(self):
        """Test that adjacent blocks in a block are not limited by the recursion limit."""

        count = 500
        for between, expected in (('', ''), ('text\n', '<p>text</p>\n')):
            with self.subTest(between=between):
                self.assertEqual(
                    markdown.markdown(
                        '//// html | section\n' + ('/// html | div\nbody\n///\n' + between) * count + '////\n\nafter',
                        extensions=['pymdownx.blocks.html']
                    ),
                    '<section>\n' + ('<div>\n<p>body</p>\n</div>\n' + expected) * count + '</section>\n<p>after</p>'
                )

    def test_adjacent_blocks_in_list_in_block(self):
        """Test adjacent blocks, with no blank line between them, in a list nested in a block."""

        self.check_markdown(
            R"""
            //// html | div.my-div

            1. Item

                /// html | div.a
                A
                ///
                /// html | div.b
                B
                ///

            2. Item
            ////
            """,
            """
            <div class="my-div">
            <ol>
            <li>
            <p>Item</p>
            <div class="a">
            <p>A</p>
            </div>
            <div class="b">
            <p>B</p>
            </div>
            </li>
            <li>
            <p>Item</p>
            </li>
            </ol>
            </div>
            """,
            True
        )

    def test_adjacent_blocks_in_nested_list_in_block(self):
        """Test adjacent blocks, with no blank line between them, in a nested list in a block."""

        self.check_markdown(
            R"""
            //// html | div.my-div

            - List

                - List

                    /// html | div.a
                    A
                    ///
                    /// html | div.b
                    B
                    ///

                - List
            ////
            """,
            """
            <div class="my-div">
            <ul>
            <li>
            <p>List</p>
            <ul>
            <li>
            <p>List</p>
            <div class="a">
            <p>A</p>
            </div>
            <div class="b">
            <p>B</p>
            </div>
            </li>
            <li>
            <p>List</p>
            </li>
            </ul>
            </li>
            </ul>
            </div>
            """,
            True
        )

    def test_adjacent_blocks_in_def_list_in_block(self):
        """Test adjacent blocks, with no blank line between them, in a definition list nested in a block."""

        self.check_markdown(
            R"""
            //// html | div.my-div

            Term

            :   Definition

                /// html | div.a
                A
                ///
                /// html | div.b
                B
                ///

            Term 2

            :   Definition 2
            ////
            """,
            """
            <div class="my-div">
            <dl>
            <dt>Term</dt>
            <dd>
            <p>Definition</p>
            <div class="a">
            <p>A</p>
            </div>
            <div class="b">
            <p>B</p>
            </div>
            </dd>
            <dt>Term 2</dt>
            <dd>
            <p>Definition 2</p>
            </dd>
            </dl>
            </div>
            """,
            True
        )

    def test_adjacent_blocks_in_list_in_def_list_in_block(self):
        """Test adjacent blocks, with no blank line between them, in a list in a definition list nested in a block."""

        self.check_markdown(
            R"""
            //// html | div.my-div

            Term

            :   Definition

                - Item

                    /// html | div.a
                    A
                    ///
                    /// html | div.b
                    B
                    ///

                - Item 2
            ////
            """,
            """
            <div class="my-div">
            <dl>
            <dt>Term</dt>
            <dd>
            <p>Definition</p>
            <ul>
            <li>
            <p>Item</p>
            <div class="a">
            <p>A</p>
            </div>
            <div class="b">
            <p>B</p>
            </div>
            </li>
            <li>
            <p>Item 2</p>
            </li>
            </ul>
            </dd>
            </dl>
            </div>
            """,
            True
        )

    def test_adjacent_blocks_in_list_in_block_in_admonition(self):
        """Test adjacent blocks, with no blank line between them, in a list in a block in an admonition."""

        self.check_markdown(
            R"""
            !!! note

                //// html | div.my-div

                1. Item

                    /// html | div.a
                    A
                    ///
                    /// html | div.b
                    B
                    ///

                2. Item
                ////
            """,
            """
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            <div class="my-div">
            <ol>
            <li>
            <p>Item</p>
            <div class="a">
            <p>A</p>
            </div>
            <div class="b">
            <p>B</p>
            </div>
            </li>
            <li>
            <p>Item</p>
            </li>
            </ol>
            </div>
            </div>
            """,
            True
        )

    def test_adjacent_blocks_in_admonition_in_list_in_block(self):
        """Test adjacent blocks, with no blank line between them, in an admonition in a list in a block."""

        self.check_markdown(
            R"""
            //// html | div.my-div

            1. Item

                !!! note

                    /// html | div.a
                    A
                    ///
                    /// html | div.b
                    B
                    ///

            2. Item
            ////
            """,
            """
            <div class="my-div">
            <ol>
            <li>
            <p>Item</p>
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            <div class="a">
            <p>A</p>
            </div>
            <div class="b">
            <p>B</p>
            </div>
            </div>
            </li>
            <li>
            <p>Item</p>
            </li>
            </ol>
            </div>
            """,
            True
        )


class TestBlockAfterNestedBlock(util.MdCase):
    """Test a block that directly follows, with no blank line, content that contains another block."""

    extension = ['pymdownx.blocks.details', 'pymdownx.blocks.html', 'def_list']

    def test_after_block_in_blockquote(self):
        """Test a block after a blockquote with a closed block."""

        self.check_markdown(
            R"""
            > /// details | Title
            > content
            > ///
            /// html | div
            text
            ///
            """,
            """
            <blockquote>
            <details>
            <summary>Title</summary>
            <p>content</p>
            </details>
            </blockquote>
            <div>
            <p>text</p>
            </div>
            """,
            True
        )

    def test_after_block_in_list(self):
        """Test a block after a list with a closed block."""

        self.check_markdown(
            R"""
            - /// details | Title
              ///
            /// html | div
            text
            ///
            """,
            """
            <ul>
            <li>
            <details>
            <summary>Title</summary>
            </details>
            </li>
            </ul>
            <div>
            <p>text</p>
            </div>
            """,
            True
        )

    def test_after_open_block_in_earlier_list_item(self):
        """Test a block after a list with an open block that is not in the last item."""

        self.check_markdown(
            R"""
            - /// details | Title
            - item
            /// html | div
            text
            ///
            """,
            """
            <ul>
            <li>
            <details>
            <summary>Title</summary>
            </details>
            </li>
            <li>item</li>
            </ul>
            <div>
            <p>text</p>
            </div>
            """,
            True
        )

    def test_after_open_block_in_list(self):
        """Test that a block after an open block is content of the open block, as it is after a blank line."""

        expected = """
            <ul>
            <li>
            <details>
            <summary>Title</summary>
            <div>
            <p>text</p>
            </div>
            <p>more</p>
            </details>
            </li>
            </ul>
            """

        self.check_markdown(
            R"""
            - //// details | Title
            /// html | div
            text
            ///

            more
            """,
            expected,
            True
        )

        self.check_markdown(
            R"""
            - //// details | Title

            /// html | div
            text
            ///

            more
            """,
            expected,
            True
        )

    def test_blank_lines_in_block_in_def_list(self):
        """Test that a block in a definition can contain blank lines."""

        self.check_markdown(
            R"""
            Term
            :   item

                /// html | section

                first

                - list

                    more

                ///

            after
            """,
            """
            <dl>
            <dt>Term</dt>
            <dd>
            <p>item</p>
            <section>
            <p>first</p>
            <ul>
            <li>
            <p>list</p>
            <p>more</p>
            </li>
            </ul>
            </section>
            </dd>
            </dl>
            <p>after</p>
            """,
            True
        )

    def test_blank_lines_in_nested_blocks_in_def_list(self):
        """Test that blocks in a block, that starts with the definition, can contain blank lines."""

        self.check_markdown(
            R"""
            Term
            :   //// html | section
                /// html | div

                first

                second

                ///

                third

                ////

            after
            """,
            """
            <dl>
            <dt>Term</dt>
            <dd>
            <section>
            <div>
            <p>first</p>
            <p>second</p>
            </div>
            <p>third</p>
            </section>
            </dd>
            </dl>
            <p>after</p>
            """,
            True
        )

    def test_blank_lines_in_nested_dl_blocks(self):
        """Test that `def_list` does not take the content of open blocks that are themselves a `dl`."""

        self.check_markdown(
            R"""
            ///// html | dl

            - a

                //// html | dl

                - b

                    /// html | div

                    first

                    second

                    ///

                ////

                tail

            /////

            after
            """,
            """
            <dl>
            <ul>
            <li>
            <p>a</p>
            <dl>
            <ul>
            <li>
            <p>b</p>
            <div>
            <p>first</p>
            <p>second</p>
            </div>
            </li>
            </ul>
            </dl>
            <p>tail</p>
            </li>
            </ul>
            </dl>
            <p>after</p>
            """,
            True
        )

    def test_list_block_in_list(self):
        """Test that a block that is a list, in a list, does not lose indentation of its content."""

        self.check_markdown(
            R"""
            - item

                //// html | ul

                /// html | li
                    markdown: block

                text

                    code

                ///

                ////

            after
            """,
            """
            <ul>
            <li>
            <p>item</p>
            <ul>
            <li>
            <p>text</p>
            <pre><code>code
            </code></pre>
            </li>
            </ul>
            </li>
            </ul>
            <p>after</p>
            """,
            True
        )

    def test_list_block_in_def_list(self):
        """Test that a block that is a list, in a definition, does not lose indentation of its content."""

        self.check_markdown(
            R"""
            Term
            :   item

                //// html | ul

                /// html | li
                    markdown: block

                text

                    code

                ///

                ////

            after
            """,
            """
            <dl>
            <dt>Term</dt>
            <dd>
            <p>item</p>
            <ul>
            <li>
            <p>text</p>
            <pre><code>code
            </code></pre>
            </li>
            </ul>
            </dd>
            </dl>
            <p>after</p>
            """,
            True
        )

    def test_raw_in_list_block_in_list(self):
        """Test that raw content, in a block that is a list, in a list, keeps its indentation."""

        self.check_markdown(
            R"""
            - item

                //// html | ul

                /// html | pre

                a

                    b

                ///

                ////

            after
            """,
            """
            <ul>
            <li>
            <p>item</p>
            <ul>
            <pre>a

                b</pre>
            </ul>
            </li>
            </ul>
            <p>after</p>
            """,
            True
        )

    def test_raw_in_list_item_block(self):
        """Test that raw content, in a block that is a list item, keeps its indentation."""

        self.check_markdown(
            R"""
            //// html | li
                markdown: block

            /// html | pre

                a

                    b

            ///

            ////
            """,
            """
            <li>
            <pre>a

                b</pre>
            </li>
            """,
            True
        )

    def test_list_in_list_block(self):
        """Test that content of a list item, in a block that is a list, stays in the list item."""

        self.check_markdown(
            R"""
            /// html | ul

            - a

                b

                    code

            - c

            ///
            """,
            """
            <ul>
            <li>
            <p>a</p>
            <p>b</p>
            <pre><code>code
            </code></pre>
            </li>
            <li>c</li>
            </ul>
            """,
            True
        )

    def test_list_in_list_item_block(self):
        """Test that content of a list item, in a block that is a list item, stays in the list item."""

        self.check_markdown(
            R"""
            /// html | li
                markdown: block

            - a

                b

            text

            ///
            """,
            """
            <li>
            <ul>
            <li>
            <p>a</p>
            <p>b</p>
            </li>
            </ul>
            <p>text</p>
            </li>
            """,
            True
        )

    def test_def_list_in_list_item_block(self):
        """Test that content of a definition, in a block that is a list item, stays in the definition."""

        self.check_markdown(
            R"""
            /// html | li
                markdown: block

            Term
            :   a

                b

            text

            ///
            """,
            """
            <li>
            <dl>
            <dt>Term</dt>
            <dd>
            <p>a</p>
            <p>b</p>
            </dd>
            </dl>
            <p>text</p>
            </li>
            """,
            True
        )

    def test_nested_block_ends_together(self):
        """Test that nested blocks, at different list levels, can end together with no blank lines."""

        self.check_markdown(
            R"""
            - a

                //// html | section

                - b

                    /// html | div

                    text

                        code
                    ///
                ////

            after
            """,
            """
            <ul>
            <li>
            <p>a</p>
            <section>
            <ul>
            <li>
            <p>b</p>
            <div>
            <p>text</p>
            <pre><code>code
            </code></pre>
            </div>
            </li>
            </ul>
            </section>
            </li>
            </ul>
            <p>after</p>
            """,
            True
        )

    def test_deeply_nested_lists(self):
        """Test that content is properly parsed when there are multiple lists between nested blocks."""

        self.check_markdown(
            R"""
            - a

                //// html | section

                - b

                    - c

                        /// html | div

                        text

                        more

                        ///

                ////

            after
            """,
            """
            <ul>
            <li>
            <p>a</p>
            <section>
            <ul>
            <li>
            <p>b</p>
            <ul>
            <li>
            <p>c</p>
            <div>
            <p>text</p>
            <p>more</p>
            </div>
            </li>
            </ul>
            </li>
            </ul>
            </section>
            </li>
            </ul>
            <p>after</p>
            """,
            True
        )

    def test_list_after_multiple_block_ends(self):
        """Test that a block in a list is parsed properly when it follows the end of multiple blocks."""

        self.check_markdown(
            R"""
            ////// html | section

            ///// html | dl

            //// html | dd
                markdown: block

            /// html | ul

            - a

                b

            ///

            ////

            /////

            - c

                ///// html | div

                text

                    code

                /////

            //////

            after
            """,
            """
            <section>
            <dl>
            <dd>
            <ul>
            <li>
            <p>a</p>
            <p>b</p>
            </li>
            </ul>
            </dd>
            </dl>
            <ul>
            <li>
            <p>c</p>
            <div>
            <p>text</p>
            <pre><code>code
            </code></pre>
            </div>
            </li>
            </ul>
            </section>
            <p>after</p>
            """,
            True
        )

    def test_after_block_in_def_list(self):
        """Test a block after a definition list with a closed block."""

        self.check_markdown(
            R"""
            Term
            :   item
                /// html | div
                nested
                ///
            /// html | section
            text
            ///

            after
            """,
            """
            <dl>
            <dt>Term</dt>
            <dd>
            <p>item</p>
            <div>
            <p>nested</p>
            </div>
            </dd>
            </dl>
            <section>
            <p>text</p>
            </section>
            <p>after</p>
            """,
            True
        )

    def test_after_open_block_in_def_list(self):
        """Test that a block after a definition list with an open block is content of the open block."""

        self.check_markdown(
            R"""
            Term
            :   item
                //// html | div
                nested
            /// html | section
            text
            ///
            """,
            """
            <dl>
            <dt>Term</dt>
            <dd>
            <p>item</p>
            <div>
            <p>nested</p>
            <section>
            <p>text</p>
            </section>
            </div>
            </dd>
            </dl>
            """,
            True
        )


class TestBlocksMdInHTML(util.MdCase):
    """Test blocks with `md_in_html`."""

    extension = ['pymdownx.blocks.tab', 'pymdownx.blocks.html', 'markdown.extensions.md_in_html']
    extension_configs = {
        'pymdownx.blocks.tab': {'alternate_style': True}
    }

    def test_md_in_html_inserted_correctly(self):
        """Test that `md_in_html` inserts under the correct target."""

        self.check_markdown(
            R"""
            //// html | div.my-div

            /// tab | TEST
            <div class="mf-generated" markdown>
            Hello I'm in a div which can contain **markdown**!
            </div>
            ///

            ////
            """,
            """
            <div class="my-div">
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">TEST</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <div class="mf-generated">
            <p>Hello I'm in a div which can contain <strong>markdown</strong>!</p>
            </div>
            </div>
            </div>
            </div>
            </div>
            """,  # noqa: E501
            True
        )


class TestBlocksTab(util.MdCase):
    """Test Blocks tab cases."""

    extension = [
        'admonition',
        'pymdownx.blocks.tab',
        'pymdownx.superfences',
        'markdown.extensions.def_list',
        'pymdownx.details'
    ]
    extension_configs = {
        'pymdownx.blocks.tab': {'alternate_style': True}
    }

    def test_with_preceding_text(self):
        """Test content directly before tabs."""

        expected = r'''
            <p>foo
            <strong>foo</strong></p>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block"></div>
            </div>
            </div>
            '''  # noqa: E501

        self.check_markdown(
            R'''
            foo
            **foo**
            /// tab | Tab
            ///
            ''',
            expected,
            True
        )

    def test_nested_tabbed(self):
        """Test nested tabbed."""

        self.check_markdown(
            R'''
            //// tab | Tab
            Some *content*

            /// tab | Tab A
            - item 1

            - item 2
            ///

            /// tab | Tab B
            - item A

            - item B
            ///
            ////

            /// tab | Another Tab

            Some more content.
            ///
            ''',
            r'''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:2"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><input id="__tabbed_1_2" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab</label><label for="__tabbed_1_2">Another Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Some <em>content</em></p>
            <div class="tabbed-set tabbed-alternate" data-tabs="2:2"><input checked="checked" id="__tabbed_2_1" name="__tabbed_2" type="radio" /><input id="__tabbed_2_2" name="__tabbed_2" type="radio" /><div class="tabbed-labels"><label for="__tabbed_2_1">Tab A</label><label for="__tabbed_2_2">Tab B</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <ul>
            <li>
            <p>item 1</p>
            </li>
            <li>
            <p>item 2</p>
            </li>
            </ul>
            </div>
            <div class="tabbed-block">
            <ul>
            <li>
            <p>item A</p>
            </li>
            <li>
            <p>item B</p>
            </li>
            </ul>
            </div>
            </div>
            </div>
            </div>
            <div class="tabbed-block">
            <p>Some more content.</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_tabbed_break(self):
        """Test that tabs are properly terminated on blocks that are not under the tab."""

        self.check_markdown(
            r'''
            /// tab | Tab
            Some *content*

            And more `content`.
            ///
            Content
            ''',
            r'''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Some <em>content</em></p>
            <p>And more <code>content</code>.</p>
            </div>
            </div>
            </div>
            <p>Content</p>
            ''',  # noqa: E501
            True
        )

    def test_with_lists(self):
        """Test with lists."""

        self.check_markdown(
            '''
            - List

                /// tab | Tab
                - Paragraph

                    Paragraph
                ///
            ''',

            '''
            <ul>
            <li>
            <p>List</p>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <ul>
            <li>
            <p>Paragraph</p>
            <p>Paragraph</p>
            </li>
            </ul>
            </div>
            </div>
            </div>
            </li>
            </ul>
            ''',  # noqa: E501
            True
        )

    def test_with_big_lists(self):
        """Test details with a longer list."""

        self.check_markdown(
            '''
            - List

                /// tab | Tab
                - Paragraph

                    Paragraph

                - Paragraph

                    paragraph
                ///
            ''',
            '''
            <ul>
            <li>
            <p>List</p>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <ul>
            <li>
            <p>Paragraph</p>
            <p>Paragraph</p>
            </li>
            <li>
            <p>Paragraph</p>
            <p>paragraph</p>
            </li>
            </ul>
            </div>
            </div>
            </div>
            </li>
            </ul>
            ''',  # noqa: E501
            True
        )

    def test_with_complex_lists(self):
        """Test details in a complex list scenario."""

        self.check_markdown(
            '''
            - List

                /// tab | Tab
                -   Paragraph

                    //// tab | Tab
                    1.  Paragraph

                        Paragraph

                        Paragraph
                    ////
                ///
            ''',
            '''
            <ul>
            <li>
            <p>List</p>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <ul>
            <li>
            <p>Paragraph</p>
            <div class="tabbed-set tabbed-alternate" data-tabs="2:1"><input checked="checked" id="__tabbed_2_1" name="__tabbed_2" type="radio" /><div class="tabbed-labels"><label for="__tabbed_2_1">Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <ol>
            <li>
            <p>Paragraph</p>
            <p>Paragraph</p>
            <p>Paragraph</p>
            </li>
            </ol>
            </div>
            </div>
            </div>
            </li>
            </ul>
            </div>
            </div>
            </div>
            </li>
            </ul>
            ''',  # noqa: E501
            True
        )

    def test_definition_list(self):
        """Test with definition list."""

        self.check_markdown(
            '''
            - List

                /// tab | Tab
                Term

                :   Definition

                    More text

                :   Another
                    definition

                    Even more text
                ///
            ''',
            '''
            <ul>
            <li>
            <p>List</p>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <dl>
            <dt>Term</dt>
            <dd>
            <p>Definition</p>
            <p>More text</p>
            </dd>
            <dd>
            <p>Another
            definition</p>
            <p>Even more text</p>
            </dd>
            </dl>
            </div>
            </div>
            </div>
            </li>
            </ul>
            ''',  # noqa: E501
            True
        )

    def test_with_details(self):
        """Test with definition list."""

        self.check_markdown(
            '''
            /// tab | Output

            ???+ note "Open styled details"

                ??? danger "Nested details!"
                    And more content again.
            ///
            ''',
            '''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Output</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <details class="note" open="open">
            <summary>Open styled details</summary>
            <details class="danger">
            <summary>Nested details!</summary>
            <p>And more content again.</p>
            </details>
            </details>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_tabbed_complex_list(self):
        """Test tabbed complex list scenario."""

        self.check_markdown(
            '''
            /// tab | Tab with loose lists
            - Parent 1

                - Child 1
                - Child 2
            ///
            ''',
            '''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab with loose lists</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <ul>
            <li>
            <p>Parent 1</p>
            <ul>
            <li>Child 1</li>
            <li>Child 2</li>
            </ul>
            </li>
            </ul>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_tabbed_complex_list_unindented_content(self):
        """Test tabbed complex list scenario with un-indented content."""

        self.check_markdown(
            '''
            /// tab | Tab with loose lists
            - Parent 1

                - Child 1
                - Child 2
            ///
            - Parent 2
            ''',
            '''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab with loose lists</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <ul>
            <li>
            <p>Parent 1</p>
            <ul>
            <li>Child 1</li>
            <li>Child 2</li>
            </ul>
            </li>
            </ul>
            </div>
            </div>
            </div>
            <ul>
            <li>Parent 2</li>
            </ul>
            ''',  # noqa: E501
            True
        )

    def test_nesting_with_legacy_style(self):
        """Test nesting with legacy style admonitions."""

        self.check_markdown(
            '''
            !!! note "Admonition 1"

                Admonition 1

                /// tab | Tab 1

                Test tab 1

                !!! note "Admonition 2"

                    Admonition 2

                    //// tab | Tab 2

                    Test tab 2

                    !!! note "Admonition 3"

                        Admonition 3

                    ////
                ///
            ''',
            '''
            <div class="admonition note">
            <p class="admonition-title">Admonition 1</p>
            <p>Admonition 1</p>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab 1</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Test tab 1</p>
            <div class="admonition note">
            <p class="admonition-title">Admonition 2</p>
            <p>Admonition 2</p>
            <div class="tabbed-set tabbed-alternate" data-tabs="2:1"><input checked="checked" id="__tabbed_2_1" name="__tabbed_2" type="radio" /><div class="tabbed-labels"><label for="__tabbed_2_1">Tab 2</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Test tab 2</p>
            <div class="admonition note">
            <p class="admonition-title">Admonition 3</p>
            <p>Admonition 3</p>
            </div>
            </div>
            </div>
            </div>
            </div>
            </div>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )


class TestInnermostEnd(util.MdCase):
    """Test that the end fence always ends the innermost Block, even if the fence was meant for the outer Block."""

    extension = ['pymdownx.blocks.html', 'pymdownx.blocks.definition']

    def test_hooks(self):
        """Test that every Block is ended only once, and in the right order."""

        events = []

        class TrackBlock(block.Block):
            """Block that tracks its events."""

            NAME = 'track'
            ARGUMENT = True

            def on_create(self, parent):
                """Create."""

                events.append(f'create {self.argument}')
                return etree.SubElement(parent, 'div')

            def on_end(self, el):
                """End."""

                events.append(f'end {self.argument}')

            def on_inline_end(self, el):
                """Inline end."""

                events.append(f'inline {self.argument}')

        class TrackExtension(BlocksExtension):
            """Extension to register the Block."""

            def extendMarkdownBlocks(self, md, block_mgr):
                """Register."""

                block_mgr.register(TrackBlock, self.getConfigs())

        for nested in ('///', '////'):
            with self.subTest(nested=nested):
                events.clear()
                markdown.markdown(
                    f'/// track | a\n{nested} track | b\ntext\n///\ntext\n///',
                    extensions=[TrackExtension()]
                )
                self.assertEqual(events, ['create a', 'create b', 'end b', 'end a', 'inline b', 'inline a'])

    def test_nested_definition(self):
        """Test that a nested definition list is properly converted when it ends."""

        self.check_markdown(
            R'''
            /// html | div
            /// define
            term
            ///
            ///
            ''',
            R'''
            <div>
            <dl>
            <dt>term</dt>
            </dl>
            </div>
            ''',
            True
        )

    def test_unclosed_in_definition(self):
        """Test that a definition list is only converted once when a Block nested in it is still open."""

        self.check_markdown(
            R'''
            /// define
            /// html | div
            1. //// html | p
            ///
            ///
            ///
            ''',
            R'''
            <dl>
            <dt>
            <div>
            <ol>
            <li>
            <p></p>
            </li>
            </ol>
            </div>
            </dt>
            </dl>
            ''',
            True
        )


class TestRepeatedTests(unittest.TestCase):
    """Test blocks of text that are tested again for every line that is removed from the start."""

    LINES = 200

    def count(self, text, extensions=('pymdownx.blocks.admonition',)):
        """Return the output and how often the text was searched and options were parsed."""

        md = markdown.Markdown(extensions=list(extensions))
        search = md.parser.blockprocessors['blocks'].start_search
        search.pattern = mock.Mock(wraps=search.pattern)
        with mock.patch('pymdownx.blocks.get_frontmatter', wraps=get_frontmatter) as parse:
            html = md.convert(text)
        return html, search.pattern.search.call_count, parse.call_count

    def test_lines(self):
        """Test that the remaining lines are not searched again."""

        for extension in ('pymdownx.blocks.admonition', 'pymdownx.fancylists'):
            for line in ('# a\n', '***\n', '---\n'):
                for end in ('', 'x ///'):
                    with self.subTest(extension=extension, line=line, end=end):
                        self.assertLess(self.count(line * self.LINES + end, [extension])[1], 10)

    def test_rejected(self):
        """Test that a rejected block is not searched for, or its options parsed, for every line before it."""

        for header in (
            '/// unknown',
            '/// admonition\n    bad: option',
            '/// admonition\n    type: [}',
            '/// admonition\n    type: [1, 2]'
        ):
            with self.subTest(header=header):
                html, searches, parses = self.count('# a\n' * self.LINES + header + '\n\ntext\n\n///')
                self.assertEqual(html.count('<h1>a</h1>'), self.LINES)
                self.assertNotIn('<div', html)
                self.assertLess(searches, 10)
                self.assertLess(parses, 10)

    def test_valid_after_rejected(self):
        """Test that a valid block is still found after a rejected one."""

        html = self.count('# a\n# b\n/// unknown\n# c\n/// admonition | Title\ntext\n///')[0]
        self.assertEqual(
            html,
            '<h1>a</h1>\n<h1>b</h1>\n<p>/// unknown</p>\n<h1>c</h1>\n'
            '<div class="admonition">\n<p class="admonition-title">Title</p>\n<p>text</p>\n</div>'
        )

    def test_type_function_calls(self):
        """Test that rejected values are not checked for every line, but are checked again for every block."""

        calls = []

        def type_picky(value):
            """Only accept the value the third time."""

            calls.append(value)
            if len(calls) < 3:
                raise ValueError('Not yet')
            return value

        class Picky(block.Block):
            NAME = 'picky'
            OPTIONS = {'value': ['', type_picky]}

            def on_create(self, parent):
                """Create the element."""

                return etree.SubElement(parent, 'section')

        class PickyExtension(BlocksExtension):
            def extendMarkdownBlocks(self, md, block_mgr):
                """Register the block."""

                block_mgr.register(Picky, self.getConfigs())

        text = '# a\n' * 10 + '/// picky\n    value: x\n///'
        html = markdown.markdown(text, extensions=[PickyExtension()])
        self.assertNotIn('<section>', html)
        # Once when it is found, and once more when nothing is left before it
        self.assertEqual(len(calls), 2)

        calls.clear()
        html = markdown.markdown(f'{text}\n\n{text}', extensions=[PickyExtension()])
        self.assertEqual(html.count('<section>'), 1)
        self.assertEqual(len(calls), 3)

    def test_built_in_validation(self):
        """Test that built-in blocks are not validated for every line, unless validation is overridden."""

        class Custom(HTML):
            def on_validate(self, parent):
                """Override validation."""

                return super().on_validate(parent)

        for cls, name, argument in ((HTML, 'html', 'div['), (Caption, 'caption', '[')):
            with self.subTest(name=name):
                md = markdown.Markdown(extensions=[f'pymdownx.blocks.{name}'])
                blocks = md.parser.blockprocessors['blocks'].blocks
                self.assertTrue(issubclass(blocks[name], cls))
                with mock.patch.object(blocks[name], '_validate', autospec=True, side_effect=cls._validate) as validate:
                    html = md.convert('# a\n' * 10 + f'/// {name} | {argument}\n\ntext\n\n///')
                self.assertIn(f'/// {name}', html)
                self.assertEqual(validate.call_count, 2)

        md = markdown.Markdown(extensions=['pymdownx.blocks.html'])
        md.parser.blockprocessors['blocks'].blocks['html'] = Custom
        with mock.patch.object(Custom, '_validate', autospec=True, side_effect=HTML._validate) as validate:
            md.convert('# a\n' * 10 + '/// html | div[\n\ntext\n\n///')
        self.assertEqual(validate.call_count, 11)

    def test_text_only(self):
        """Test that a custom `on_validate` is only repeated for every line if it is not marked with `text_only`."""

        calls = []

        class Plain(block.Block):
            NAME = 'plain'
            ARGUMENT = True

            def on_validate(self, parent):
                """Only accept a specific argument."""

                calls.append(self.argument)
                return self.argument == 'good'

            def on_create(self, parent):
                """Create the element."""

                return etree.SubElement(parent, 'section')

        class Marked(Plain):
            NAME = 'marked'

            @block.text_only
            def on_validate(self, parent):
                """Mark validation."""

                return super().on_validate(parent)

        class CustomExtension(BlocksExtension):
            def extendMarkdownBlocks(self, md, block_mgr):
                """Register the blocks."""

                block_mgr.register(Plain, self.getConfigs())
                block_mgr.register(Marked, self.getConfigs())

        for name, count in (('plain', 11), ('marked', 2)):
            with self.subTest(name=name):
                calls.clear()
                html = markdown.markdown(
                    '# a\n' * 10 + f'/// {name} | bad\n///\n\n# b\n/// {name} | good\n///',
                    extensions=[CustomExtension()]
                )
                self.assertEqual(calls.count('bad'), count)
                self.assertEqual(html.count('<section>'), 1)

    def test_validation_is_repeated(self):
        """Test that a rejected block is validated again, with unaltered options."""

        seen = []

        class Picky(block.Block):
            NAME = 'picky'
            OPTIONS = {'values': [[], block.type_any]}

            def on_validate(self, parent):
                """Only accept the block the third time."""

                seen.append(list(self.options['values']))
                self.options['values'].append('altered')
                return len(seen) == 3

            def on_create(self, parent):
                """Create the element."""

                return etree.SubElement(parent, 'section')

        class PickyExtension(BlocksExtension):
            def extendMarkdownBlocks(self, md, block_mgr):
                """Register the block."""

                block_mgr.register(Picky, self.getConfigs())

        html = markdown.markdown(
            '# a\n# b\n# c\n/// picky\n    values: [1]\n\ntext\n///',
            extensions=[PickyExtension()]
        )
        self.assertEqual(seen, [[1]] * 3)
        self.assertEqual(html, '<h1>a</h1>\n<h1>b</h1>\n<h1>c</h1>\n<section>\n<p>text</p>\n</section>')

    def test_reserved_option_names(self):
        """Test that option names that cannot be passed as keywords are rejected."""

        for name in ('self', 'parent', 'arg', '1'):
            with self.subTest(name=name):
                html = self.count(f'/// admonition\n    {name}: x\n\ntext\n///')[0]
                self.assertNotIn('<div', html)
                self.assertIn('/// admonition', html)


class TestBlocksCycle(util.MdCase):
    """
    Test that a block is never moved into itself when capturing leaked content.

    If this regresses, these tests will never finish.
    """

    extension = ['pymdownx.blocks.html', 'admonition', 'pymdownx.details']

    def test_old_admonition(self):
        """Test malformed blocks with an old school admonition."""

        self.check_markdown(
            R"""
            - it

                ///// html | div.admonition

                    /// html | div.k1
                    /// html | div.admonition
                    !!! note
                //// html | div.admonition

                Term
            - x

            :   > q
            """,
            """
            <ul>
            <li>
            <p>it</p>
            <div class="admonition">
            <div class="k1">
            <div class="admonition"></div>
            </div>
            <div class="admonition note">
            <p class="admonition-title">Note</p>
            </div>
            <div class="admonition">
            <p>Term</p>
            <ul>
            <li>x</li>
            </ul>
            <p>:   &gt; q</p>
            </div>
            </div>
            </li>
            </ul>
            """,
            True
        )

    def test_old_details(self):
        """Test malformed blocks with old school details."""

        self.check_markdown(
            R"""
            - it

                ///// html | details

                    /// html | div.k1
                    /// html | details
                    ??? note
                //// html | details

                Term
            - x

            :   > q
            """,
            """
            <ul>
            <li>
            <p>it</p>
            <details>
            <div class="k1">
            <details></details>
            </div>
            <details class="note">
            <summary>Note</summary>
            </details>
            <details>
            <p>Term</p>
            <ul>
            <li>x</li>
            </ul>
            <p>:   &gt; q</p>
            </details>
            </details>
            </li>
            </ul>
            """,
            True
        )


class TestBlocksOnlyCycle(util.MdCase):
    """Test that a block is never moved into itself when only blocks are used."""

    extension = ['pymdownx.blocks.html']

    def test_malformed_blocks(self):
        """Test malformed blocks in a list."""

        self.check_markdown(
            R"""
            - w1

                ///// html | ul

                    //// html | ul
                    //// html | dl
                    /// html | dd

                        w42

                /// html | div

                ////

                /////
            """,
            """
            <ul>
            <li>
            <p>w1</p>
            <ul>
            <pre><code>//// html | ul
            //// html | dl
            /// html | dd

                w42
            </code></pre>
            <div>
            <p>////</p>
            <p>/////</p>
            </div>
            </ul>
            </li>
            </ul>
            """,
            True
        )


class TestConsecutiveBlocks(unittest.TestCase):
    """Test that many consecutive blocks do not repeatedly process the rest of the document."""

    COUNT = 4000

    def convert(self, text, **config):
        """Convert the text."""

        return markdown.markdown(
            text,
            extensions=['pymdownx.blocks.html', 'pymdownx.blocks.tab'],
            extension_configs={'pymdownx.blocks.tab': config}
        )

    def test_detab_nothing_to_remove(self):
        """Test that text is returned as is, not rebuilt, when there is no indentation to remove."""

        md = markdown.Markdown(extensions=['pymdownx.blocks.html'])
        detab = md.parser.blockprocessors['blocks'].detab_by_length

        for text, length in (('a\n    b\nc', 0), ('    a\nb', 0), ('a\n    b\nc', 4), ('  a\n    b', 4), ('abc', 4)):
            with self.subTest(text=text, length=length):
                result, rest = detab(text, length)
                self.assertIs(result, text)
                self.assertEqual(rest, '')

    def test_detab(self):
        """Test that indentation is removed up to the first line that is not indented."""

        md = markdown.Markdown(extensions=['pymdownx.blocks.html'])
        detab = md.parser.blockprocessors['blocks'].detab_by_length

        self.assertEqual(detab('    a\n\n        b\nc\n    d', 4), ('a\n\n    b', 'c\n    d'))
        self.assertEqual(detab('\n    a\nb', 4), ('\na', 'b'))

    def test_consecutive_blocks(self):
        """Test many consecutive blocks."""

        self.assertEqual(
            self.convert('/// html | div\nbody\n///\n' * self.COUNT),
            '\n'.join(['<div>\n<p>body</p>\n</div>'] * self.COUNT)
        )

    def test_consecutive_blocks_in_list_in_block(self):
        """Test many consecutive blocks in a list that is in a block."""

        result = self.convert(
            '//// html | section\n\n- item\n\n' + '    /// html | div\n    body\n    ///\n' * self.COUNT + '\n////\n'
        )
        self.assertEqual(
            result,
            '<section>\n<ul>\n<li>\n<p>item</p>\n' +
            '<div>\n<p>body</p>\n</div>\n' * self.COUNT +
            '</li>\n</ul>\n</section>'
        )

    def test_consecutive_tabs(self):
        """Test many consecutive tabs, all of which request to be selected."""

        for alternate in (False, True):
            with self.subTest(alternate_style=alternate):
                result = self.convert(
                    '/// tab | x\n    select: true\n\nbody\n///\n' * self.COUNT,
                    alternate_style=alternate
                )
                self.assertIn(f'data-tabs="1:{self.COUNT}"', result)
                self.assertEqual(result.count('<input '), self.COUNT)
                self.assertEqual(result.count('<p>body</p>'), self.COUNT)
                self.assertEqual(result.count('checked="checked"'), 1)
                self.assertIn(f'<input checked="checked" id="__tabbed_1_{self.COUNT}"', result)

    def test_nested_tab_select(self):
        """Test that selecting a tab only affects the group that the tab is in."""

        text = (
            '//// tab | A\n    select: true\n\n'
            '/// tab | A1\n///\n\n/// tab | A2\n    select: true\n///\n\n/// tab | A3\n///\n////\n\n'
            '//// tab | B\n\n/// tab | B1\n///\n////\n\n'
            '//// tab | C\n    select: true\n\n////\n'
        )
        for alternate in (False, True):
            with self.subTest(alternate_style=alternate):
                result = self.convert(text, alternate_style=alternate)
                self.assertEqual(result.count('checked="checked"'), 3)
                for tab in ('1_3', '2_2', '3_1'):
                    self.assertIn(f'<input checked="checked" id="__tabbed_{tab}"', result)
