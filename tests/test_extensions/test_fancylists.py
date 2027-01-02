"""Test cases for Details."""
from .. import util
import markdown


class TestFancyLists(util.MdCase):
    """Test fancy lists."""

    extension = ['pymdownx.fancylists', 'pymdownx.saneheaders']
    extension_configs = {}

    def test_unicode_decimal_start(self):
        """Serialize decimal markers as HTML integers."""

        for marker in ('١٢.', '１２)'):  # noqa: RUF001
            self.check_markdown(
                f'{marker} Twelve',
                f'<p>{marker} Twelve</p>'
            )

    def test_fail_case(self):
        """Test failed case."""

        self.check_markdown(
            """
            1. foo
            . bar

            1) foo
            ) bar
            """,
            """
            <ol type="1">
            <li>foo
            . bar</li>
            </ol>
            <ol type="1">
            <li>foo
            ) bar</li>
            </ol>
            """,
            True
        )

    def test_unordered(self):
        """Test unordered lists."""

        self.check_markdown(
            R'''
            - item 1
            * item 2
            + item 3
            ''',
            r'''
            <ul>
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ul>
            ''',
            True
        )

    def test_ordered(self):
        """Test ordered lists."""

        self.check_markdown(
            R'''
            1. item 1
            2. item 2
            3. item 3
            ''',
            r'''
            <ol type="1">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_ordered_paren(self):
        """Test ordered lists with parenthesis."""

        self.check_markdown(
            R'''
            1) item 1
            2) item 2
            3) item 3
            ''',
            r'''
            <ol type="1">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_ordered_generic(self):
        """Test generic ordered list."""

        self.check_markdown(
            R'''
            #. item 1
            #. item 2
            #. item 3
            ''',
            r'''
            <ol type="1">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_ordered_generic_paren(self):
        """Test generic ordered list with parenthesis."""

        self.check_markdown(
            R'''
            #) item 1
            #) item 2
            #) item 3
            ''',
            r'''
            <ol type="1">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_ordered_generic_switch(self):
        """Test generic ordered list switching over to other style."""

        self.check_markdown(
            R'''
            #. item 1
            #. item 2
            #) item 1
            #) item 2
            ''',
            r'''
            <ol type="1">
            <li>item 1</li>
            <li>item 2</li>
            </ol>
            <ol type="1">
            <li>item 1</li>
            <li>item 2</li>
            </ol>
            ''',
            True
        )

    def test_ordered_generic_inherit(self):
        """Test generic ordered list inheritance."""

        self.check_markdown(
            R'''
            i.  item i
            #.  item ii
            #.  item iii
            I.  New list
            ''',
            r'''
            <ol type="i">
            <li>item i</li>
            <li>item ii</li>
            <li>item iii</li>
            </ol>
            <ol type="I">
            <li>New list</li>
            </ol>
            ''',
            True
        )

    def test_ordered_generic_inherit_no_change(self):
        """Test generic ordered list inheritance no new list if same type."""

        self.check_markdown(
            R'''
            i.  item i
            #.  item ii
            #.  item iii
            iv. item iv
            ''',
            r'''
            <ol type="i">
            <li>item i</li>
            <li>item ii</li>
            <li>item iii</li>
            <li>item iv</li>
            </ol>
            ''',
            True
        )

    def test_ordered_generic_no_inherit_paren_to_dot(self):
        """Test that a generic list with a dot does not inherit the type of a list with a parenthesis."""

        self.check_markdown(
            """
            A)  Item A
            B)  Item B

            #.  Item 1
            #.  Item 2
            """,
            """
            <ol type="A">
            <li>Item A</li>
            <li>Item B</li>
            </ol>
            <ol type="1">
            <li>Item 1</li>
            <li>Item 2</li>
            </ol>
            """,
            True
        )

    def test_ordered_generic_no_inherit_dot_to_paren(self):
        """Test that a generic list with a parenthesis does not inherit the type of a list with a dot."""

        self.check_markdown(
            """
            i.  Item 1
            ii. Item 2
            #)  Item 1
            2)  Item 2
            """,
            """
            <ol type="i">
            <li>Item 1</li>
            <li>Item 2</li>
            </ol>
            <ol type="1">
            <li>Item 1</li>
            <li>Item 2</li>
            </ol>
            """,
            True
        )

    def test_ordered_generic_inherit_after_blank_line(self):
        """Test that a generic item still inherits the type after a blank line if the convention is the same."""

        self.check_markdown(
            """
            a)  Item a

            #)  Item b
            """,
            """
            <ol type="a">
            <li>
            <p>Item a</p>
            </li>
            <li>
            <p>Item b</p>
            </li>
            </ol>
            """,
            True
        )

    def test_roman(self):
        """Test Roman numeral lists."""

        self.check_markdown(
            R'''
            i.   item 1
            ii.  item 2
            iii. item 3
            iv.  item 4
            v.   item 5
            vi.  item 6
            ''',
            r'''
            <ol type="i">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            <li>item 4</li>
            <li>item 5</li>
            <li>item 6</li>
            </ol>
            ''',
            True
        )

    def test_roman_paren(self):
        """Test Roman numeral lists with parenthesis."""

        self.check_markdown(
            R'''
            i)   item 1
            ii)  item 2
            iii) item 3
            ''',
            r'''
            <ol type="i">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_roman_upper(self):
        """Test Roman numeral uppercase lists."""

        self.check_markdown(
            R'''
            I.   item 1
            II.  item 2
            III. item 3
            ''',
            r'''
            <ol type="I">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_roman_upper_paren(self):
        """Test Roman numeral uppercase lists with parenthesis."""

        self.check_markdown(
            R'''
            I)   item 1
            II)  item 2
            III) item 3
            ''',
            r'''
            <ol type="I">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_alpha(self):
        """Test alphabetical lists."""

        self.check_markdown(
            R'''
            a. item 1
            b. item 2
            c. item 3
            ''',
            r'''
            <ol type="a">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_alpha_paren(self):
        """Test alphabetical lists with parenthesis."""

        self.check_markdown(
            R'''
            a) item 1
            b) item 2
            c) item 3
            ''',
            r'''
            <ol type="a">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_alpha_upper(self):
        """Test alphabetical uppercase lists."""

        self.check_markdown(
            R'''
            A.  item 1
            B.  item 2
            C.  item 3
            ''',
            r'''
            <ol type="A">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_alpha_upper_paren(self):
        """Test alphabetical uppercase lists with parenthesis."""

        self.check_markdown(
            R'''
            A) item 1
            B) item 2
            C) item 3
            ''',
            r'''
            <ol type="A">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_alpha_two_spaces(self):
        """Test alphabetical two space uppercase requirement."""

        self.check_markdown(
            R'''
            A.  item 1
            A. item 2
            ''',
            R'''
            <ol type="A">
            <li>item 1
            A. item 2</li>
            </ol>
            ''',
            True
        )

    def test_roman_alpha(self):
        """Test behavior of alphabetical and Roman numeral."""

        self.check_markdown(
            R'''
            v) item 1
            a) item 2

            i. item 1
            a. item 1
            b. item 2

            ''',
            r'''
            <ol start="22" type="a">
            <li>item 1</li>
            <li>item 2</li>
            </ol>
            <ol type="i">
            <li>item 1</li>
            </ol>
            <ol type="a">
            <li>item 1</li>
            <li>item 2</li>
            </ol>
            ''',
            True
        )

    def test_alpha_i_after_blank_line(self):
        """Test lowercase i after a blank line in an alphabetical list."""

        self.check_markdown(
            R'''
            h. one

            i. two
            ''',
            R'''
            <ol start="8" type="a">
            <li>
            <p>one</p>
            </li>
            <li>
            <p>two</p>
            </li>
            </ol>
            ''',
            True
        )

    def test_alpha_i_after_blank_line_upper(self):
        """Test uppercase I after a blank line in an alphabetical list."""

        self.check_markdown(
            R'''
            H.  one

            I.  two
            ''',
            R'''
            <ol start="8" type="A">
            <li>
            <p>one</p>
            </li>
            <li>
            <p>two</p>
            </li>
            </ol>
            ''',
            True
        )

    def test_bad_roman(self):
        """Test bad Roman numeral."""

        self.check_markdown(
            R'''
            iviv. item 1
            ''',
            R'''
            <p>iviv. item 1</p>
            ''',
            True
        )


    def test_roman_start(self):
        """Test bad Roman numeral."""

        self.check_markdown(
            R'''
            iv. item 1
            v.  item 2
            ''',
            R'''
            <ol start="4" type="i">
            <li>item 1</li>
            <li>item 2</li>
            </ol>
            ''',
            True
        )

    def test_roman_two_spaces(self):
        """Test Roman numeral two space uppercase requirement."""

        self.check_markdown(
            R'''
            I.  item 1
            I. item 2
            ''',
            R'''
            <ol type="I">
            <li>item 1
            I. item 2</li>
            </ol>
            ''',
            True
        )

    def test_roman_relaxed(self):
        """Test cases related to our less strict approach."""

        self.check_markdown(
            R'''
            iiii.  item 1

            MCCCCCCVI. item 1
            ''',
            R'''
            <ol start="4" type="i">
            <li>item 1</li>
            </ol>
            <ol start="1606" type="I">
            <li>item 1</li>
            </ol>
            ''',
            True
        )

    def test_list_nested_same_line(self):
        """Test list nested on same line."""

        self.check_markdown(
            R'''
            a) a) subitem1
                b) subitem2
            ''',
            R'''
            <ol type="a">
            <li>
            <ol type="a">
            <li>subitem1</li>
            <li>subitem2</li>
            </ol>
            </li>
            </ol>
            ''',
            True
        )

    def test_indented_content(self):
        """Test indented content."""

        self.check_markdown(
            R'''
            #.  A paragraph
                that is short.

                Another paragraph.

                #. A sublist

                Another paragraph.

            #. A new list item.
            ''',
            R'''
            <ol type="1">
            <li>
            <p>A paragraph
                that is short.</p>
            <p>Another paragraph.</p>
            <ol type="1">
            <li>A sublist</li>
            </ol>
            <p>Another paragraph.</p>
            </li>
            <li>
            <p>A new list item.</p>
            </li>
            </ol>
            ''',
            True
        )

    def test_unindented_content(self):
        """Test indented content with unindented lines."""

        self.check_markdown(
            R'''
            #.  A paragraph
            that is short.

                Another paragraph
            with unindented lines.

                #.  A sublist
                with unindented lines.

            #.  A new list item.
            ''',
            R'''
            <ol type="1">
            <li>
            <p>A paragraph
            that is short.</p>
            <p>Another paragraph
            with unindented lines.</p>
            <ol type="1">
            <li>A sublist
            with unindented lines.</li>
            </ol>
            </li>
            <li>
            <p>A new list item.</p>
            </li>
            </ol>
            ''',
            True
        )

    def test_header_case(self):
        """Test case where list follows header."""

        self.check_markdown(
            R'''
            Tight List:

            * # Header1
            Line 1-2 - **not** a header *or* paragraph!
            * # Header2
            Line 2-2 - not a header or paragraph!

            Loose List:

            * # Header1
            Line 1-2 - *a* paragraph

            * # Header2
            Line 2-2 - a paragraph
            ''',
            R'''
            <p>Tight List:</p>
            <ul>
            <li>
            <h1>Header1</h1>
            Line 1-2 - <strong>not</strong> a header <em>or</em> paragraph!</li>
            <li>
            <h1>Header2</h1>
            Line 2-2 - not a header or paragraph!</li>
            </ul>
            <p>Loose List:</p>
            <ul>
            <li>
            <h1>Header1</h1>
            <p>Line 1-2 - <em>a</em> paragraph</p>
            </li>
            <li>
            <h1>Header2</h1>
            <p>Line 2-2 - a paragraph</p>
            </li>
            </ul>
            ''',
            True
        )

    def test_mixed_nesting_case(self):
        """Test mixed nesting case."""

        self.check_markdown(
            R'''
            * item 1
                * item 1-1
                * item 1-2
                    * item 1-2-1
            * item 2
            * item 3
            * item 4
                * item 4-1
                * item 4-2
                * item 4-3

                    Paragraph under item 4-3

                Paragraph under item 4
            ''',
            R'''
            <ul>
            <li>item 1<ul>
            <li>item 1-1</li>
            <li>item 1-2<ul>
            <li>item 1-2-1</li>
            </ul>
            </li>
            </ul>
            </li>
            <li>item 2</li>
            <li>item 3</li>
            <li>
            <p>item 4</p>
            <ul>
            <li>item 4-1</li>
            <li>item 4-2</li>
            <li>
            <p>item 4-3</p>
            <p>Paragraph under item 4-3</p>
            </li>
            </ul>
            <p>Paragraph under item 4</p>
            </li>
            </ul>
            ''',
            True
        )

    def test_tight_loose_mix(self):
        """Test inconsistent loose and tight list item spacing."""

        self.check_markdown(
            R'''
            * item 1
            * item 2

            * item 3
            * item 4
            ''',
            R'''
            <ul>
            <li>item 1</li>
            <li>
            <p>item 2</p>
            </li>
            <li>
            <p>item 3</p>
            </li>
            <li>item 4</li>
            </ul>
            ''',
            True
        )

    def test_roman_mitigation(self):
        """Test mitigation for conflict case with alphabetical lists."""

        self.check_markdown(
            R'''
            IIIII. Roman numeral V

            ---

            VIIIII. Roman numeral X

            ---

            XXXXX. Roman numeral L

            ---

            LXXXXX. Roman numeral C

            ---

            CCCCC. Roman numeral D

            ---

            DCCCCC. Roman numeral M

            /// fancylists | start=5 type=I
            V.  Alternate work around
            ///
            ''',
            R'''
            <ol start="5" type="I">
            <li>Roman numeral V</li>
            </ol>
            <hr />
            <ol start="10" type="I">
            <li>Roman numeral X</li>
            </ol>
            <hr />
            <ol start="50" type="I">
            <li>Roman numeral L</li>
            </ol>
            <hr />
            <ol start="100" type="I">
            <li>Roman numeral C</li>
            </ol>
            <hr />
            <ol start="500" type="I">
            <li>Roman numeral D</li>
            </ol>
            <hr />
            <ol start="1000" type="I">
            <li>Roman numeral M</li>
            </ol>
            <ol start="5" type="I">
            <li>Alternate work around</li>
            </ol>
            ''',
            True
        )

    def test_alpha_mitigation_start(self):
        """Test mitigation for conflict case with Roman numeral lists with explicit start."""

        self.check_markdown(
            R'''
            /// fancylists | start=3 type=a
            i.  Workaround
            j.  Workaround
            ///
            ''',
            R'''
            <ol start="3" type="a">
            <li>Workaround</li>
            <li>Workaround</li>
            </ol>
            ''',
            True
        )


    def test_alpha_mitigation(self):
        """Test mitigation for conflict case with Roman numeral lists with explicit start."""

        self.check_markdown(
            R'''
            /// fancylists | type=a
            i.  Workaround
            j.  Workaround
            ///

            /// fancylists | type=a
            i)  Workaround
            j)  Workaround
            ///
            ''',
            R'''
            <ol start="9" type="a">
            <li>Workaround</li>
            <li>Workaround</li>
            </ol>
            <ol start="9" type="a">
            <li>Workaround</li>
            <li>Workaround</li>
            </ol>
            ''',
            True
        )

    def test_alpha_mitigation_switch(self):
        """Test mitigation for conflict case with Roman numeral lists."""

        self.check_markdown(
            R'''
            /// fancylists | type=a
            i.  Workaround
            j)  Workaround
            ///
            ''',
            R'''
            <ol start="9" type="a">
            <li>Workaround</li>
            </ol>
            <ol start="10" type="a">
            <li>Workaround</li>
            </ol>
            ''',
            True
        )

    def test_alpha_mitigation_complex(self):
        """Test mitigation for complex conflict case with Roman numeral lists."""

        self.check_markdown(
            R'''
            /// fancylists | type=a
            i.  Workaround

                Workaround

            j.  Workaround
            ///
            ''',
            R'''
            <ol start="9" type="a">
            <li>
            <p>Workaround</p>
            <p>Workaround</p>
            </li>
            <li>
            <p>Workaround</p>
            </li>
            </ol>
            ''',
            True
        )

    def test_alpha_mitigation_ul_ignored(self):
        """Test that mitigation won't target unordered lists."""

        self.check_markdown(
            R'''
            /// fancylists | type=a
            -  Workaround

                Workaround

            -  Workaround
            ///
            ''',
            R'''
            <ul>
            <li>
            <p>Workaround</p>
            <p>Workaround</p>
            </li>
            <li>
            <p>Workaround</p>
            </li>
            </ul>
            ''',
            True
        )

    def test_alpha_mitigation_generic(self):
        """Test that mitigation works on generic."""

        self.check_markdown(
            R'''
            /// fancylists | start=9 type=a
            #.  Workaround

                Workaround

            #. Workaround
            ///
            ''',
            R'''
            <ol start="9" type="a">
            <li>
            <p>Workaround</p>
            <p>Workaround</p>
            </li>
            <li>
            <p>Workaround</p>
            </li>
            </ol>
            ''',
            True
        )

    def test_alpha_mitigation_generic_no_start(self):
        """Test that mitigation works on generic with no start."""

        self.check_markdown(
            R'''
            /// fancylists | type=a
            #.  Workaround

                Workaround

            #. Workaround
            ///
            ''',
            R'''
            <ol type="a">
            <li>
            <p>Workaround</p>
            <p>Workaround</p>
            </li>
            <li>
            <p>Workaround</p>
            </li>
            </ol>
            ''',
            True
        )

    def test_mitigation_roman(self):
        """Test that ambiguous Roman numerals of the matching case are forced."""

        self.check_markdown(
            R'''
            /// fancylists | type=I
            V.  item 5
            VI. item 6
            ///

            /// fancylists | type=i
            x. item 10
            xi. item 11
            ///
            ''',
            R'''
            <ol start="5" type="I">
            <li>item 5</li>
            <li>item 6</li>
            </ol>
            <ol start="10" type="i">
            <li>item 10</li>
            <li>item 11</li>
            </ol>
            ''',
            True
        )

    def test_mitigation_wrong_case_roman(self):
        """Test that a list is not forced, or relabeled, when the Roman numeral case does not match."""

        self.check_markdown(
            R'''
            /// fancylists | type=I
            i. item 1
            ii. item 2
            iii. item 3
            ///

            /// fancylists | type=I
            ii. item 2
            iii. item 3
            ///

            /// fancylists | type=i
            II. item 2
            III. item 3
            ///
            ''',
            R'''
            <ol type="i">
            <li>item 1</li>
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            <ol start="2" type="i">
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            <ol start="2" type="I">
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_mitigation_wrong_case_first_item(self):
        """Test that a mismatched first item is not joined with later items that match the forced type."""

        self.check_markdown(
            R'''
            /// fancylists | type=I
            i. item 1
            II. item 2
            ///

            /// fancylists | type=I
            ii. item 2
            III. item 3
            ///
            ''',
            R'''
            <ol type="i">
            <li>item 1</li>
            </ol>
            <ol start="2" type="I">
            <li>item 2</li>
            </ol>
            <ol start="2" type="i">
            <li>item 2</li>
            </ol>
            <ol start="3" type="I">
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_mitigation_wrong_case_alpha(self):
        """Test that a list is not forced when the alphabetical case does not match."""

        self.check_markdown(
            R'''
            /// fancylists | type=a
            B.  item 2
            C.  item 3
            ///
            ''',
            R'''
            <ol start="2" type="A">
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_mitigation_wrong_type_keep_start(self):
        """Test that an explicit start is kept when the type cannot be forced."""

        self.check_markdown(
            R'''
            /// fancylists | start=5 type=I
            ii. item 5
            iii. item 6
            ///
            ''',
            R'''
            <ol start="5" type="i">
            <li>item 5</li>
            <li>item 6</li>
            </ol>
            ''',
            True
        )

    def test_mitigation_no_force_alpha(self):
        """Test case that can't be forced."""

        self.check_markdown(
            R'''
            /// fancylists | type=a
            1. Can't force
            ///
            ''',
            R'''
            <ol type="1">
            <li>Can't force</li>
            </ol>
            ''',
            True
        )

    def test_mitigation_bad_type(self):
        """Test bad type in mitigation."""

        self.check_markdown(
            R'''
            /// fancylists | type=j

            1. Can't force
            ///
            ''',
            R'''
            <p>/// fancylists | type=j</p>
            <ol type="1">
            <li>Can't force
            ///</li>
            </ol>
            ''',
            True
        )

    def test_mitigation_no_type(self):
        """Test no type in mitigation."""

        self.check_markdown(
            R'''
            /// fancylists |

            a. Can't force
            ///
            ''',
            R'''
            <p>/// fancylists |</p>
            <ol type="a">
            <li>Can't force
            ///</li>
            </ol>
            ''',
            True
        )

    def test_mitigation_only_start(self):
        """Test no type in mitigation."""

        self.check_markdown(
            R'''
            /// fancylists | start=5

            a. item 5
            ///
            ''',
            R'''
            <ol start="5" type="a">
            <li>item 5</li>
            </ol>
            ''',
            True
        )


class TestFancyListsStyle(util.MdCase):
    """Test fancy lists."""

    extension = ['pymdownx.fancylists', 'pymdownx.saneheaders']
    extension_configs = {
        'pymdownx.fancylists': {
            'inject_style': True
        }
    }

    def test_inject_style_not_forced(self):
        """Test that the injected style represents the actual type when it cannot be forced."""

        self.check_markdown(
            R'''
            /// fancylists | type=I
            ii. item 2
            iii. item 3
            ///
            ''',
            R'''
            <ol start="2" style="list-style-type: lower-roman;" type="i">
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_inject_style(self):
        """Test injecting styles."""

        self.check_markdown(
            R'''
            i. Item i
            ''',
            R'''
            <ol style="list-style-type: lower-roman;" type="i">
            <li>Item i</li>
            </ol>
            ''',
            True
        )

    def test_inject_style_force(self):
        """Test injecting styles in forced lists."""

        self.check_markdown(
            R'''
            /// fancylists | type=i
            v. Item v
            ///
            ''',
            R'''
            <ol start="5" style="list-style-type: lower-roman;" type="i">
            <li>Item v</li>
            </ol>
            ''',
            True
        )


class TestFancyListsClass(util.MdCase):
    """Test fancy lists."""

    extension = ['pymdownx.fancylists', 'pymdownx.saneheaders']
    extension_configs = {
        'pymdownx.fancylists': {
            'inject_class': True
        }
    }

    def test_inject_class_not_forced(self):
        """Test that the injected class represents the actual type when it cannot be forced."""

        self.check_markdown(
            R'''
            /// fancylists | type=I
            ii. item 2
            iii. item 3
            ///
            ''',
            R'''
            <ol class="fancylists-lower-roman" start="2" type="i">
            <li>item 2</li>
            <li>item 3</li>
            </ol>
            ''',
            True
        )

    def test_inject_class(self):
        """Test injecting class."""

        self.check_markdown(
            R'''
            i. Item i
            ''',
            R'''
            <ol class="fancylists-lower-roman" type="i">
            <li>Item i</li>
            </ol>
            ''',
            True
        )

    def test_inject_class_force(self):
        """Test injecting class in forced lists."""

        self.check_markdown(
            R'''
            /// fancylists | type=i
            v. Item v
            ///
            ''',
            R'''
            <ol class="fancylists-lower-roman" start="5" type="i">
            <li>Item v</li>
            </ol>
            ''',
            True
        )


class TestFancyListsDisableAlpha(util.MdCase):
    """Test fancy lists."""

    extension = ['pymdownx.fancylists', 'pymdownx.saneheaders']
    extension_configs = {
        'pymdownx.fancylists': {
            'additional_ordered_styles': ['roman', 'generic']
        }
    }

    def test_no_alpha(self):
        """Test lists when alphabetical lists is disabled."""

        self.check_markdown(
            R'''
            i.  item 1
            ii. item 2

            a. item 1

            V.  item 1
            ''',
            R'''
            <ol type="i">
            <li>item 1</li>
            <li>item 2</li>
            </ol>
            <p>a. item 1</p>
            <ol start="5" type="I">
            <li>item 1</li>
            </ol>
            ''',
            True
        )

    def test_no_alpha_force(self):
        """Test attempting to force alphabetical when they are disabled."""

        self.check_markdown(
            R'''
            /// fancylists | type=a

            i. item 1
            j. item 2
            ///
            ''',
            R'''
            <p>/// fancylists | type=a</p>
            <ol type="i">
            <li>item 1
            j. item 2
            ///</li>
            </ol>
            ''',
            True
        )


class TestFancyListsDisableRoman(util.MdCase):
    """Test fancy lists."""

    extension = ['pymdownx.fancylists', 'pymdownx.saneheaders']
    extension_configs = {
        'pymdownx.fancylists': {
            'additional_ordered_styles': ['alpha', 'generic']
        }
    }

    def test_no_roman(self):
        """Test lists when Roman numerals lists is disabled."""

        self.check_markdown(
            R'''
            i. item 1
            ii. item 2

            a. item 2

            V.  item 1
            ''',
            R'''
            <ol start="9" type="a">
            <li>
            <p>item 1
            ii. item 2</p>
            </li>
            <li>
            <p>item 2</p>
            </li>
            </ol>
            <ol start="22" type="A">
            <li>item 1</li>
            </ol>
            ''',
            True
        )

    def test_no_roman_force(self):
        """Test attempting to force Roman numerals when they are disabled."""

        self.check_markdown(
            R'''
            /// fancylists | type=i

            v. item 1
            vi. item 2
            ///
            ''',
            R'''
            <p>/// fancylists | type=i</p>
            <ol start="22" type="a">
            <li>item 1
            vi. item 2
            ///</li>
            </ol>
            ''',
            True
        )


class TestFancyListsConsecutive(util.MdCase):
    """Test many lists, of different types, in one block."""

    extension = [
        'pymdownx.fancylists',
        'pymdownx.saneheaders',
        'pymdownx.superfences',
        'pymdownx.blocks.html',
        'markdown.extensions.tables',
        'markdown.extensions.md_in_html'
    ]

    def test_type_changes(self):
        """Test ordered and unordered lists changing type on every line."""

        self.check_markdown(
            R'''
            1. a
            - b
            1) c
            ii. d
            II. e
            * f
            ''',
            R'''
            <ol type="1">
            <li>a</li>
            </ol>
            <ul>
            <li>b</li>
            </ul>
            <ol type="1">
            <li>c</li>
            </ol>
            <ol start="2" type="i">
            <li>d</li>
            </ol>
            <ol start="2" type="I">
            <li>e</li>
            </ol>
            <ul>
            <li>f</li>
            </ul>
            ''',
            True
        )

    def test_header_after_type_change(self):
        """Test that an underlined header is still recognized where a new list would start."""

        self.check_markdown(
            R'''
            - a
            1. b
            ===
            1. c
            ''',
            R'''
            <ul>
            <li>a</li>
            </ul>
            <h1>1. b</h1>
            <ol type="1">
            <li>c</li>
            </ol>
            ''',
            True
        )

    def test_table_after_type_change(self):
        """Test that a table is still recognized where a new list would start."""

        self.check_markdown(
            R'''
            - a
            1. b | c
            --- | ---
            d | e
            ''',
            R'''
            <ul>
            <li>a</li>
            </ul>
            <table>
            <thead>
            <tr>
            <th>1. b</th>
            <th>c</th>
            </tr>
            </thead>
            <tbody>
            <tr>
            <td>d</td>
            <td>e</td>
            </tr>
            </tbody>
            </table>
            ''',
            True
        )

    def test_open_block_before_type_change(self):
        """Test that a list still goes under the Block that the previous list item opened."""

        self.check_markdown(
            R'''
            1. /// html | div
            - a
            ''',
            R'''
            <ol type="1">
            <li>
            <div>
            <ul>
            <li>a</li>
            </ul>
            </div>
            </li>
            </ol>
            ''',
            True
        )

    def test_block_after_invalid_block(self):
        """Test that a Block is still recognized when an earlier list contains an invalid Block."""

        self.check_markdown(
            R'''
            - a
            /// invalid
            1. b
            /// html | div
            c
            ///
            ''',
            R'''
            <ul>
            <li>a
            /// invalid</li>
            </ul>
            <ol type="1">
            <li>b</li>
            </ol>
            <div>
            <p>c</p>
            </div>
            ''',
            True
        )

    def test_remaining_lines_not_rescanned(self):
        """Test that changing the list type does not cause all the remaining lines to be scanned again."""

        md = markdown.Markdown(extensions=self.extension)
        hr = md.parser.blockprocessors['hr']
        original = hr.test
        scanned = []

        def test(parent, block):
            """Track how much text is scanned."""

            scanned.append(len(block))
            return original(parent, block)

        hr.test = test
        source = '- a\n1. b\n' * 200
        self.assertEqual(md.convert(source).count('<li>'), 400)
        self.assertLess(sum(scanned), len(source) * 4)


class TestFancyListsNestedBlocks(util.MdCase):
    """Test Blocks nested in the FancyLists Block when there is no ordered list to force."""

    extension = ['pymdownx.fancylists', 'pymdownx.blocks.html', 'pymdownx.blocks.caption']

    def test_same_length_fences(self):
        """Test a nested Block with the same fence length."""

        self.check_markdown(
            R'''
            /// fancylists | type=A
            - /// html | div
            ///
            ///
            ''',
            R'''
            <ul>
            <li>
            <div></div>
            </li>
            </ul>
            ''',
            True
        )

    def test_caption(self):
        """Test a caption, which moves the element that is before it."""

        self.check_markdown(
            R'''
            //// fancylists | type=A
            /// caption
            text
            ///
            ////
            ''',
            R'''
            <figure>
            <figcaption>
            <p>text</p>
            </figcaption>
            </figure>
            ''',
            True
        )


class TestFancyListsEmptySibling(util.MdCase):
    """Test lists that follow an empty list element."""

    extension = ['pymdownx.fancylists', 'pymdownx.blocks.html', 'markdown.extensions.md_in_html']

    def test_unordered_after_empty_block(self):
        """Test an unordered list after an empty list created with a Block."""

        self.check_markdown(
            R'''
            /// html | ul
            ///

            - item
            ''',
            R'''
            <ul></ul>
            <ul>
            <li>item</li>
            </ul>
            ''',
            True
        )

    def test_unordered_after_empty_html(self):
        """Test an unordered list after an empty list created with raw HTML."""

        self.check_markdown(
            R'''
            <ul markdown="1"></ul>

            - item
            ''',
            R'''
            <ul></ul>
            <ul>
            <li>item</li>
            </ul>
            ''',
            True
        )

    def test_ordered_after_empty_block(self):
        """Test an ordered list after an empty list created with a Block."""

        self.check_markdown(
            R'''
            /// html | ol
            ///

            1. item
            ''',
            R'''
            <ol></ol>
            <ol type="1">
            <li>item</li>
            </ol>
            ''',
            True
        )

    def test_ordered_after_empty_html(self):
        """Test an ordered list after an empty list created with raw HTML."""

        self.check_markdown(
            R'''
            <ol markdown="1"></ol>

            1. item
            ''',
            R'''
            <ol></ol>
            <ol type="1">
            <li>item</li>
            </ol>
            ''',
            True
        )
