"""Test cases for BetterEm."""
from .. import util
import unittest


class TestBetterNoSmart(util.MdCase):
    """Test escaping cases for BetterEm without smart enabled."""

    extension = [
        'pymdownx.betterem'
    ]
    extension_configs = {
        "pymdownx.betterem": {
            "smart_enable": "none"
        }
    }

    def test_complex_multple_emphasis_type(self):
        """Test complex case where `**text*text***` may be detected on accident."""

        self.check_markdown(
            'traced ***along*** bla **blocked** if other ***or***',
            '<p>traced <em><strong>along</strong></em> bla <strong>blocked</strong> if other <em><strong>or</strong></em></p>'  # noqa: E501
        )

    def test_complex_multple_emphasis_type_variant2(self):
        """Test another complex case where `**text*text***` may be detected on accident."""

        self.check_markdown(
            'on the **1-4 row** of the AP Combat Table ***and*** receive',
            '<p>on the <strong>1-4 row</strong> of the AP Combat Table <em><strong>and</strong></em> receive</p>'
        )

    def test_complex_multple_underscore_type(self):
        """Test complex case where `__text_text___` may be detected on accident."""

        self.check_markdown(
            'traced ___along___ bla __blocked__ if other ___or___',
            '<p>traced <em><strong>along</strong></em> bla <strong>blocked</strong> if other <em><strong>or</strong></em></p>'  # noqa: E501
        )

    def test_complex_multple_underscore_type_variant2(self):
        """Test another complex case where `__text_text___` may be detected on accident."""

        self.check_markdown(
            'on the __1-4 row__ of the AP Combat Table ___and___ receive',
            '<p>on the <strong>1-4 row</strong> of the AP Combat Table <em><strong>and</strong></em> receive</p>'
        )

    def test_nested(self):
        """Test nested."""

        self.check_markdown(
            '**test *text text**',
            '<p>*<em>test <em>text text</em></em></p>'
        )

    def test_heavily_nested(self):
        """Test heavily nested."""

        self.check_markdown(
            '***test **test *text text** test* test***',
            '<p><em><strong>test <em><em>test <em>text text</em></em> test</em> test</strong></em></p>'
        )

    def test_absurdly_nested(self):
        """Test absurdly nested."""

        self.check_markdown(
            '*test **test **test **test **test **test*',
            '<p>*test **test **test **test **test *<em>test</em></p>'
        )

    def test_tripple_nested(self):
        """Test triple nested."""

        self.check_markdown(
            '***test **test *test test* test** test***',
            '<p><em><strong>test <strong>test <em>test test</em> test</strong> test</strong></em></p>'
        )

    def test_nested_case_with_complex_element_wrapping(self):
        """Test element building when elements are wrapped in complex ways."""

        self.check_markdown(
            "***test **test *test test* test** test *test* test***",
            "<p><em><strong>test <strong>test <em>test test</em> test</strong> test <em>test</em> test</strong></em></p>"  # noqa: E501
        )

    def test_deep_nested_triple_case(self):
        """Test deep nested triple case."""

        self.check_markdown(
            "***a ***b c** d* e***",
            "<p><em><strong>a <em><strong>b c</strong> d</em> e</strong></em></p>"
        )

    def test_nested_underscore(self):
        """Test nested."""

        self.check_markdown(
            '__test _text text__',
            '<p>_<em>test <em>text text</em></em></p>'
        )

    def test_heavily_nested_underscore(self):
        """Test heavily nested."""

        self.check_markdown(
            '___test __test _text text__ test_ test___',
            '<p><em><strong>test <em><em>test <em>text text</em></em> test</em> test</strong></em></p>'
        )

    def test_absurdly_nested_underscore(self):
        """Test absurdly nested."""

        self.check_markdown(
            '_test __test __test __test __test __test_',
            '<p>_test __test __test __test __test _<em>test</em></p>'
        )

    def test_tripple_nested_underscore(self):
        """Test triple nested."""

        self.check_markdown(
            '___test __test _test test_ test__ test___',
            '<p><em><strong>test <strong>test <em>test test</em> test</strong> test</strong></em></p>'
        )

    def test_nested_case_with_complex_element_wrapping_underscore(self):
        """Test element building when elements are wrapped in complex ways."""

        self.check_markdown(
            "___test __test _test test_ test__ test _test_ test___",
            "<p><em><strong>test <strong>test <em>test test</em> test</strong> test <em>test</em> test</strong></em></p>"  # noqa: E501
        )

    def test_deep_nested_triple_case_underscore(self):
        """Test deep nested triple case."""

        self.check_markdown(
            "___a ___b c__ d_ e___",
            "<p><em><strong>a <em><strong>b c</strong> d</em> e</strong></em></p>"
        )

    def test_complex_cases_star(self):
        """Test some complex cases for asterisks."""

        self.check_markdown(
            '''
            ***I'm italic and bold* I am just bold.**

            ***I'm bold and italic!** I am just italic.*

            *italic and **italic bold*** and *italic*

            **bold and *italic bold*** and *italic*

            ***I'm italic and bold* I am just bold.** *italic*

            ***I'm bold and italic!** I am just italic.* *italic*

            *italic and **italic bold*** and not italic*

            **bold and *italic bold*** and not bold*

            *italic and **italic bold***

            **bold and *italic bold***

            *italic **italic bold** italic*

            ***italic and bold* bold**: foo bar **italic**

            ***italic and bold** italic* foo bar **italic**

            *italic and **italic bold*** **italic**

            **bold and *italic bold*** **italic**

            **bold*italic bold***
            ''',
            '''
            <p><strong><em>I'm italic and bold</em> I am just bold.</strong></p>
            <p><em><strong>I'm bold and italic!</strong> I am just italic.</em></p>
            <p><em>italic and <strong>italic bold</strong></em> and <em>italic</em></p>
            <p><strong>bold and <em>italic bold</em></strong> and <em>italic</em></p>
            <p><strong><em>I'm italic and bold</em> I am just bold.</strong> <em>italic</em></p>
            <p><em><strong>I'm bold and italic!</strong> I am just italic.</em> <em>italic</em></p>
            <p><em>italic and <strong>italic bold</strong></em> and not italic*</p>
            <p><strong>bold and <em>italic bold</em></strong> and not bold*</p>
            <p><em>italic and <strong>italic bold</strong></em></p>
            <p><strong>bold and <em>italic bold</em></strong></p>
            <p><em>italic <strong>italic bold</strong> italic</em></p>
            <p><strong><em>italic and bold</em> bold</strong>: foo bar <strong>italic</strong></p>
            <p><em><strong>italic and bold</strong> italic</em> foo bar <strong>italic</strong></p>
            <p><em>italic and <strong>italic bold</strong></em> <strong>italic</strong></p>
            <p><strong>bold and <em>italic bold</em></strong> <strong>italic</strong></p>
            <p><strong>bold<em>italic bold</em></strong></p>
            ''',
            True
        )

    def test_complex_cases_underscore(self):
        """Test some complex cases for underscore."""

        self.check_markdown(
            '''
            ___I'm italic and bold_ I am just bold.__

            ___I'm bold and italic!__ I am just italic._

            _italic and __italic bold___ and _italic_

            __bold and _italic bold___ and _italic_

            ___I'm italic and bold_ I am just bold.__ _italic_

            ___I'm bold and italic!__ I am just italic._ _italic_

            _italic and __italic bold___ and not italic_

            __bold and _italic bold___ and not bold_

            _italic and __italic bold___

            __bold and _italic bold___

            _italic __italic bold__ italic_

            ___italic and bold_ bold__: foo bar __italic__

            ___italic and bold__ italic_ foo bar __italic__

            _italic and __italic bold___ __italic__

            __bold and _italic bold___ __italic__

            __bold_italic bold___
            ''',
            '''
            <p><strong><em>I'm italic and bold</em> I am just bold.</strong></p>
            <p><em><strong>I'm bold and italic!</strong> I am just italic.</em></p>
            <p><em>italic and <strong>italic bold</strong></em> and <em>italic</em></p>
            <p><strong>bold and <em>italic bold</em></strong> and <em>italic</em></p>
            <p><strong><em>I'm italic and bold</em> I am just bold.</strong> <em>italic</em></p>
            <p><em><strong>I'm bold and italic!</strong> I am just italic.</em> <em>italic</em></p>
            <p><em>italic and <strong>italic bold</strong></em> and not italic_</p>
            <p><strong>bold and <em>italic bold</em></strong> and not bold_</p>
            <p><em>italic and <strong>italic bold</strong></em></p>
            <p><strong>bold and <em>italic bold</em></strong></p>
            <p><em>italic <strong>italic bold</strong> italic</em></p>
            <p><strong><em>italic and bold</em> bold</strong>: foo bar <strong>italic</strong></p>
            <p><em><strong>italic and bold</strong> italic</em> foo bar <strong>italic</strong></p>
            <p><em>italic and <strong>italic bold</strong></em> <strong>italic</strong></p>
            <p><strong>bold and <em>italic bold</em></strong> <strong>italic</strong></p>
            <p><strong>bold<em>italic bold</em></strong></p>
            ''',
            True
        )


