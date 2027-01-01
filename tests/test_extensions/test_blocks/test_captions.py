"""Test cases for Blocks (caption)."""
import re
import markdown
from ... import util


class TestBlocksCaption(util.MdCase):
    """Test Blocks caption cases with default configuration."""

    extension = ['pymdownx.blocks.caption', 'md_in_html', 'pymdownx.blocks.html']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'auto': False
        }
    }

    def test_caption(self):
        """Test basic caption."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// caption
            This is the caption.
            ///
            ''',
            R'''
            <figure>
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p>This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_with_markdown(self):
        """Test caption with markdown."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// caption
            This is the **caption**.
            ///
            ''',
            R'''
            <figure>
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p>This is the <strong>caption</strong>.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_image_caption(self):
        """Test image caption."""

        self.check_markdown(
            R'''
            ![Alt text](/path/to/img.jpg)
            /// caption
            This is the caption.
            ///
            ''',
            R'''
            <figure>
            <p><img alt="Alt text" src="/path/to/img.jpg" /></p>
            <figcaption>
            <p>This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_nested_caption(self):
        """Test nested caption."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// caption
            This is the nested caption.
            ///
            /// caption
            This is the caption.
            ///
            ''',
            R'''
            <figure>
            <figure>
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p>This is the nested caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p>This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_in_figure_block(self):
        """Test that captions are injected into existing figures."""

        self.check_markdown(
            R"""
            <figure markdown>
            Some content
            </figure>
            /// caption
            Caption.
            ///

            /// html | figure
            Some content
            ///
            /// caption
            Caption.
            ///
            """,
            """
            <figure>
            <p>Some content</p>
            <figcaption>
            <p>Caption.</p>
            </figcaption>
            </figure>
            <figure>
            <p>Some content</p>
            <figcaption>
            <p>Caption.</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_caption_not_in_figure_block(self):
        """Test that captions are not injected into existing figures that already have captions."""

        self.check_markdown(
            R"""
            <figure markdown>
            Some content

            <figcaption markdown>
            Existing caption
            </figcaption>

            </figure>
            /// caption
            Caption.
            ///

            /// html | figure
            Some content
            //// html | figcaption
            Existing caption
            ////
            ///
            /// caption
            Caption.
            ///
            """,
            R"""
            <figure>
            <figure>
            <p>Some content</p>
            <figcaption>
            <p>Existing caption</p>
            </figcaption>
            </figure>
            <figcaption>
            <p>Caption.</p>
            </figcaption>
            </figure>
            <figure>
            <figure>
            <p>Some content</p>
            <figcaption>
            <p>Existing caption</p>
            </figcaption>
            </figure>
            <figcaption>
            <p>Caption.</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_manual_prepend(self):
        """Test manual prepend."""

        self.check_markdown(
            R"""
            Text
            /// caption | <
            Prepended
            ///

            Text
            /// caption | >
            Appended
            ///
            """,
            R"""
            <figure>
            <figcaption>
            <p>Prepended</p>
            </figcaption>
            <p>Text</p>
            </figure>
            <figure>
            <p>Text</p>
            <figcaption>
            <p>Appended</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_caption_inline_id(self):
        """Test caption with inline shorthand ID."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | #custom-id
            Caption text.
            ///
            ''',
            R'''
            <figure id="custom-id">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_id_prepend(self):
        """Test caption with inline shorthand ID and prepend marker."""

        self.check_markdown(
            R'''
            Text
            /// figure-caption | < #custom-prepend
            Prepended caption.
            ///
            ''',
            R'''
            <figure id="custom-prepend">
            <figcaption>
            <p>Prepended caption.</p>
            </figcaption>
            <p>Text</p>
            </figure>
            ''',
            True
        )

    def test_caption_inline_id_with_extra_token(self):
        """Ensure inline shorthand ID with extra tokens is rejected."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption | #custom-id extra
            Caption text.
            ///
            """,
            """
            <p>Paragraph
            /// figure-caption | #custom-id extra
            Caption text.
            ///</p>
            """,
            True
        )

    def test_caption_inline_id_invalid_identifier(self):
        """Ensure inline shorthand ID with invalid characters is rejected."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption | #invalid!
            Caption text.
            ///
            """,
            """
            <p>Paragraph
            /// figure-caption | #invalid!
            Caption text.
            ///</p>
            """,
            True
        )

    def test_caption_inline_css_escapes(self):
        """Test that CSS escapes in the inline selector are resolved."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | #a\.b.md\:flex[title="say \"hi\""]
            Caption text.
            ///
            ''',
            R'''
            <figure class="md:flex" id="a.b" title="say &quot;hi&quot;">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_css_escapes_merge_classes(self):
        """Test that an escaped class is resolved before it is merged with the classes from `attrs`."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | .md\:flex.\6f ther
                attrs: {class: other}

            Caption text.
            ///
            ''',
            R'''
            <figure class="md:flex other">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_table_caption_inline_id(self):
        """Test table caption with inline shorthand ID."""

        self.check_markdown(
            R'''
            Paragraph
            /// table-caption | #custom-table
            Table caption text.
            ///
            ''',
            R'''
            <figure id="custom-table">
            <p>Paragraph</p>
            <figcaption>
            <p>Table caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_id_attribute_override(self):
        """Ensure inline shorthand ID does not override attribute-defined ID."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | #inline-id
                attrs: {id: attribute-id}
            Caption text.
            ///
            ''',
            R'''
            <figure id="attribute-id">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_bad_header(self):
        """Test a bad header."""

        self.check_markdown(
            R"""
            Test
            /// caption | bad
            ///
            """,
            """
            <p>Test
            /// caption | bad
            ///</p>
            """,
            True
        )

    def test_table_caption_multiple_inline_id_not_allowed(self):
        """Ensure multiple inline shorthand IDs are rejected."""

        self.check_markdown(
            R"""
            Paragraph
            /// table-caption | #id1#id2
            Table caption text.
            ///
            """,
            """
            <p>Paragraph
            /// table-caption | #id1#id2
            Table caption text.
            ///</p>
            """,
            True
        )

    def test_caption_inline_class_invalid_identifier(self):
        """Ensure inline shorthand classes with invalid characters is rejected."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption | .invalid!
            Caption text.
            ///
            """,
            """
            <p>Paragraph
            /// figure-caption | .invalid!
            Caption text.
            ///</p>
            """,
            True
        )

    def test_caption_inline_class(self):
        """Test caption with inline shorthand class."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | .custom-class
            Caption text.
            ///
            ''',
            R'''
            <figure class="custom-class">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_multiple_inline_class(self):
        """Test caption with multiple inline shorthand class."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | .custom-class1.custom-class2
            Caption text.
            ///
            ''',
            R'''
            <figure class="custom-class1 custom-class2">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_class_and_id(self):
        """Test caption with inline shorthand class and id."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | .custom-class#custom-id
            Caption text.
            ///
            ''',
            R'''
            <figure class="custom-class" id="custom-id">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_class_attribute_merge(self):
        """Ensure inline shorthand class merges with attribute-defined class."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | .inline-class
                attrs: {class: attribute-class}
            Caption text.
            ///
            ''',
            R'''
            <figure class="attribute-class inline-class">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_class_unique(self):
        """Ensure inline shorthand classes are unique."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | .custom-class.custom-class
            Caption text.
            ///
            ''',
            R'''
            <figure class="custom-class">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_class_attribute_unique(self):
        """Ensure inline shorthand classes and attribute classes are unique after merging."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | .custom-class
                attrs: {class: custom-class}
            Caption text.
            ///
            ''',
            R'''
            <figure class="custom-class">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_arbitrary_attribute(self):
        """Ensure inline shorthand classes and attribute classes are unique after merging."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | .custom-class[data="test"]
            Caption text.
            ///
            ''',
            R'''
            <figure class="custom-class" data="test">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )


