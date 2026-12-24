"""Using the "tab" Blocks extension, test general cases for Blocks."""
from ... import util
import unittest
from pymdownx.blocks import block
import markdown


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

    def test_type_integer(self):
        """Test `type_integer`."""

        self.assertEqual(3, block.type_integer(3))
        self.assertEqual(3, block.type_integer(3.0))
        with self.assertRaises(ValueError):
            block.type_integer(3.3)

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