class TestBetterSmartAll(util.MdCase):
    """Test escaping cases for BetterEm with smart enabled everywhere."""

    extension = [
        'pymdownx.betterem'
    ]
    extension_configs = {
        "pymdownx.betterem": {
            "smart_enable": "all"
        }
    }

    def test_nested(self):
        """Test nested."""

        self.check_markdown(
            '**test *text text**',
            '<p>*<em>test <em>text text</em></em></p>'
        )

    def test_heavily_nested(self):
        """Test heavily nested."""

        self.check_markdown(
            '***test **test *text text** test* test***',
            '<p><em><strong>test <em><em>test <em>text text</em></em> test</em> test</strong></em></p>'
        )

    def test_absurdly_nested(self):
        """Test absurdly nested."""

        self.check_markdown(
            '*test **test **test **test **test **test*',
            '<p>*test **test **test **test **test *<em>test</em></p>'
        )

    def test_tripple_nested(self):
        """Test triple nested."""

        self.check_markdown(
            '***test **test *test test* test** test***',
            '<p><em><strong>test <strong>test <em>test test</em> test</strong> test</strong></em></p>'
        )

    def test_nested_case_with_complex_element_wrapping(self):
        """Test element building when elements are wrapped in complex ways."""

        self.check_markdown(
            "***test **test *test test* test** test *test* test***",
            "<p><em><strong>test <strong>test <em>test test</em> test</strong> test <em>test</em> test</strong></em></p>"  # noqa: E501
        )

    def test_deep_nested_triple_case(self):
        """Test deep nested triple case."""

        self.check_markdown(
            "***a ***b c** d* e***",
            "<p><em><strong>a <em><strong>b c</strong> d</em> e</strong></em></p>"
        )

    def test_nested_underscore(self):
        """Test nested."""

        self.check_markdown(
            '__test _text text__',
            '<p>_<em>test <em>text text</em></em></p>'
        )

    def test_heavily_nested_underscore(self):
        """Test heavily nested."""

        self.check_markdown(
            '___test __test _text text__ test_ test___',
            '<p><em><strong>test <em><em>test <em>text text</em></em> test</em> test</strong></em></p>'
        )

    def test_absurdly_nested_underscore(self):
        """Test absurdly nested."""

        self.check_markdown(
            '_test __test __test __test __test __test_',
            '<p>_test __test __test __test __test _<em>test</em></p>'
        )

    def test_tripple_nested_underscore(self):
        """Test triple nested."""

        self.check_markdown(
            '___test __test _test test_ test__ test___',
            '<p><em><strong>test <strong>test <em>test test</em> test</strong> test</strong></em></p>'
        )

    def test_nested_case_with_complex_element_wrapping_underscore(self):
        """Test element building when elements are wrapped in complex ways."""

        self.check_markdown(
            "___test __test _test test_ test__ test _test_ test___",
            "<p><em><strong>test <strong>test <em>test test</em> test</strong> test <em>test</em> test</strong></em></p>"  # noqa: E501
        )

    def test_deep_nested_triple_case_underscore(self):
        """Test deep nested triple case."""

        self.check_markdown(
            "___a ___b c__ d_ e___",
            "<p><em><strong>a <em><strong>b c</strong> d</em> e</strong></em></p>"
        )

    def test_complex_cases_star(self):
        """Test some complex cases for asterisks."""

        self.check_markdown(
            '''
            ***I'm italic and bold* I am just bold.**

            ***I'm bold and italic!** I am just italic.*

            *italic and **italic bold*** and *italic*

            **bold and *italic bold*** and *italic*

            ***I'm italic and bold* I am just bold.** *italic*

            ***I'm bold and italic!** I am just italic.* *italic*

            *italic and **italic bold*** and not italic*

            **bold and *italic bold*** and not italic*

            *italic and **italic bold***

            **bold and *italic bold***

            *italic **italic bold** italic*

            ***italic and bold* bold**: foo bar **bold**

            ***italic and bold** italic* foo bar **bold**

            *italic and **italic bold*** **bold**

            **bold and *italic bold*** **bold**

            **bold*and bold***
            ''',
            '''
            <p><strong><em>I'm italic and bold</em> I am just bold.</strong></p>
            <p><em><strong>I'm bold and italic!</strong> I am just italic.</em></p>
            <p><em>italic and <strong>italic bold</strong></em> and <em>italic</em></p>
            <p><strong>bold and <em>italic bold</em></strong> and <em>italic</em></p>
            <p><strong><em>I'm italic and bold</em> I am just bold.</strong> <em>italic</em></p>
            <p><em><strong>I'm bold and italic!</strong> I am just italic.</em> <em>italic</em></p>
            <p><em>italic and <strong>italic bold</strong></em> and not italic*</p>
            <p><strong>bold and <em>italic bold</em></strong> and not italic*</p>
            <p><em>italic and <strong>italic bold</strong></em></p>
            <p><strong>bold and <em>italic bold</em></strong></p>
            <p><em>italic <strong>italic bold</strong> italic</em></p>
            <p><strong><em>italic and bold</em> bold</strong>: foo bar <strong>bold</strong></p>
            <p><em><strong>italic and bold</strong> italic</em> foo bar <strong>bold</strong></p>
            <p><em>italic and <strong>italic bold</strong></em> <strong>bold</strong></p>
            <p><strong>bold and <em>italic bold</em></strong> <strong>bold</strong></p>
            <p><strong>bold*and bold</strong>*</p>
            ''',
            True
        )

    def test_complex_cases_underscore(self):
        """Test some complex cases for underscore."""

        self.check_markdown(
            '''
            ___I'm italic and bold_ I am just bold.__

            ___I'm bold and italic!__ I am just italic._

            _italic and __italic bold___ and _italic_

            __bold and _italic bold___ and _italic_

            ___I'm italic and bold_ I am just bold.__ _italic_

            ___I'm bold and italic!__ I am just italic._ _italic_

            _italic and __italic bold___ and not italic_

            __bold and _italic bold___ and not italic_

            _italic and __italic bold___

            __bold and _italic bold___

            _italic __italic bold__ italic_

            ___italic and bold_ bold__: foo bar __bold__

            ___italic and bold__ italic_ foo bar __bold__

            _italic and __italic bold___ __bold__

            __bold and _italic bold___ __bold__

            __bold_and bold___
            ''',
            '''
            <p><strong><em>I'm italic and bold</em> I am just bold.</strong></p>
            <p><em><strong>I'm bold and italic!</strong> I am just italic.</em></p>
            <p><em>italic and <strong>italic bold</strong></em> and <em>italic</em></p>
            <p><strong>bold and <em>italic bold</em></strong> and <em>italic</em></p>
            <p><strong><em>I'm italic and bold</em> I am just bold.</strong> <em>italic</em></p>
            <p><em><strong>I'm bold and italic!</strong> I am just italic.</em> <em>italic</em></p>
            <p><em>italic and <strong>italic bold</strong></em> and not italic_</p>
            <p><strong>bold and <em>italic bold</em></strong> and not italic_</p>
            <p><em>italic and <strong>italic bold</strong></em></p>
            <p><strong>bold and <em>italic bold</em></strong></p>
            <p><em>italic <strong>italic bold</strong> italic</em></p>
            <p><strong><em>italic and bold</em> bold</strong>: foo bar <strong>bold</strong></p>
            <p><em><strong>italic and bold</strong> italic</em> foo bar <strong>bold</strong></p>
            <p><em>italic and <strong>italic bold</strong></em> <strong>bold</strong></p>
            <p><strong>bold and <em>italic bold</em></strong> <strong>bold</strong></p>
            <p><strong>bold_and bold</strong>_</p>
            ''',
            True
        )