class TestBlocksCaptionClass(util.MdCase):
    """Test caption classes."""

    extension = ['pymdownx.blocks.caption', 'md_in_html', 'pymdownx.blocks.html']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'types': [
                {"name": "figure-class", "classes": "class1 class2"}
            ]
        }
    }

    def test_class_insertion(self):
        """Test class insertion."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-class
            This is the caption.
            ///
            ''',
            R'''
            <figure class="class1 class2">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p>This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_class_insertion_existing_figure(self):
        """Test class insertion on existing figure."""

        self.check_markdown(
            R'''
            /// html | figure
            A paragraph with a caption.
            ///
            /// figure-class
            This is the caption.
            ///
            ''',
            R'''
            <figure class="class1 class2">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p>This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_class_insertion_existing_class(self):
        """Test class insertion on existing figure with existing class."""

        self.check_markdown(
            R'''
            /// html | figure.class1
            A paragraph with a caption.
            ///
            /// figure-class
            This is the caption.
            ///
            ''',
            R'''
            <figure class="class1 class2">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p>This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )


class TestBlocksCaptionPrefix(util.MdCase):
    """Test Blocks caption cases with enabled `auto`."""

    extension = ['pymdownx.blocks.caption', 'md_in_html']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'auto': False
        }
    }

    def test_caption(self):
        """Test basic caption with `auto`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption | 1
            This is the caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_consecutive_captions(self):
        """Test consecutive captions with `auto`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption | 1
            This is the caption.
            ///

            A paragraph with a caption.
            /// figure-caption | 2
            This is the caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> This is the caption.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_nested_captions(self):
        """Test nested captions with `auto`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption | 1.1.1
            Level 3 caption.
            ///
            /// figure-caption | 1.1
            Level 2 caption.
            ///
            /// figure-caption | 1
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure id="__figure-caption_1_1_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_nested_consecutive_captions(self):
        """Test nested captions with `auto`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption | 1.1.1
            Level 3 caption.
            ///
            /// figure-caption | 1.1
            Level 2 caption.
            ///
            /// figure-caption | 1
            Level 1 caption.
            ///

            A paragraph with a caption.
            /// figure-caption | 2.1
            Level 2 caption.
            ///
            /// figure-caption | 2
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure id="__figure-caption_1_1_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <figure id="__figure-caption_2_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_id(self):
        """Test caption with inline shorthand ID."""

        self.check_markdown(
            R'''
            Paragraph
            /// figure-caption | #custom-id
            Caption text.
            ///
            ''',
            R'''
            <figure id="custom-id">
            <p>Paragraph</p>
            <figcaption>
            <p>Caption text.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_caption_inline_id_prepend(self):
        """Test caption with inline shorthand ID and prepend marker."""

        self.check_markdown(
            R'''
            Text
            /// figure-caption | < #custom-prepend
            Prepended caption.
            ///
            ''',
            R'''
            <figure id="custom-prepend">
            <figcaption>
            <p>Prepended caption.</p>
            </figcaption>
            <p>Text</p>
            </figure>
            ''',
            True
        )

    def test_inject_new_p_in_caption(self):
        """Test `auto` cases that require the prefix to be injected in a new paragraph."""

        self.check_markdown(
            R"""
            Test
            /// figure-caption | 1
            ///

            Test
            /// figure-caption | 2
            > blockquote
            ///
            """,
            R"""
            <figure id="__figure-caption_1">
            <p>Test</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span></p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <p>Test</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span></p>
            <blockquote>
            <p>blockquote</p>
            </blockquote>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_empty_paragraph(self):
        """Test `auto` cases that require prefix to inject a new paragraph."""

        self.check_markdown(
            R"""
            Test
            /// figure-caption | 1
            <p markdown></p>
            ///
            """,
            R"""
            <figure id="__figure-caption_1">
            <p>Test</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span></p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_manual_prepend(self):
        """Test manual prepend."""

        self.check_markdown(
            R"""
            Text
            /// figure-caption | < 2
            Prepended
            ///

            Text
            /// figure-caption | > 5
            Appended
            ///
            """,
            R"""
            <figure id="__figure-caption_2">
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> Prepended</p>
            </figcaption>
            <p>Text</p>
            </figure>
            <figure id="__figure-caption_5">
            <p>Text</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 5.</span> Appended</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_depth(self):
        """Depth is not really supported in manual, so a generic response is expected."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption
            Caption 1
            ///

            Paragraph
            /// figure-caption | ^1
            Caption 1.1
            ///

            Paragraph
            /// figure-caption | ^2
            Caption 1.1.1
            ///

            Paragraph
            /// figure-caption | ^3
            Caption 1.1.1.1
            ///
            """,
            """
            <figure>
            <p>Paragraph</p>
            <figcaption>
            <p>Caption 1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Caption 1.1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Caption 1.1.1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_1_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.1.</span> Caption 1.1.1.1</p>
            </figcaption>
            </figure>
            """,
            True
        )


