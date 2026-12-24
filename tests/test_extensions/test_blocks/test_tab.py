"""Test cases for Blocks (tab)."""
from ... import util
from pymdownx.slugs import slugify


class TestTabSlugs(util.MdCase):
    """Test tab slug cases."""

    extension = ['pymdownx.blocks.tab', 'toc']
    extension_configs = {
        'pymdownx.blocks.tab': {'slugify': slugify(case='lower'), 'alternate_style': True}
    }

    MD = r"""
    ### Here is some text

    /// tab | Here is some text
    content
    ///

    /// tab | Here is some text
    content
    ///
    """

    def test_tab_slugs(self):
        """Test tab slugs."""

        self.check_markdown(
            self.MD,
            '''
            <h3 id="here-is-some-text">Here is some text</h3>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:2"><input checked="checked" id="here-is-some-text_1" name="__tabbed_1" type="radio" /><input id="here-is-some-text_2" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="here-is-some-text_1">Here is some text</label><label for="here-is-some-text_2">Here is some text</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )


class TestTabSlugsSep(util.MdCase):
    """Test tab slug separator cases."""

    extension = ['pymdownx.blocks.tab', 'toc']
    extension_configs = {
        'pymdownx.blocks.tab': {
            'slugify': slugify(case='lower'),
            'separator': '_',
            'alternate_style': True
        }
    }

    MD = r"""
    ### Here is some text

    /// tab | Here is some text
    content
    ///

    /// tab | Here is some text
    content
    ///
    """

    def test_slug_with_separator(self):
        """Test tab slugs with separator."""

        self.check_markdown(
            self.MD,
            '''
            <h3 id="here-is-some-text">Here is some text</h3>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:2"><input checked="checked" id="here_is_some_text" name="__tabbed_1" type="radio" /><input id="here_is_some_text_1" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="here_is_some_text">Here is some text</label><label for="here_is_some_text_1">Here is some text</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )


class TestTabSlugsCombineHeader(util.MdCase):
    """Combine header slug with content tab."""

    extension = ['pymdownx.blocks.tab', 'toc', 'pymdownx.blocks.details']
    extension_configs = {
        'pymdownx.blocks.tab': {
            'slugify': slugify(case='lower'),
            'combine_header_slug': True,
            'alternate_style': True
        }
    }

    def test_combine_header_slug(self):
        """Test that slugs are a combination of the header slug and the tab title."""

        md = R"""
        ### Here is some text

        /// tab | First Tab
        content
        ///


        ### Another header

        /// details | title
        //// tab | Second Tab
        content
        ////
        ///
        """

        self.check_markdown(
            md,
            '''
            <h3 id="here-is-some-text">Here is some text</h3>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="here-is-some-text-first-tab" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="here-is-some-text-first-tab">First Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            <h3 id="another-header">Another header</h3>
            <details>
            <summary>title</summary>
            <div class="tabbed-set tabbed-alternate" data-tabs="2:1"><input checked="checked" id="another-header-second-tab" name="__tabbed_2" type="radio" /><div class="tabbed-labels"><label for="another-header-second-tab">Second Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            </details>
            ''',  # noqa: E501
            True
        )

    def test_no_header(self):
        """Test when there is no header."""

        md = R"""
        /// tab | A Tab
        content
        ///
        """

        self.check_markdown(
            md,
            '''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="a-tab" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="a-tab">A Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_header_after(self):
        """Test when header comes after."""

        md = R"""
        /// tab | A Tab
        content
        ///

        # Header
        """

        self.check_markdown(
            md,
            '''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="a-tab" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="a-tab">A Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            <h1 id="header">Header</h1>
            ''',  # noqa: E501
            True
        )


class TestBlocksTab(util.MdCase):
    """Test Blocks tab cases."""

    extension = ['pymdownx.blocks.tab', 'pymdownx.superfences', 'markdown.extensions.def_list', 'pymdownx.details']
    extension_configs = {
        'pymdownx.blocks.tab': {'alternate_style': True}
    }

    def test_tabbed_select(self):
        """Test selecting a tab in a group with a custom class."""

        self.check_markdown(
            r'''
            /// tab | Tab 1
                attrs: {class: examples}

            content
            ///

            /// tab | Tab 2
                select: true

            content
            ///

            /// tab | Tab 3
            content
            ///
            ''',
            r'''
            <div class="tabbed-set tabbed-alternate examples" data-tabs="1:3"><input id="__tabbed_1_1" name="__tabbed_1" type="radio" /><input checked="checked" id="__tabbed_1_2" name="__tabbed_1" type="radio" /><input id="__tabbed_1_3" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab 1</label><label for="__tabbed_1_2">Tab 2</label><label for="__tabbed_1_3">Tab 3</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            <div class="tabbed-block">
            <p>content</p>
            </div>
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_tabbed_duplicate_classes(self):
        """Test that a class repeated across tabs in a group is only added once."""

        self.check_markdown(
            r'''
            /// tab | Tab 1
                attrs: {class: examples}

            content
            ///

            /// tab | Tab 2
                attrs: {class: examples other}

            content
            ///
            ''',
            r'''
            <div class="tabbed-set tabbed-alternate examples other" data-tabs="1:2"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><input id="__tabbed_1_2" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab 1</label><label for="__tabbed_1_2">Tab 2</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_tabbed_select_multiple(self):
        """Test selecting multiple tabs."""

        self.check_markdown(
            r'''
            /// tab | Tab 1
            content
            ///

            /// tab | Tab 2
                select: true

            content
            ///

            /// tab | Tab 3
                select: true

            content
            ///
            ''',
            r'''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:3"><input id="__tabbed_1_1" name="__tabbed_1" type="radio" /><input id="__tabbed_1_2" name="__tabbed_1" type="radio" /><input checked="checked" id="__tabbed_1_3" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab 1</label><label for="__tabbed_1_2">Tab 2</label><label for="__tabbed_1_3">Tab 3</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>content</p>
            </div>
            <div class="tabbed-block">
            <p>content</p>
            </div>
            <div class="tabbed-block">
            <p>content</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_required_title(self):
        """Test that tab is not processed if title is omitted."""

        self.check_markdown(
            R'''
            /// tab

            Some *content*
            ///
            ''',
            r'''
            <p>/// tab</p>
            <p>Some <em>content</em>
            ///</p>
            ''',
            True
        )

    def test_tabbed(self):
        """Test tabbed."""

        self.check_markdown(
            R'''
            /// tab | Tab
            Some *content*

            And more `content`.
            ///

            /// tab | Another Tab
            Some more content.

            ```
            code
            ```
            ///
            ''',
            r'''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:2"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><input id="__tabbed_1_2" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1">Tab</label><label for="__tabbed_1_2">Another Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Some <em>content</em></p>
            <p>And more <code>content</code>.</p>
            </div>
            <div class="tabbed-block">
            <p>Some more content.</p>
            <div class="highlight"><pre><span></span><code>code
            </code></pre></div>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_tabbed_markdown_title(self):
        """Test tabbed."""

        self.check_markdown(
            R'''
            /// tab | **Tab**
            Some *content*

            And more `content`.
            ///

            /// tab | _Another Tab_
            Some more content.

            ```
            code
            ```
            ///
            ''',
            r'''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:2"><input checked="checked" id="__tabbed_1_1" name="__tabbed_1" type="radio" /><input id="__tabbed_1_2" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="__tabbed_1_1"><strong>Tab</strong></label><label for="__tabbed_1_2"><em>Another Tab</em></label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Some <em>content</em></p>
            <p>And more <code>content</code>.</p>
            </div>
            <div class="tabbed-block">
            <p>Some more content.</p>
            <div class="highlight"><pre><span></span><code>code
            </code></pre></div>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_tabbed_split(self):
        """Force a split of tab sets."""

        self.check_markdown(
            R'''
            /// tab | Tab
            Some *content*

            And more `content`.
            ///

            /// tab | Another Tab
                new: true

            Some more content.

            ```
            code
            ```
            ///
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
            <div class="tabbed-set tabbed-alternate" data-tabs="2:1"><input checked="checked" id="__tabbed_2_1" name="__tabbed_2" type="radio" /><div class="tabbed-labels"><label for="__tabbed_2_1">Another Tab</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Some more content.</p>
            <div class="highlight"><pre><span></span><code>code
            </code></pre></div>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_empty_title(self):
        """Force a split of tab sets."""

        self.check_markdown(
            R'''
            /// tab |
            Content
            ///
            ''',
            r'''
            <p>/// tab |
            Content
            ///</p>
            ''',
            True
        )


class TestTabSlugsGroupDetection(util.MdCase):
    """Test that only generated tab groups are assigned slugs."""

    extension = ['pymdownx.blocks.tab', 'pymdownx.blocks.html', 'toc']
    extension_configs = {
        'pymdownx.blocks.tab': {'slugify': slugify(case='lower'), 'alternate_style': True}
    }

    def test_mismatched_html(self):
        """Test HTML using the tab classes with mismatched inputs and labels."""

        self.check_markdown(
            R'''
            ///// html | div.tabbed-set.tabbed-alternate
            /// html | input#mine[type=radio]
            ///
            /// html | div.tabbed-content
            Manual choice
            ///
            /////

            /// tab | Automatic
            Content
            ///
            ''',
            R'''
            <div class="tabbed-alternate tabbed-set"><input id="mine" type="radio" /><div class="tabbed-content">
            <p>Manual choice</p>
            </div>
            </div>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="automatic" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="automatic">Automatic</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Content</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )

    def test_html_ids_preserved(self):
        """Test that the IDs of HTML using the tab classes are not replaced."""

        self.check_markdown(
            R'''
            ///// html | div.tabbed-set.tabbed-alternate
            /// html | input#mine[type=radio]
            ///
            //// html | div.tabbed-labels
            /// html | label[for=mine]
            Manual choice
            ///
            ////
            /////

            /// tab | Automatic
            Content
            ///
            ''',
            R'''
            <div class="tabbed-alternate tabbed-set"><input id="mine" type="radio" /><div class="tabbed-labels"><label for="mine">Manual choice</label></div>
            </div>
            <div class="tabbed-set tabbed-alternate" data-tabs="1:1"><input checked="checked" id="automatic" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="automatic">Automatic</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>Content</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )


class TestTabSlugsOnlyBlocks(util.MdCase):
    """Test slugs of default style Blocks tabs when the other tab extension is enabled with a different style."""

    # The extension that is not used must be last to interfere
    extension = ['pymdownx.blocks.tab', 'pymdownx.tabbed']
    extension_configs = {
        'pymdownx.blocks.tab': {'slugify': slugify(case='lower')},
        'pymdownx.tabbed': {'slugify': slugify(case='lower'), 'alternate_style': True}
    }

    def test_slugs(self):
        """Test that slugs are assigned."""

        self.check_markdown(
            R'''
            /// tab | One
            A
            ///

            /// tab | Two
            B
            ///
            ''',
            R'''
            <div class="tabbed-set" data-tabs="1:2"><input checked="checked" id="one" name="__tabbed_1" type="radio" /><label for="one">One</label><div class="tabbed-content">
            <p>A</p>
            </div>
            <input id="two" name="__tabbed_1" type="radio" /><label for="two">Two</label><div class="tabbed-content">
            <p>B</p>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )


class TestTabSlugsOnlyBlocksAlternate(util.MdCase):
    """Test slugs of alternate style Blocks tabs when the other tab extension is enabled with a different style."""

    # The extension that is not used must be last to interfere
    extension = ['pymdownx.blocks.tab', 'pymdownx.tabbed']
    extension_configs = {
        'pymdownx.blocks.tab': {'slugify': slugify(case='lower'), 'alternate_style': True},
        'pymdownx.tabbed': {'slugify': slugify(case='lower')}
    }

    def test_slugs(self):
        """Test that slugs are assigned."""

        self.check_markdown(
            R'''
            /// tab | One
            A
            ///

            /// tab | Two
            B
            ///
            ''',
            R'''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:2"><input checked="checked" id="one" name="__tabbed_1" type="radio" /><input id="two" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="one">One</label><label for="two">Two</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>A</p>
            </div>
            <div class="tabbed-block">
            <p>B</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )


class TestTabSlugsOnlyLegacy(util.MdCase):
    """Test slugs of default style legacy tabs when the other tab extension is enabled with a different style."""

    # The extension that is not used must be last to interfere
    extension = ['pymdownx.tabbed', 'pymdownx.blocks.tab']
    extension_configs = {
        'pymdownx.blocks.tab': {'slugify': slugify(case='lower'), 'alternate_style': True},
        'pymdownx.tabbed': {'slugify': slugify(case='lower')}
    }

    def test_slugs(self):
        """Test that slugs are assigned."""

        self.check_markdown(
            R'''
            === "One"
                A

            === "Two"
                B
            ''',
            R'''
            <div class="tabbed-set" data-tabs="1:2"><input checked="checked" id="one" name="__tabbed_1" type="radio" /><label for="one">One</label><div class="tabbed-content">
            <p>A</p>
            </div>
            <input id="two" name="__tabbed_1" type="radio" /><label for="two">Two</label><div class="tabbed-content">
            <p>B</p>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )


class TestTabSlugsOnlyLegacyAlternate(util.MdCase):
    """Test slugs of alternate style legacy tabs when the other tab extension is enabled with a different style."""

    # The extension that is not used must be last to interfere
    extension = ['pymdownx.tabbed', 'pymdownx.blocks.tab']
    extension_configs = {
        'pymdownx.blocks.tab': {'slugify': slugify(case='lower')},
        'pymdownx.tabbed': {'slugify': slugify(case='lower'), 'alternate_style': True}
    }

    def test_slugs(self):
        """Test that slugs are assigned."""

        self.check_markdown(
            R'''
            === "One"
                A

            === "Two"
                B
            ''',
            R'''
            <div class="tabbed-set tabbed-alternate" data-tabs="1:2"><input checked="checked" id="one" name="__tabbed_1" type="radio" /><input id="two" name="__tabbed_1" type="radio" /><div class="tabbed-labels"><label for="one">One</label><label for="two">Two</label></div>
            <div class="tabbed-content">
            <div class="tabbed-block">
            <p>A</p>
            </div>
            <div class="tabbed-block">
            <p>B</p>
            </div>
            </div>
            </div>
            ''',  # noqa: E501
            True
        )