class TestBetterEmMixedSmart(util.MdCase):
    """Tests BetterEm with mixed smart approach."""

    extension = [
        'pymdownx.betterem'
    ]
    extension_configs = {}

    def test_legacy(self):
        """Test normal smart mode."""

        self.check_markdown(
            """
            Test: * Won't highlight *

            Test: *Will highlight*

            Test: ***I'm italic and bold* I am just bold.**

            Test: ***I'm bold and italic!** I am just italic.*

            Test: ___A lot of underscores____________is okay___

            Test: __This will NOT all be bold __because of the placement of the center underscores.__

            Test: __This will all be bold __ because of the placement of the center underscores.__

            Test: __This will NOT all be bold__ because of the placement of the center underscores.__

            Test: __This will all be italic_ because the token is less than that of the surrounding.__

            Test: This is text __bold _italic bold___ with more text

            Test: *All will * be italic*

            Test: *All will NOT *be italic*

            Test: *All will not* be italic*

            Test: *All will not ** be italic*

            Test: **All will * be bold**

            Test: *All will *be italic**

            Test: **All will not*** be bold**

            Test: **All will not *** be bold**

            Test: This is text **bold *italic bold*** with more text

            Test: **test *test* *test* test**

            Test: ***test* test *test***

            Test: *test * test*

            Test: **test ** test**

            *a**b**c**d**e**f*

            Test: __test _test_ _test_ test__

            Test: ___test_ test _test___

            Test: _test _ test_

            Test: __test __ test__

            Test: **test *(test)* test**

            Test: __test _(test)_ test__

            One asterisk: *

            One underscore: _

            Two asterisks: **

            With spaces: * *

            Two underscores __

            with spaces: _ _

            three asterisks: ***

            with spaces: * * *

            three underscores: ___

            with spaces: _ _ _

            One char: _a_

            _a__b__c__d__e__f_

            *a**b***c**d***e**f**

            *a**b***c**d***e**f*

            ___bold and italic***bold and italic**bold and italic*__ italic_
            """,
            """
            <p>Test: * Won't highlight *</p>
            <p>Test: <em>Will highlight</em></p>
            <p>Test: <strong><em>I'm italic and bold</em> I am just bold.</strong></p>
            <p>Test: <em><strong>I'm bold and italic!</strong> I am just italic.</em></p>
            <p>Test: <em><strong>A lot of underscores____________is okay</strong></em></p>
            <p>Test: __This will NOT all be bold <strong>because of the placement of the center underscores.</strong></p>
            <p>Test: <strong>This will all be bold __ because of the placement of the center underscores.</strong></p>
            <p>Test: <strong>This will NOT all be bold</strong> because of the placement of the center underscores.__</p>
            <p>Test: <em><em>This will all be italic</em> because the token is less than that of the surrounding.</em>_</p>
            <p>Test: This is text <strong>bold <em>italic bold</em></strong> with more text</p>
            <p>Test: <em>All will * be italic</em></p>
            <p>Test: *All will NOT <em>be italic</em></p>
            <p>Test: <em>All will not</em> be italic*</p>
            <p>Test: <em>All will not ** be italic</em></p>
            <p>Test: <strong>All will * be bold</strong></p>
            <p>Test: <em>All will <em>be italic</em></em></p>
            <p>Test: <strong>All will not</strong>* be bold**</p>
            <p>Test: <strong>All will not *** be bold</strong></p>
            <p>Test: This is text <strong>bold <em>italic bold</em></strong> with more text</p>
            <p>Test: <strong>test <em>test</em> <em>test</em> test</strong></p>
            <p>Test: <strong><em>test</em> test <em>test</em></strong></p>
            <p>Test: <em>test * test</em></p>
            <p>Test: <strong>test ** test</strong></p>
            <p><em>a<strong>b</strong>c<strong>d</strong>e**f</em></p>
            <p>Test: <strong>test <em>test</em> <em>test</em> test</strong></p>
            <p>Test: <strong><em>test</em> test <em>test</em></strong></p>
            <p>Test: <em>test _ test</em></p>
            <p>Test: <strong>test __ test</strong></p>
            <p>Test: <strong>test <em>(test)</em> test</strong></p>
            <p>Test: <strong>test <em>(test)</em> test</strong></p>
            <p>One asterisk: *</p>
            <p>One underscore: _</p>
            <p>Two asterisks: **</p>
            <p>With spaces: * *</p>
            <p>Two underscores __</p>
            <p>with spaces: _ _</p>
            <p>three asterisks: ***</p>
            <p>with spaces: * * *</p>
            <p>three underscores: ___</p>
            <p>with spaces: _ _ _</p>
            <p>One char: <em>a</em></p>
            <p><em>a__b__c__d__e__f</em></p>
            <p><em>a<strong>b</strong></em>c<strong>d</strong><em>e</em><em>f</em>*</p>
            <p><em>a<strong>b</strong></em>c<strong>d</strong><em>e</em>*f*</p>
            <p><em><strong>bold and italic<em><strong>bold and italic</strong>bold and italic</em></strong> italic</em></p>
            """,  # noqa: E501
            True
        )