class TestBlocksCaptionAutoPrefix(util.MdCase):
    """Test Blocks caption cases with enabled `auto`."""

    extension = ['pymdownx.blocks.caption', 'md_in_html']
    extension_configs = {
        'pymdownx.blocks.caption': {
        }
    }

    def test_caption_number_and_id(self):
        """Test captions with IDs and number."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption | 3 #id
            This is the caption.
            ///

            A paragraph with a caption.
            /// figure-caption | < 4 #id2
            This is the caption.
            ///
            ''',
            R'''
            <figure id="id">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 3.</span> This is the caption.</p>
            </figcaption>
            </figure>
            <figure id="id2">
            <figcaption>
            <p><span class="caption-prefix">Figure 4.</span> This is the caption.</p>
            </figcaption>
            <p>A paragraph with a caption.</p>
            </figure>
            ''',
            True
        )

    def test_caption(self):
        """Test basic caption with `auto`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            This is the caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_consecutive_captions(self):
        """Test consecutive captions with `auto`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            This is the caption.
            ///

            A paragraph with a caption.
            /// figure-caption
            This is the caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> This is the caption.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_nested_captions(self):
        """Test nested captions with `auto`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            Level 3 caption.
            ///
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure id="__figure-caption_1_1_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_nested_consecutive_captions(self):
        """Test nested captions with `auto`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            Level 3 caption.
            ///
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///

            A paragraph with a caption.
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure id="__figure-caption_1_1_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <figure id="__figure-caption_2_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_manual_prepend(self):
        """Test manual prepend."""

        self.check_markdown(
            R"""
            Text
            /// figure-caption | < 2
            Prepended and number ignored
            ///

            Text
            /// figure-caption | >
            Appended
            ///
            """,
            R"""
            <figure id="__figure-caption_2">
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> Prepended and number ignored</p>
            </figcaption>
            <p>Text</p>
            </figure>
            <figure id="__figure-caption_3">
            <p>Text</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 3.</span> Appended</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_mixed_captions(self):
        """Test mixed captions with `auto`."""

        self.check_markdown(
            R'''
            Paragraph
            /// caption
            Not numbered
            ///

            Paragraph
            /// figure-caption
            Numbered level 2 caption.
            ///
            /// caption
            Not numbered level 1.
            ///
            /// figure-caption
            Numbered level 1 caption.
            ///
            ''',
            R'''
            <figure>
            <p>Paragraph</p>
            <figcaption>
            <p>Not numbered</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1">
            <figure>
            <figure id="__figure-caption_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Numbered level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p>Not numbered level 1.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Numbered level 1 caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_existing_fig_caption(self):
        """Test when a figure has a figure caption and we don't know what type it is."""

        self.check_markdown(
            R"""
            <figure markdown>
            Some text.
            <figcaption markdown>
            Caption.
            </figcaption>
            </figure>
            """,
            R"""
            <figure>
            <p>Some text.</p>
            <figcaption>
            <p>Caption.</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_caption_inside_untyped_figure(self):
        """Test a numbered caption nested in a figure not created by the caption block."""

        self.check_markdown(
            R"""
            <figure markdown>
            Some text.
            /// figure-caption
            Caption.
            ///
            </figure>
            """,
            R"""
            <figure>
            <figure id="__figure-caption_1">
            <p>Some text.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption.</p>
            </figcaption>
            </figure>
            </figure>
            """,
            True
        )

    def test_inject_new_p_in_caption(self):
        """Test `auto` cases that require the prefix to be injected in a new paragraph."""

        self.check_markdown(
            R"""
            Test
            /// figure-caption
            ///

            Test
            /// figure-caption
            > blockquote
            ///
            """,
            R"""
            <figure id="__figure-caption_1">
            <p>Test</p>
            <figcaption><p><span class="caption-prefix">Figure 1.</span></p></figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <p>Test</p>
            <figcaption><p><span class="caption-prefix">Figure 2.</span></p>
            <blockquote>
            <p>blockquote</p>
            </blockquote>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_empty_paragraph(self):
        """Test `auto` cases that require prefix to inject a new paragraph."""

        self.check_markdown(
            R"""
            Test
            /// figure-caption
            <p markdown></p>
            ///
            """,
            R"""
            <figure id="__figure-caption_1">
            <p>Test</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span></p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_nested_captions_manual_id(self):
        """Test nested captions with `auto` and `auto` with manual IDs."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            Level 4 caption.
            ///
            /// figure-caption
                attrs: {id: test}
            Level 3 caption.
            ///
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure id="test">
            <figure id="__figure-caption_1_1_1_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.1.</span> Level 4 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_depth(self):
        """Test level depth."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption
            Caption 1
            ///

            Paragraph
            /// figure-caption
            Caption 1.1.1
            ///

            /// figure-caption | ^1
            Caption 1.1
            ///

            Paragraph
            /// figure-caption | ^1
            Caption 2.1
            ///

            /// figure-caption
            Caption 2
            ///
            """,
            """
            <figure id="__figure-caption_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption 1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_1">
            <figure id="__figure-caption_1_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Caption 1.1.1</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Caption 1.1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <figure id="__figure-caption_2_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.1.1.</span> Caption 2.1</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> Caption 2</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_manual_number(self):
        """Test manual number."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption
            Caption 4.2.1
            ///

            /// figure-caption | 4.2
            Caption 4.2
            ///


            Paragraph
            /// figure-caption
            Caption 5.2.1
            ///

            /// figure-caption | 5.2
            Caption 5.2
            ///

            /// figure-caption
            Caption 5
            ///
            """,
            """
            <figure id="__figure-caption_4_2">
            <figure id="__figure-caption_4_2_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 4.2.1.</span> Caption 4.2.1</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 4.2.</span> Caption 4.2</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_5">
            <figure id="__figure-caption_5_2">
            <figure id="__figure-caption_5_2_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 5.2.1.</span> Caption 5.2.1</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 5.2.</span> Caption 5.2</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 5.</span> Caption 5</p>
            </figcaption>
            </figure>
            """,
            True
        )


    def test_manual_number_increment_levels(self):
        """Test that forced levels and manual numbers with auto works."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption | 1.1
            Caption 1.1
            ///

            Paragraph
            /// figure-caption | ^1
            Caption 1.2
            ///

            Paragraph
            /// figure-caption | 2.1
            Caption 2.1
            ///

            Paragraph
            /// figure-caption | ^1
            Caption 2.2
            ///
            """,
            """
            <figure id="__figure-caption_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Caption 1.1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_2">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.2.</span> Caption 1.2</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.1.</span> Caption 2.1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2_2">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.2.</span> Caption 2.2</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_deep_nested_depth(self):
        """Test deeply nested figures under relative depth offsets."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption
            Caption 1.
            ///

            Paragraph
            /// figure-caption
            Level 4 caption.
            ///
            /// figure-caption
            Level 3 caption.
            ///
            /// figure-caption | ^1
            Level 2 caption.
            ///

            Paragraph
            /// figure-caption
            Child of nested offsets.
            ///
            /// figure-caption | ^1
            Inner offset.
            ///
            /// figure-caption | ^1
            Outer offset.
            ///
            """,
            R"""
            <figure id="__figure-caption_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption 1.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_1">
            <figure id="__figure-caption_1_1_1">
            <figure id="__figure-caption_1_1_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.1.</span> Level 4 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_2">
            <figure id="__figure-caption_1_2_1_1">
            <figure id="__figure-caption_1_2_1_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.2.1.1.1.</span> Child of nested offsets.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.2.1.1.</span> Inner offset.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.2.</span> Outer offset.</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_deep_nested_manual_number(self):
        """Test deeply nested figures under a manual figure number."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption
            Grandchild caption.
            ///
            /// figure-caption
            Child caption.
            ///
            /// figure-caption | 4.2
            Parent caption.
            ///
            """,
            R"""
            <figure id="__figure-caption_4_2">
            <figure id="__figure-caption_4_2_1">
            <figure id="__figure-caption_4_2_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 4.2.1.1.</span> Grandchild caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 4.2.1.</span> Child caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 4.2.</span> Parent caption.</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_unprefixed_manual_number_cleanup(self):
        """Ensure internal number attribute is cleaned up for unprefixed captions."""

        self.check_markdown(
            R"""
            Paragraph
            /// caption | 1
            Not numbered.
            ///
            """,
            R"""
            <figure>
            <p>Paragraph</p>
            <figcaption>
            <p>Not numbered.</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_level_ignored_without_prefix(self):
        """Test that the level is never evaluated for a type that has no prefix."""

        for level in ('1.2', '9' * 5000):
            with self.subTest(length=len(level)):
                self.check_markdown(
                    f'''
                    Paragraph

                    /// caption | ^{level}
                    Caption
                    ///
                    ''',
                    '''
                    <figure>
                    <p>Paragraph</p>
                    <figcaption>
                    <p>Caption</p>
                    </figcaption>
                    </figure>
                    ''',
                    True
                )


class TestBlocksCaptionAutoLevel(util.MdCase):
    """Test Blocks caption cases with `auto` level."""

    extension = ['pymdownx.blocks.caption']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'auto_level': 2
        }
    }

    def test_caption(self):
        """Test basic caption with `auto` level."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            This is the caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_nested_captions(self):
        """Test nested captions with `auto` level."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            Level 3 caption.
            ///
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure>
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p>Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_nested_consecutive_captions(self):
        """Test nested consecutive captions with `auto` level."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            Level 3 caption.
            ///
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///

            A paragraph with a caption.
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure>
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p>Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <figure id="__figure-caption_2_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_depth(self):
        """Test depth with auto level limit."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption
            Caption 1
            ///

            Paragraph
            /// figure-caption | ^1
            Caption 1.1
            ///

            Paragraph
            /// figure-caption | ^2
            Caption None
            ///
            """,
            """
            <figure id="__figure-caption_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption 1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Caption 1.1</p>
            </figcaption>
            </figure>
            <figure>
            <p>Paragraph</p>
            <figcaption>
            <p>Caption None</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_manual_numbers(self):
        """Test manual numbers with auto level limit."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption | 1
            Caption 1
            ///

            Paragraph
            /// figure-caption | 2.3
            Caption 2.3
            ///

            Paragraph
            /// figure-caption | 4.3.1
            Caption None
            ///

            Paragraph
            /// figure-caption
            Caption 3
            ///
            """,
            """
            <figure id="__figure-caption_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption 1</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2_3">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.3.</span> Caption 2.3</p>
            </figcaption>
            </figure>
            <figure>
            <p>Paragraph</p>
            <figcaption>
            <p>Caption None</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_3">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 3.</span> Caption 3</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_skipped_manual_number_nesting(self):
        """Test that figures nested under a manual number that is too deep are also too deep."""

        self.check_markdown(
            R'''
            //// figure-caption | 4.3.1
            /// figure-caption
            Child
            ///
            ////
            ''',
            R'''
            <figure>
            <figcaption>
            <figure>
            <figcaption>
            <p>Child</p>
            </figcaption>
            </figure>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_skipped_manual_number_cleanup(self):
        """Ensure internal number attribute is cleaned up when skipped by `auto_level`."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption | 1.1.1
            Level 3 caption.
            ///
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///
            """,
            R"""
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure>
            <p>Paragraph</p>
            <figcaption>
            <p>Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            </figure>
            """,
            True
        )