class TestBetterEmReverseMixed(util.MdCase):
    """Tests BetterEm with smart mode reversed."""

    extension = [
        'pymdownx.betterem'
    ]
    extension_configs = {
        "pymdownx.betterem": {
            "smart_enable": "asterisk"
        }
    }

    def test_complex_cases(self):
        """Test smart mode reversed."""

        self.check_markdown(
            """
            Test: _ Won't highlight _

            Test: _Will highlight_

            Test: ___I'm italic and bold_ I am just bold.__

            Test: ___I'm bold and italic!__ I am just italic._

            Test: ***A lot of asterisks************is okay***

            Test: **This will NOT all be bold **because of the placement of the center asterisk.**

            Test: **This will all be bold ** because of the placement of the center asterisk.**

            Test: **This will NOT all be bold** because of the placement of the center asterisk.**

            Test: **This will all be italic* because the token is less than that of the surrounding.**

            Test: This is text **bold *italic bold*** with more text

            Test: _All will _ be italic_

            Test: _All will NOT _be italic_

            Test: _All will not_ be italic_

            Test: _All will not __ be italic_

            Test: __All will _ be bold__

            Test: _All will _be italic__

            Test: __All will not___ be bold__

            Test: __All will not ___ be bold__

            Test: This is text __bold _italic bold___ with more text

            Test: **test *test* *test* test**

            Test: ***test* test *test***

            Test: *test * test*

            Test: **test ** test**

            Test: __test _test_ _test_ test__

            Test: ___test_ test _test___

            Test: _test _ test_

            Test: __test __ test__

            Test: **test *(test)* test**

            Test: __test _(test)_ test__

            *test *test te**st test* test*
            """,
            """
            <p>Test: _ Won't highlight _</p>
            <p>Test: <em>Will highlight</em></p>
            <p>Test: <strong><em>I'm italic and bold</em> I am just bold.</strong></p>
            <p>Test: <em><strong>I'm bold and italic!</strong> I am just italic.</em></p>
            <p>Test: <em><strong>A lot of asterisks************is okay</strong></em></p>
            <p>Test: **This will NOT all be bold <strong>because of the placement of the center asterisk.</strong></p>
            <p>Test: <strong>This will all be bold ** because of the placement of the center asterisk.</strong></p>
            <p>Test: <strong>This will NOT all be bold</strong> because of the placement of the center asterisk.**</p>
            <p>Test: <em><em>This will all be italic</em> because the token is less than that of the surrounding.</em>*</p>
            <p>Test: This is text <strong>bold <em>italic bold</em></strong> with more text</p>
            <p>Test: <em>All will _ be italic</em></p>
            <p>Test: _All will NOT <em>be italic</em></p>
            <p>Test: <em>All will not</em> be italic_</p>
            <p>Test: <em>All will not __ be italic</em></p>
            <p>Test: <strong>All will _ be bold</strong></p>
            <p>Test: <em>All will <em>be italic</em></em></p>
            <p>Test: <strong>All will not</strong>_ be bold__</p>
            <p>Test: <strong>All will not ___ be bold</strong></p>
            <p>Test: This is text <strong>bold <em>italic bold</em></strong> with more text</p>
            <p>Test: <strong>test <em>test</em> <em>test</em> test</strong></p>
            <p>Test: <strong><em>test</em> test <em>test</em></strong></p>
            <p>Test: <em>test * test</em></p>
            <p>Test: <strong>test ** test</strong></p>
            <p>Test: <strong>test <em>test</em> <em>test</em> test</strong></p>
            <p>Test: <strong><em>test</em> test <em>test</em></strong></p>
            <p>Test: <em>test _ test</em></p>
            <p>Test: <strong>test __ test</strong></p>
            <p>Test: <strong>test <em>(test)</em> test</strong></p>
            <p>Test: <strong>test <em>(test)</em> test</strong></p>
            <p><em>test <em>test te**st test</em> test</em></p>
            """,  # noqa: E501
            True

        )


class TestCommonMark(util.MdCase):
    """Test CommonMark."""

    extension = [
        'pymdownx.betterem'
    ]
    extension_configs = {}


    def test_commonmark(self):
        """Test CommonMark."""

        self.check_markdown(
            R"""
            *foo bar*

            a * foo bar*

            a*"foo"*

            *$*alpha.

            *£*bravo.

            *€*charlie.

            * a *

            foo*bar*

            5*6*78

            _foo bar_

            _ foo bar_

            a_"foo"_

            foo_bar_

            5_6_78

            пристаням_стремятся_

            aa_"bb"_cc

            foo-_(bar)_

            _foo*

            *foo bar *

            *foo bar
            *

            *(*foo)

            *(*foo*)*

            *foo*bar

            _foo bar _

            _(_foo)

            _(_foo_)_

            _foo_bar

            _пристаням_стремятся

            _foo_bar_baz_

            _(bar)_.

            **foo bar**

            ** foo bar**

            a**"foo"**

            foo**bar**

            __foo bar__

            __ foo bar__

            __
            foo bar__

            a__"foo"__

            foo__bar__

            5__6__78

            пристаням__стремятся__

            __foo, __bar__, baz__

            foo-__(bar)__

            **foo bar **

            **(**foo)

            *(**foo**)*

            **Gomphocarpus (*Gomphocarpus physocarpus*, syn.
            *Asclepias physocarpa*)**

            **foo "*bar*" foo**

            **foo**bar

            __foo bar __

            __(__foo)

            _(__foo__)_

            __foo__bar

            __пристаням__стремятся

            __foo__bar__baz__

            __(bar)__.

            *foo [bar](/url)*

            *foo
            bar*

            _foo __bar__ baz_

            _foo _bar_ baz_

            __foo_ bar_

            *foo *bar**

            *foo **bar** baz*

            *foo**bar**baz*

            *foo**bar*

            ***foo** bar*

            *foo **bar***

            *foo**bar***

            foo***bar***baz

            foo******bar*********baz

            *foo **bar *baz* bim** bop*

            *foo [*bar*](/url)*

            ** is not an empty emphasis

            **** is not an empty strong emphasis

            **foo [bar](/url)**

            **foo
            bar**

            __foo _bar_ baz__

            __foo __bar__ baz__

            ____foo__ bar__

            **foo **bar****

            **foo *bar* baz**

            **foo*bar*baz**

            ***foo* bar**

            **foo *bar***

            **foo *bar **baz**
            bim* bop**

            **foo [*bar*](/url)**

            __ is not an empty emphasis

            ____ is not an empty strong emphasis

            foo ***

            foo *\**

            foo *_*

            foo *****

            foo **\***

            foo **_**

            **foo*

            *foo**

            ***foo**

            ****foo*

            **foo***

            *foo****

            foo ___

            foo _\__

            foo _*_

            foo _____

            foo __\___

            foo __*__

            __foo_

            _foo__

            ___foo__

            ____foo_

            __foo___

            _foo____

            **foo**

            *_foo_*

            __foo__

            _*foo*_

            ****foo****

            ____foo____

            ******foo******

            ***foo***

            _____foo_____

            *foo _bar* baz_

            *foo __bar *baz bim__ bam*

            **foo **bar baz**

            *foo *bar baz*

            *[bar*](/url)

            _foo [bar_](/url)

            *<img src="foo" title="*"/>

            **<a href="**">

            __<a href="__">

            *a `*`*

            _a `_`_

            **a<https://foo.bar/?q=**>

            __a<https://foo.bar/?q=__>
            """,  # noqa: RUF001
            """
            <p><em>foo bar</em></p>
            <p>a * foo bar*</p>
            <p>a*"foo"*</p>
            <p>*$*alpha.</p>
            <p>*£*bravo.</p>
            <p>*€*charlie.</p>
            <p>* a *</p>
            <p>foo<em>bar</em></p>
            <p>5<em>6</em>78</p>
            <p><em>foo bar</em></p>
            <p>_ foo bar_</p>
            <p>a_"foo"_</p>
            <p>foo_bar_</p>
            <p>5_6_78</p>
            <p>пристаням_стремятся_</p>
            <p>aa_"bb"_cc</p>
            <p>foo-<em>(bar)</em></p>
            <p>_foo*</p>
            <p>*foo bar *</p>
            <p>*foo bar
            *</p>
            <p>*(*foo)</p>
            <p><em>(<em>foo</em>)</em></p>
            <p><em>foo</em>bar</p>
            <p>_foo bar _</p>
            <p>_(_foo)</p>
            <p><em>(<em>foo</em>)</em></p>
            <p>_foo_bar</p>
            <p>_пристаням_стремятся</p>
            <p><em>foo_bar_baz</em></p>
            <p><em>(bar)</em>.</p>
            <p><strong>foo bar</strong></p>
            <p>** foo bar**</p>
            <p>a**"foo"**</p>
            <p>foo<strong>bar</strong></p>
            <p><strong>foo bar</strong></p>
            <p>__ foo bar__</p>
            <p>__
            foo bar__</p>
            <p>a__"foo"__</p>
            <p>foo__bar__</p>
            <p>5__6__78</p>
            <p>пристаням__стремятся__</p>
            <p><strong>foo, <strong>bar</strong>, baz</strong></p>
            <p>foo-<strong>(bar)</strong></p>
            <p>**foo bar **</p>
            <p>**(**foo)</p>
            <p><em>(<strong>foo</strong>)</em></p>
            <p><strong>Gomphocarpus (<em>Gomphocarpus physocarpus</em>, syn.
            <em>Asclepias physocarpa</em>)</strong></p>
            <p><strong>foo "<em>bar</em>" foo</strong></p>
            <p><strong>foo</strong>bar</p>
            <p>__foo bar __</p>
            <p>__(__foo)</p>
            <p><em>(<strong>foo</strong>)</em></p>
            <p>__foo__bar</p>
            <p>__пристаням__стремятся</p>
            <p><strong>foo__bar__baz</strong></p>
            <p><strong>(bar)</strong>.</p>
            <p><em>foo <a href="/url">bar</a></em></p>
            <p><em>foo
            bar</em></p>
            <p><em>foo <strong>bar</strong> baz</em></p>
            <p><em>foo <em>bar</em> baz</em></p>
            <p><em><em>foo</em> bar</em></p>
            <p><em>foo <em>bar</em></em></p>
            <p><em>foo <strong>bar</strong> baz</em></p>
            <p><em>foo<strong>bar</strong>baz</em></p>
            <p><em>foo**bar</em></p>
            <p><em><strong>foo</strong> bar</em></p>
            <p><em>foo <strong>bar</strong></em></p>
            <p><em>foo<strong>bar</strong></em></p>
            <p>foo<em><strong>bar</strong></em>baz</p>
            <p>foo<strong><strong><strong>bar</strong></strong></strong>***baz</p>
            <p><em>foo <strong>bar <em>baz</em> bim</strong> bop</em></p>
            <p><em>foo <a href="/url"><em>bar</em></a></em></p>
            <p>** is not an empty emphasis</p>
            <p>**** is not an empty strong emphasis</p>
            <p><strong>foo <a href="/url">bar</a></strong></p>
            <p><strong>foo
            bar</strong></p>
            <p><strong>foo <em>bar</em> baz</strong></p>
            <p><strong>foo <strong>bar</strong> baz</strong></p>
            <p><strong><strong>foo</strong> bar</strong></p>
            <p><strong>foo <strong>bar</strong></strong></p>
            <p><strong>foo <em>bar</em> baz</strong></p>
            <p><strong>foo<em>bar</em>baz</strong></p>
            <p><strong><em>foo</em> bar</strong></p>
            <p><strong>foo <em>bar</em></strong></p>
            <p><strong>foo <em>bar <strong>baz</strong>
            bim</em> bop</strong></p>
            <p><strong>foo <a href="/url"><em>bar</em></a></strong></p>
            <p>__ is not an empty emphasis</p>
            <p>____ is not an empty strong emphasis</p>
            <p>foo ***</p>
            <p>foo <em>*</em></p>
            <p>foo <em>_</em></p>
            <p>foo *****</p>
            <p>foo <strong>*</strong></p>
            <p>foo <strong>_</strong></p>
            <p>*<em>foo</em></p>
            <p><em>foo</em>*</p>
            <p>*<strong>foo</strong></p>
            <p>***<em>foo</em></p>
            <p><strong>foo</strong>*</p>
            <p><em>foo</em>***</p>
            <p>foo ___</p>
            <p>foo <em>_</em></p>
            <p>foo <em>*</em></p>
            <p>foo _____</p>
            <p>foo <strong>_</strong></p>
            <p>foo <strong>*</strong></p>
            <p>_<em>foo</em></p>
            <p><em>foo</em>_</p>
            <p>_<strong>foo</strong></p>
            <p>___<em>foo</em></p>
            <p><strong>foo</strong>_</p>
            <p><em>foo</em>___</p>
            <p><strong>foo</strong></p>
            <p><em><em>foo</em></em></p>
            <p><strong>foo</strong></p>
            <p><em><em>foo</em></em></p>
            <p><strong><strong>foo</strong></strong></p>
            <p><strong><strong>foo</strong></strong></p>
            <p><strong><strong><strong>foo</strong></strong></strong></p>
            <p><em><strong>foo</strong></em></p>
            <p><em><strong><strong>foo</strong></strong></em></p>
            <p><em>foo _bar</em> baz_</p>
            <p><em>foo <strong>bar *baz bim</strong> bam</em></p>
            <p>**foo <strong>bar baz</strong></p>
            <p>*foo <em>bar baz</em></p>
            <p>*<a href="/url">bar*</a></p>
            <p>_foo <a href="/url">bar_</a></p>
            <p>*<img src="foo" title="*"/></p>
            <p>**<a href="**"></p>
            <p>__<a href="__"></p>
            <p><em>a <code>*</code></em></p>
            <p><em>a <code>_</code></em></p>
            <p>**a<a href="https://foo.bar/?q=**">https://foo.bar/?q=**</a></p>
            <p>__a<a href="https://foo.bar/?q=__">https://foo.bar/?q=__</a></p>
            """,  # noqa: RUF001
            True
        )