class TestBlocksCaptionAutoLevelDeep(util.MdCase):
    """Test Blocks caption cases with deeper `auto_level` and relative depth."""

    extension = ['pymdownx.blocks.caption']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'auto_level': 4
        }
    }

    def test_deep_nested_depth_respects_auto_level(self):
        """Test that deeply nested figures under `^1` are not prematurely skipped by `auto_level`."""

        self.check_markdown(
            R"""
            Paragraph
            /// figure-caption
            Caption 1.
            ///

            Paragraph
            /// figure-caption
            Level 5 caption.
            ///
            /// figure-caption
            Level 4 caption.
            ///
            /// figure-caption
            Level 3 caption.
            ///
            /// figure-caption | ^1
            Level 2 caption.
            ///
            """,
            R"""
            <figure id="__figure-caption_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption 1.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_1_1">
            <figure id="__figure-caption_1_1_1">
            <figure id="__figure-caption_1_1_1_1">
            <figure>
            <p>Paragraph</p>
            <figcaption>
            <p>Level 5 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.1.</span> Level 4 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.1.</span> Level 3 caption.</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            </figure>
            """,
            True
        )


class TestBlocksCaptionAutoLevelPrepend(util.MdCase):
    """Test Blocks caption cases with `auto` level."""

    extension = ['pymdownx.blocks.caption']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'auto_level': 2,
            'prepend': True
        }
    }

    def test_caption(self):
        """Test basic caption with `auto` level and `prepend`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            This is the caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> This is the caption.</p>
            </figcaption>
            <p>A paragraph with a caption.</p>
            </figure>
            ''',
            True
        )

    def test_nested_captions(self):
        """Test nested captions with `auto` level and `prepend`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            Level 3 caption.
            ///
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            <figure id="__figure-caption_1_1">
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            <figure>
            <figcaption>
            <p>Level 3 caption.</p>
            </figcaption>
            <p>A paragraph with a caption.</p>
            </figure>
            </figure>
            </figure>
            ''',
            True
        )

    def test_nested_consecutive_captions(self):
        """Test nested consecutive captions with `auto` level and `prepend`."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            Level 3 caption.
            ///
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///

            A paragraph with a caption.
            /// figure-caption
            Level 2 caption.
            ///
            /// figure-caption
            Level 1 caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Level 1 caption.</p>
            </figcaption>
            <figure id="__figure-caption_1_1">
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Level 2 caption.</p>
            </figcaption>
            <figure>
            <figcaption>
            <p>Level 3 caption.</p>
            </figcaption>
            <p>A paragraph with a caption.</p>
            </figure>
            </figure>
            </figure>
            <figure id="__figure-caption_2">
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> Level 1 caption.</p>
            </figcaption>
            <figure id="__figure-caption_2_1">
            <figcaption>
            <p><span class="caption-prefix">Figure 2.1.</span> Level 2 caption.</p>
            </figcaption>
            <p>A paragraph with a caption.</p>
            </figure>
            </figure>
            ''',
            True
        )

    def test_manual_prepend(self):
        """Test manual prepend."""

        self.check_markdown(
            R"""
            Text
            /// figure-caption | <
            Prepended
            ///

            Text
            /// figure-caption | >
            Appended
            ///
            """,
            R"""
            <figure id="__figure-caption_1">
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Prepended</p>
            </figcaption>
            <p>Text</p>
            </figure>
            <figure id="__figure-caption_2">
            <p>Text</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> Appended</p>
            </figcaption>
            </figure>
            """,
            True
        )

    def test_auto_prefix_inline_start(self):
        """Test auto caption prefix keeps space before inline-formatted caption text."""

        self.check_markdown(
            R'''
            A paragraph with an emphasized caption.
            /// figure-caption
            *Emphasized* caption.
            ///

            A paragraph with a code caption.
            /// figure-caption
            `code` caption.
            ///

            A paragraph with an empty caption.
            /// figure-caption
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> <em>Emphasized</em> caption.</p>
            </figcaption>
            <p>A paragraph with an emphasized caption.</p>
            </figure>
            <figure id="__figure-caption_2">
            <figcaption>
            <p><span class="caption-prefix">Figure 2.</span> <code>code</code> caption.</p>
            </figcaption>
            <p>A paragraph with a code caption.</p>
            </figure>
            <figure id="__figure-caption_3">
            <figcaption><p><span class="caption-prefix">Figure 3.</span></p></figcaption>
            <p>A paragraph with an empty caption.</p>
            </figure>
            ''',
            True
        )


class TestBlocksCaptionBlockHtmlPrefix(util.MdCase):
    """Test caption prefixes when the caption starts with stashed block-level HTML."""

    extension = ['pymdownx.blocks.caption', 'pymdownx.superfences']
    extension_configs = {
        'pymdownx.superfences': {
            'custom_fences': [
                {'name': 'text', 'class': 'text', 'format': lambda src, *args, **kwargs: f'<pre>{src}</pre>'}
            ]
        }
    }

    def test_auto_prefix_block_html_start(self):
        """Test auto caption prefix is not inserted into the paragraph of stashed block HTML."""

        self.check_markdown(
            R'''
            A paragraph with a fenced code caption.
            /// figure-caption
            ```text
            code
            ```

            Text after.
            ///

            A paragraph with a raw HTML caption.
            /// figure-caption
            <div>raw</div>
            ///

            A paragraph with an inline raw HTML caption.
            /// figure-caption
            <b>raw</b>
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <p>A paragraph with a fenced code caption.</p>
            <figcaption><p><span class="caption-prefix">Figure 1.</span></p>
            <pre>code</pre>
            <p>Text after.</p>
            </figcaption>
            </figure>
            <figure id="__figure-caption_2">
            <p>A paragraph with a raw HTML caption.</p>
            <figcaption><p><span class="caption-prefix">Figure 2.</span></p>
            <div>raw</div>
            </figcaption>
            </figure>
            <figure id="__figure-caption_3">
            <p>A paragraph with an inline raw HTML caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 3.</span> <b>raw</b></p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_manual_prefix_block_html_start(self):
        """Test manual caption prefix is not inserted into the paragraph of stashed block HTML."""

        self.check_markdown(
            R'''
            A paragraph with a fenced code caption.
            /// figure-caption | 1
            ```text
            code
            ```
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <p>A paragraph with a fenced code caption.</p>
            <figcaption><p><span class="caption-prefix">Figure 1.</span></p>
            <pre>code</pre>
            </figcaption>
            </figure>
            ''',
            True
        )


class TestBlocksCaptionCustomPrefix(util.MdCase):
    """Test Blocks caption cases with `auto` level."""

    extension = ['pymdownx.blocks.caption']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'types': [
                'caption',
                {
                    'name': 'figure-caption',
                    'prefix': 'Figure <span class="caption-num">{}</span>.'
                },
                {
                    'name': 'table-caption',
                    'prefix': 'Table <span class="caption-num">{}</span>.'
                }
            ]
        }
    }

    def test_custom_prefix(self):
        """Test custom prefix."""

        self.check_markdown(
            R'''
            A paragraph with a caption.
            /// figure-caption
            This is the caption.
            ///
            ''',
            R'''
            <figure id="__figure-caption_1">
            <p>A paragraph with a caption.</p>
            <figcaption>
            <p><span class="caption-prefix">Figure <span class="caption-num">1</span>.</span> This is the caption.</p>
            </figcaption>
            </figure>
            ''',
            True
        )


class TestBlocksCaptionLinkText(util.MdCase):
    """Test Blocks caption link text generation."""

    extension = ['pymdownx.blocks.caption', 'tables']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'link_text': True,
            'auto_level': 2
        }
    }

    def test_link_text(self):
        """Test link text, including forward references and static IDs."""

        self.check_markdown(
            R'''
            See [](#diagram) and [](#__table-caption_1).

            ![placeholder](diagram.svg)
            /// figure-caption
                attrs: {id: diagram}
            Decision Diagram
            ///

            | a |
            |---|
            | b |
            /// table-caption
            A table.
            ///

            See [](#diagram) again.
            ''',
            R'''
            <p>See <a href="#diagram">Figure 1</a> and <a href="#__table-caption_1">Table 1</a>.</p>
            <figure id="diagram">
            <p><img alt="placeholder" src="diagram.svg" /></p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Decision Diagram</p>
            </figcaption>
            </figure>
            <figure id="__table-caption_1">
            <table>
            <thead>
            <tr>
            <th>a</th>
            </tr>
            </thead>
            <tbody>
            <tr>
            <td>b</td>
            </tr>
            </tbody>
            </table>
            <figcaption>
            <p><span class="caption-prefix">Table 1.</span> A table.</p>
            </figcaption>
            </figure>
            <p>See <a href="#diagram">Figure 1</a> again.</p>
            ''',
            True
        )

    def test_link_text_nested(self):
        """Test link text for nested figures."""

        self.check_markdown(
            R'''
            /// figure-caption
                attrs: {id: inner}
            Inner
            ///

            /// figure-caption
            Outer
            ///

            See [](#inner).
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="inner">
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Inner</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Outer</p>
            </figcaption>
            </figure>
            <p>See <a href="#inner">Figure 1.1</a>.</p>
            ''',
            True
        )

    def test_link_text_not_numbered(self):
        """Test that figures excluded from numbering via `auto_level` get no link text."""

        self.check_markdown(
            R'''
            /// figure-caption
                attrs: {id: deep}
            Deep
            ///

            /// figure-caption
            Middle
            ///

            /// figure-caption
            Outer
            ///

            See [](#deep).
            ''',
            R'''
            <figure id="__figure-caption_1">
            <figure id="__figure-caption_1_1">
            <figure id="deep">
            <figcaption>
            <p>Deep</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.1.</span> Middle</p>
            </figcaption>
            </figure>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Outer</p>
            </figcaption>
            </figure>
            <p>See <a href="#deep"></a>.</p>
            ''',
            True
        )

    def test_link_text_encoded(self):
        """Test link text with a percent-encoded target."""

        self.check_markdown(
            R'''
            Content
            /// figure-caption
                attrs: {id: größe}
            Caption
            ///

            See [](#gr%C3%B6%C3%9Fe).
            ''',
            R'''
            <figure id="größe">
            <p>Content</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption</p>
            </figcaption>
            </figure>
            <p>See <a href="#gr%C3%B6%C3%9Fe">Figure 1</a>.</p>
            ''',
            True
        )

    def test_link_text_untouched(self):
        """Test that links with content, unknown targets, and other pages are untouched."""

        self.check_markdown(
            R'''
            [Text](#diagram) [](#missing)
            [](other.md#diagram) [](#plain)

            Content
            /// figure-caption
                attrs: {id: diagram}
            Caption
            ///

            Content
            /// caption
                attrs: {id: plain}
            Caption
            ///
            ''',
            R'''
            <p><a href="#diagram">Text</a> <a href="#missing"></a>
            <a href="other.md#diagram"></a> <a href="#plain"></a></p>
            <figure id="diagram">
            <p>Content</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption</p>
            </figcaption>
            </figure>
            <figure id="plain">
            <p>Content</p>
            <figcaption>
            <p>Caption</p>
            </figcaption>
            </figure>
            ''',
            True
        )


class TestBlocksCaptionLinkTextManual(util.MdCase):
    """Test Blocks caption link text generation in manual mode."""

    extension = ['pymdownx.blocks.caption']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'auto': False,
            'link_text': True
        }
    }

    def test_link_text_manual(self):
        """Test link text with manual numbers."""

        self.check_markdown(
            R'''
            See [](#manual) and [](#none).

            Content
            /// figure-caption | 3 #manual
            Caption
            ///

            Content
            /// figure-caption | #none
            Caption
            ///
            ''',
            R'''
            <p>See <a href="#manual">Figure 3</a> and <a href="#none"></a>.</p>
            <figure id="manual">
            <p>Content</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 3.</span> Caption</p>
            </figcaption>
            </figure>
            <figure id="none">
            <p>Content</p>
            <figcaption>
            <p>Caption</p>
            </figcaption>
            </figure>
            ''',
            True
        )


class TestBlocksCaptionLinkTextCustom(util.MdCase):
    """Test Blocks caption link text generation with custom templates."""

    extension = ['pymdownx.blocks.caption']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'link_text': True,
            'types': [
                {
                    'name': 'figure-caption',
                    'prefix': 'Figure {}.',
                    'link': 'Fig. <span class="caption-num">{}</span>'
                },
                {
                    'name': 'table-caption',
                    'prefix': 'Table {}.'
                }
            ]
        }
    }

    def test_link_text_custom(self):
        """Test custom HTML link template and a type without a link template."""

        self.check_markdown(
            R'''
            See [](#__figure-caption_1)
            and [](#__table-caption_1).

            Content
            /// figure-caption
            Caption
            ///

            Content
            /// table-caption
            Caption
            ///
            ''',
            R'''
            <p>See <a href="#__figure-caption_1">Fig. <span class="caption-num">1</span></a>
            and <a href="#__table-caption_1"></a>.</p>
            <figure id="__figure-caption_1">
            <p>Content</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption</p>
            </figcaption>
            </figure>
            <figure id="__table-caption_1">
            <p>Content</p>
            <figcaption>
            <p><span class="caption-prefix">Table 1.</span> Caption</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_link_text_no_figures(self):
        """Test empty links when there are no numbered figures."""

        self.check_markdown(
            R'''
            See [](#missing).
            ''',
            R'''
            <p>See <a href="#missing"></a>.</p>
            ''',
            True
        )


class TestBlocksCaptionInvalidNumber(util.MdCase):
    """Test numbers and levels that cannot be used, with and without `auto`."""

    extension = ['pymdownx.blocks.caption']

    def check_number(self, number, prefix, fig_id, auto=True):
        """Check a caption with a number that is accepted, or rejected if there is no prefix."""

        source = f'Paragraph\n\n/// figure-caption | {number}\nCaption\n///'
        if prefix:
            expected = (
                f'<figure id="__figure-caption_{fig_id}">\n<p>Paragraph</p>\n<figcaption>\n'
                f'<p><span class="caption-prefix">Figure {prefix}.</span> Caption</p>\n</figcaption>\n</figure>'
            )
        else:
            expected = f'<p>Paragraph</p>\n<p>/// figure-caption | {number}\nCaption\n///</p>'

        md = markdown.Markdown(
            extensions=self.extension,
            extension_configs={'pymdownx.blocks.caption': {'auto': auto}}
        )
        self.assertEqual(md.convert(source), expected)

    def test_invalid_level(self):
        """Test that a level must be a single, reasonable number."""

        for auto in (True, False):
            for level in ('^1.2', '^100', '^' + '9' * 5000):
                with self.subTest(auto=auto, level=level[:5]):
                    self.check_number(level, '', '', auto)

    def test_largest_level(self):
        """Test the largest level."""

        for auto in (True, False):
            with self.subTest(auto=auto):
                # There is no parent figure to count when automatically numbered
                parts = ['0' if auto else '1'] + ['1'] * 99
                self.check_number('^99', '.'.join(parts), '_'.join(parts), auto)

    def test_combined_level(self):
        """Test that the combined depth of nested figures is limited, and that the numbers are still unique."""

        html = markdown.markdown(
            'Paragraph\n'
            '////// figure-caption | ^60\nA\n'
            '///// figure-caption | ^60\nB\n'
            '//// figure-caption | ^60\nC\n\n'
            'Paragraph\n\n/// figure-caption\nD\n///\n\n'
            'Paragraph\n\n/// figure-caption\nE\n///\n'
            '////\n/////\n//////\n',
            extensions=self.extension
        )
        ids = re.findall(r'id="__figure-caption_([^"]+)"', html)
        self.assertEqual(len(ids), 5)
        self.assertEqual(len(set(ids)), 5)
        self.assertEqual(max(len(i.split('_')) for i in ids), 100)

    def test_invalid_number(self):
        """Test that numbers that are too long, including any dots, are rejected."""

        for auto in (True, False):
            for number in ('9' * 5000, '9' * 101, '1.' + '9' * 99, '.'.join(['1'] * 51)):
                with self.subTest(auto=auto, length=len(number)):
                    self.check_number(number, '', '', auto)

    def test_number_separator(self):
        """Only a literal dot separates parts of a manual figure number."""

        for auto in (True, False):
            with self.subTest(auto=auto):
                self.check_number('1.2', '1.2', '1_2', auto)
                self.check_number('1-2', '', '', auto)

    def test_largest_number(self):
        """Test the longest numbers."""

        for auto in (True, False):
            for number in ('9' * 100, '1.' + '9' * 98, '.'.join(['1'] * 49 + ['11'])):
                with self.subTest(auto=auto, length=len(number)):
                    self.check_number(number, number, number.replace('.', '_'), auto)


class TestBlocksCaptionReservedAttributes(util.MdCase):
    """Test that attributes set by the author are never mistaken for the internal state of a figure."""

    extension = ['pymdownx.blocks.html', 'pymdownx.blocks.caption', 'md_in_html']
    extension_configs = {
        'pymdownx.blocks.caption': {
            'link_text': True
        }
    }

    def check_html_figure(self, attributes):
        """Check that a figure from the HTML block keeps its attributes and does not affect numbering."""

        selector = ''.join(f'[{k}="{v}"]' for k, v in attributes.items())
        attrs = ''.join(f' {k}="{v}"' for k, v in sorted(attributes.items()))

        self.check_markdown(
            f'''
            /// html | figure{selector}
            Content

            /// figure-caption
            Caption
            ///
            ///
            ''',
            f'''
            <figure{attrs}>
            <figure id="__figure-caption_1">
            <p>Content</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption</p>
            </figcaption>
            </figure>
            </figure>
            ''',
            True
        )

    def check_caption(self, header, attrs):
        """Check that a caption keeps its attributes and is numbered normally."""

        self.check_markdown(
            f'''
            Paragraph

            /// figure-caption{header}

            Caption
            ///
            ''',
            f'''
            <figure {attrs} id="__figure-caption_1">
            <p>Paragraph</p>
            <figcaption>
            <p><span class="caption-prefix">Figure 1.</span> Caption</p>
            </figcaption>
            </figure>
            ''',
            True
        )

    def test_html_level(self):
        """Test level attribute on an HTML block."""

        self.check_html_figure({'__figure_type': 'figure-caption', '__figure_level': 'z'})

    def test_html_num(self):
        """Test number attribute on an HTML block."""

        self.check_html_figure({'__figure_type': 'figure-caption', '__figure_num': 'z'})

    def test_html_valid_values(self):
        """Test that values that look like real state are not used either."""

        self.check_html_figure(
            {'__figure_type': 'figure-caption', '__figure_level': '1', '__figure_num': '4', '__figure_prepend': '1'}
        )

    def test_html_link(self):
        """Test link attributes on an HTML block."""

        self.check_html_figure({'__figure_link_num': '4'})

    def test_md_in_html(self):
        """Test attributes on a raw HTML figure."""

        self.check_markdown(
            '''
            <figure markdown="1" __figure_type="figure-caption" __figure_num="z">
            Content
            </figure>
            ''',
            '''
            <figure __figure_num="z" __figure_type="figure-caption">
            <p>Content</p>
            </figure>
            ''',
            True
        )

    def test_caption_selector_num(self):
        """Test number attribute in the caption selector."""

        self.check_caption(' | [__figure_num="z"]', '__figure_num="z"')

    def test_caption_selector_level(self):
        """Test level attribute in the caption selector."""

        self.check_caption(' | [__figure_level="z"]', '__figure_level="z"')

    def test_caption_attrs_option(self):
        """Test number attribute in the `attrs` option."""

        self.check_caption('\n                attrs: {__figure_num: z}', '__figure_num="z"')