class TestRuleOfThree(util.MdCase):
    """Test CommonMark "rule of 3" handling of ambiguous closers."""

    extension = [
        'pymdownx.betterem'
    ]
    extension_configs = {}

    def test_ambiguous_closer_skips_rejected_opener(self):
        """Test that an ambiguous closer can skip an opener rejected by the rule of 3."""

        self.check_markdown(
            '__a "_b"__: x',
            '<p><strong>a "_b"</strong>: x</p>'
        )

    def test_ambiguous_closer_skips_rejected_opener_asterisk(self):
        """Test the rule of 3 with asterisks."""

        self.check_markdown(
            '**a "*b"**: x',
            '<p><strong>a "*b"</strong>: x</p>'
        )

    def test_attribute_list_like_content(self):
        """Test the rule of 3 with a link followed by attribute list like content."""

        self.check_markdown(
            '__[A](u){target="_blank"}__: x',
            '<p><strong><a href="u">A</a>{target="_blank"}</strong>: x</p>'
        )

    def test_rejected_opener_is_original_run_length(self):
        """Test that the original length of a partially consumed run is used for the rule of 3."""

        self.check_markdown(
            '__a_ __"_: x',
            '<p>_<em>a</em> __"_: x</p>'
        )

    def test_unambiguous_closer_unaffected(self):
        """Test that an unambiguous closer is not subject to the rule of 3."""

        self.check_markdown(
            '__a "_b" c__ x',
            '<p>_<em>a "<em>b" c</em></em> x</p>'
        )

    def test_remainder_classified_by_original_context(self):
        """Test that the unused part of a closing run is classified by what preceded the run, not the placeholder."""

        self.check_markdown(
            '_a__"__"_: x',
            '<p><em>a</em>_"__"_: x</p>'
        )

    def test_remainder_classified_by_original_context_three(self):
        """Test the unused part of a longer closing run."""

        self.check_markdown(
            '_a___"_"__: x',
            '<p><em>a</em>__"_"__: x</p>'
        )

    def test_placeholder_treated_as_punctuation(self):
        """Test that a placeholder from a different delimiter is still treated as punctuation."""

        self.check_markdown(
            '*test*_"test"_',
            '<p><em>test</em><em>"test"</em></p>'
        )

    def test_ambiguous_closer_pairs_with_partially_consumed_opener(self):
        """Test that the rule of 3 uses the original run length of a partially consumed opener."""

        self.check_markdown(
            '**a*_**: x',
            '<p><em><em>a</em>_</em>*: x</p>'
        )

    def test_ambiguous_closer_rejected_by_original_run_length(self):
        """Test that the rule of 3 still rejects a pairing based on the original run lengths."""

        # The `*` could open or close, so it cannot close `**` (1 + 2 is a multiple of 3), and `**` pairs instead.
        self.check_markdown(
            '**a*b**: x',
            '<p><strong>a*b</strong>: x</p>'
        )

    def test_rule_of_3_many_unclosed_openers(self):
        """Test that unclosed openers rejected by the rule of 3 are not searched again for every closer."""

        count = 10000
        self.check_markdown(
            '*a **b*a **b' * count,
            '<p>' + '<em>a **b</em>a **b' * count + '</p>'
        )


class TestNoPunctuationRules(util.MdCase):
    """Test no punctuation rules."""

    extension = [
        'pymdownx.betterem'
    ]
    extension_configs = {
        'pymdownx.betterem': {
            'punctuation': False
        }
    }

    def test_no_punct(self):
        """Test no punctuation rules."""

        self.check_markdown(
            '**단어(설명)**입니다.',
            '<p><strong>단어(설명)</strong>입니다.</p>'
        )

    def test_ambiguous_closer_skips_rejected_opener(self):
        """Test that an ambiguous closer can skip an opener rejected by the rule of 3."""

        self.check_markdown(
            '__a "_b"__: x',
            '<p><strong>a "_b"</strong>: x</p>'
        )

    def test_attribute_list_like_content(self):
        """Test the rule of 3 with a link followed by attribute list like content."""

        self.check_markdown(
            '__[A](u){target="_blank"}__: x',
            '<p><strong><a href="u">A</a>{target="_blank"}</strong>: x</p>'
        )

    def test_remainder_classified_by_original_context(self):
        """Test that the unused part of a closing run is classified by what preceded the run."""

        self.check_markdown(
            '_a__"__"_: x',
            '<p><em>a</em>_"__"_: x</p>'
        )

    def test_placeholder_treated_as_punctuation(self):
        """Test that a placeholder from a different delimiter is still treated as punctuation."""

        self.check_markdown(
            '*test*_"test"_',
            '<p><em>test</em><em>"test"</em></p>'
        )

    def test_stray_token_before_cached_region(self):
        """Test that a stray token between cached regions does not corrupt the cached region's offset."""

        self.check_markdown(
            '***l* * **e**',
            '<p>**<em>l</em> * <strong>e</strong></p>'
        )

        self.check_markdown(
            '**l* * **e**',
            '<p>*<em>l</em> * <strong>e</strong></p>'
        )

    def test_unused_tokens_in_returned_element_tail(self):
        """Test that tokens inside an element's tail are not processed against regions cached for the parent text."""

        self.check_markdown(
            '__*)a.* *ab_a_ _)_(*',
            '<p>_<em><em>)a.</em> *ab_a</em> <em>)</em>(*</p>'
        )

    def test_rule_of_3_many_unclosed_openers(self):
        """Test that unclosed openers rejected by the rule of 3 are not searched again for every closer."""

        count = 10000
        self.check_markdown(
            '*a **b*a **b' * count,
            '<p>' + '<em>a **b</em>a **b' * count + '</p>'
        )


class TestCommonMarkOrder(util.MdCase):
    """Test that delimiters pair the same way as the CommonMark reference implementation (`commonmark.js`)."""

    extension = ['pymdownx.betterem']

    def test_closer_rule_of_3(self):
        """Test that the rule of 3 applies when the closer can both open and close."""

        self.check_markdown('.*.**', '<p>.*.**</p>')
        self.check_markdown('**.*.**', '<p><strong>.*.</strong></p>')

    def test_rule_of_3_leftover_closer(self):
        """Test that what is left of a closer still follows the rule of 3."""

        self.check_markdown('**a*.*.', '<p>*<em>a</em>.*.</p>')
        self.check_markdown('**a*_*_', '<p>*<em>a</em><em>*</em></p>')

    def test_leftover_closer_keeps_flanking(self):
        """Test that what is left of an ambiguous closer can still open."""

        self.check_markdown('*_*a__*', '<p>*_<em>a__</em></p>')

    def test_resume_after_unpaired_run(self):
        """Test that pairing resumes after a run that could not be used, not inside it."""

        self.check_markdown('*____._', '<p>*___<em>.</em></p>')
        self.check_markdown('.****_*', '<p>.***<em>_</em></p>')

    def test_nested_tails(self):
        """Test text after several spans that close together ends up in the right span."""

        self.check_markdown('_***)*.*$*_b__', '<p><em><em><em><em>)</em>.</em>$</em><em>b</em></em></p>')
        self.check_markdown(
            '___***(*_)_***\u00ab*_',
            '<p><em><em><em>**<em>(</em></em>)</em>**<em>\u00ab</em></em></p>'
        )

    def test_inline_elements_are_punctuation(self):
        """Test that inline elements next to delimiters count as punctuation, as their source would."""

        self.check_markdown('a*`b`*c', '<p>a*<code>b</code>*c</p>')

    def test_escaped_punctuation_is_punctuation(self):
        """Test that escaped punctuation next to a delimiter counts as punctuation, as in CommonMark."""

        self.check_markdown(r'**a\-**b', '<p>**a-**b</p>')
        self.check_markdown(r'a**\-b**', '<p>a**-b**</p>')
        self.check_markdown(r'**\-a\-** b', '<p><strong>-a-</strong> b</p>')
        self.check_markdown(r'\**_*', '<p>*<em>_</em></p>')

    def test_escape_before_unpaired_run(self):
        """Test a run that cannot pair after an escape, followed by one that can."""

        self.check_markdown(r'\-** a *b\-*', '<p>-** a <em>b-</em></p>')

    def test_line_break_is_white_space(self):
        """Test that a hard line break counts as white space."""

        self.check_markdown('a**  \nb**', '<p>a**<br />\nb**</p>')
        self.check_markdown('*a*  \n*b*', '<p><em>a</em><br />\n<em>b</em></p>')


class TestBetterCached(util.MdCase):
    """Tests BetterEm with cached cases."""

    extension = [
        'pymdownx.betterem'
    ]
    extension_configs = {}


    def test_cache(self):
        """Test an explicit case that requires caching."""

        self.check_markdown(
            '*a **b** *c **d** *e **f**',
            '<p>*a <strong>b</strong> *c <strong>d</strong> *e <strong>f</strong></p>'
        )


class TestDelimiterProcessor(unittest.TestCase):
    """Test the delimiter processor."""

    def test_removal(self):
        """Test removal."""

        import markdown

        md = markdown.Markdown(extensions=['pymdownx.betterem', 'pymdownx.tilde'])
        d = md.inlinePatterns['delimiter']
        self.assertEqual(sorted(d.tokens), sorted(['*', '~', '_']))
        d.remove('~')
        self.assertEqual(sorted(d.tokens), sorted(['*', '_']))

    def test_removal_bad(self):
        """Test bad removal."""

        import markdown

        md = markdown.Markdown(extensions=['pymdownx.betterem', 'pymdownx.tilde'])
        d = md.inlinePatterns['delimiter']
        self.assertEqual(sorted(d.tokens), sorted(['*', '~', '_']))
        d.remove('^')
        self.assertEqual(sorted(d.tokens), sorted(['*', '~', '_']))
