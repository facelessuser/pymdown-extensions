"""Test caret."""
from .. import util
import markdown
import pytest


class TestCaretSmart(util.MdCase):
    """Test escaping cases for Caret with smart enabled."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {
        "pymdownx.caret": {
            "smart_insert": True
        }
    }

    def test_case_1(self):
        """Test case 1."""

        self.check_markdown(
            R"x^2^ + y^2^ = 4",
            "<p>x<sup>2</sup> + y<sup>2</sup> = 4</p>",
            True
        )

    def test_case_2(self):
        """Test case 2."""

        self.check_markdown(
            R"Text^superscript^",
            "<p>Text<sup>superscript</sup></p>",
            True
        )

    def test_case_3(self):
        """Test case 3."""

        self.check_markdown(
            R"Text^superscript failed^",
            "<p>Text^superscript failed^</p>",
            True
        )

    def test_case_4(self):
        """Test case 4."""

        self.check_markdown(
            R"Text^superscript\ success^",
            "<p>Text<sup>superscript success</sup></p>",
            True
        )

    def test_case_5(self):
        """Test case 5."""

        self.check_markdown(
            R"Test: ^^ Won't insert ^^",
            "<p>Test: ^^ Won't insert ^^</p>",
            True
        )

    def test_case_6(self):
        """Test case 6."""

        self.check_markdown(
            R"Test: ^^Will insert^^",
            "<p>Test: <ins>Will insert</ins></p>",
            True
        )

    def test_case_7(self):
        """Test case 7."""

        self.check_markdown(
            R"Test: \^\^Escaped\^\^",
            "<p>Test: ^^Escaped^^</p>",
            True
        )

    def test_case_8(self):
        """Test case 8."""

        self.check_markdown(
            R"Test: ^^This will NOT all be inserted ^^because of the placement of the center carets.^^",
            "<p>Test: ^^This will NOT all be inserted <ins>because of the placement of the center carets.</ins></p>",
            True
        )

    def test_case_9(self):
        """Test case 9."""

        self.check_markdown(
            R"Test: ^^This will all be inserted ^^ because of the placement of the center carets.^^",
            "<p>Test: <ins>This will all be inserted ^^ because of the placement of the center carets.</ins></p>",
            True
        )

    def test_case_10(self):
        """Test case 10."""

        self.check_markdown(
            R"Test: ^^This will NOT all be inserted^^ because of the placement of the center caret.^^",
            "<p>Test: <ins>This will NOT all be inserted</ins> because of the placement of the center caret.^^</p>",
            True
        )

    def test_case_11(self):
        """Test case 11."""

        self.check_markdown(
            R"Test: ^^This will all be inserted^ because of the token is less than that of the caret.^^",
            "<p>Test: <ins>This will all be inserted^ because of the token is less than that of the caret.</ins></p>",
            True
        )

    def test_case12(self):
        """Test case 12."""

        self.check_markdown(
            R"^^^a^^b^^c ^ d^^",
            "<p><ins><sup>a</sup><sup>b</sup>^c ^ d</ins></p>"
        )

    def test_case13(self):
        """Test case 13."""

        self.check_markdown(
            R"^^^a^a^b^c ^ d^^",
            "<p><sup><sup><sup>a</sup>a</sup>b</sup>c ^ d^^</p>"
        )

    def test_case14(self):
        """Test case 14."""

        self.check_markdown(
            R"^^^ a a^ b^^^",
            "<p>^^^ a a^ b^^^</p>"
        )

    def test_case15(self):
        """Test case 15."""

        self.check_markdown(
            R"^^^aa^ b^^^",
            "<p><ins><sup>aa</sup> b</ins>^</p>"
        )

    def test_case16(self):
        """Test case 16."""

        self.check_markdown(
            R"^^^aaa^^ ^b^ c^",
            "<p>^<ins>aaa</ins> <sup>b</sup> c^</p>"
        )

    def test_case17(self):
        """Test case 17."""

        self.check_markdown(
            R"^^^aaa^^^b^^c c^",
            "<p><sup><ins>aaa</ins></sup>b^^c c^</p>"
        )

    def test_case18(self):
        """Test case 18."""

        self.check_markdown(
            R"^^^aaa^^^^b^^ ^c c^",
            "<p><sup><ins>aaa</ins></sup>^b^^ ^c c^</p>"
        )

    def test_case19(self):
        """Test case 19."""

        self.check_markdown(
            R"^^^a b^ c^^",
            "<p>^<ins>a b^ c</ins></p>"
        )

    def test_case20(self):
        """Test case 20."""

        self.check_markdown(
            "^a ^^b^^",
            '<p>^a <ins>b</ins></p>'
        )

    def test_case21(self):
        """Test case 21."""

        self.check_markdown(
            "^^^a ^b^^",
            '<p>^^^a <sup>b</sup>^</p>'
        )

    def test_complex_cases(self):
        """Test some complex cases."""

        self.check_markdown(
            R'''
            ^^^I'm\ insert\ and\ sup^ I am just insert.^^

            ^^^I'm\ insert\ and\ sup!^^\ I\ am\ just\ sup.^

            ^sup\ and\ ^^sup\ insert^^^ and ^sup^

            ^^insert and ^sup\ insert^^^ and ^sup^

            ^^^I'm\ sup\ and\ insert^ I am just insert.^^ ^sup^

            ^^^I'm\ insert\ and\ sup!^^\ I\ am\ just\ sup.^ ^sup^

            ^sup\ and\ ^^sup\ insert^^^ and not sup^

            ^^insert and ^sup\ insert^^^ and not sup^

            ^sup\ and\ ^^sup\ insert^^^

            ^^insert and ^sup\ insert^^^

            ^sup\ ^^sup\ insert^^\ sup^

            ^^^sup\ and\ insert^ insert^^: foo bar ^^insert^^

            ^^^sup\ and\ insert^^\ sup^ foo bar ^^insert^^

            ^sup\ and\ ^^sup\ insert^^^ ^^insert^^

            ^^insert and ^sup\ insert^^^ ^^insert^^
            ''',
            '''
            <p><ins><sup>I'm insert and sup</sup> I am just insert.</ins></p>
            <p><sup><ins>I'm insert and sup!</ins> I am just sup.</sup></p>
            <p><sup>sup and <ins>sup insert</ins></sup> and <sup>sup</sup></p>
            <p><ins>insert and <sup>sup insert</sup></ins> and <sup>sup</sup></p>
            <p><ins><sup>I'm sup and insert</sup> I am just insert.</ins> <sup>sup</sup></p>
            <p><sup><ins>I'm insert and sup!</ins> I am just sup.</sup> <sup>sup</sup></p>
            <p><sup>sup and <ins>sup insert</ins></sup> and not sup^</p>
            <p><ins>insert and <sup>sup insert</sup></ins> and not sup^</p>
            <p><sup>sup and <ins>sup insert</ins></sup></p>
            <p><ins>insert and <sup>sup insert</sup></ins></p>
            <p><sup>sup <ins>sup insert</ins> sup</sup></p>
            <p><ins><sup>sup and insert</sup> insert</ins>: foo bar <ins>insert</ins></p>
            <p><sup><ins>sup and insert</ins> sup</sup> foo bar <ins>insert</ins></p>
            <p><sup>sup and <ins>sup insert</ins></sup> <ins>insert</ins></p>
            <p><ins>insert and <sup>sup insert</sup></ins> <ins>insert</ins></p>
            ''',
            True
        )


class TestCaretNoSmart(util.MdCase):
    """Test escaping cases for Caret without smart enabled."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {
        "pymdownx.caret": {
            "smart_insert": False
        }
    }

    def test_case_1(self):
        """Test case 1."""

        self.check_markdown(
            R"x^2^ + y^2^ = 4",
            "<p>x<sup>2</sup> + y<sup>2</sup> = 4</p>",
            True
        )

    def test_case_2(self):
        """Test case 2."""

        self.check_markdown(
            R"Text^superscript^",
            "<p>Text<sup>superscript</sup></p>",
            True
        )

    def test_case_3(self):
        """Test case 3."""

        self.check_markdown(
            R"Text^superscript failed^",
            "<p>Text^superscript failed^</p>",
            True
        )

    def test_case_4(self):
        """Test case 4."""

        self.check_markdown(
            R"Text^superscript\ success^",
            "<p>Text<sup>superscript success</sup></p>",
            True
        )

    def test_case_5(self):
        """Test case 5."""

        self.check_markdown(
            R"Test: ^^ Won't insert ^^",
            "<p>Test: ^^ Won't insert ^^</p>",
            True
        )

    def test_case_6(self):
        """Test case 6."""

        self.check_markdown(
            R"Test: ^^Will insert^^",
            "<p>Test: <ins>Will insert</ins></p>",
            True
        )

    def test_case_7(self):
        """Test case 7."""

        self.check_markdown(
            R"Test: \^\^Escaped\^\^",
            "<p>Test: ^^Escaped^^</p>",
            True
        )

    def test_case_8(self):
        """Test case 8."""

        self.check_markdown(
            R"Test: ^^All will ^ be insert^^",
            "<p>Test: <ins>All will ^ be insert</ins></p>",
            True
        )

    def test_case_9(self):
        """Test case 9."""

        self.check_markdown(
            R"Test: ^^All will^\^^ be insert with superscript in middle^^",
            "<p>Test: <ins>All will<sup>^</sup> be insert with superscript in middle</ins></p>",
            True
        )

    def test_case_10(self):
        """Test case 10."""

        self.check_markdown(
            R"Test: ^^All will ^\^^ be insert with superscript in middle^^",
            "<p>Test: <ins>All will <sup>^</sup> be insert with superscript in middle</ins></p>",
            True
        )

    def test_case12(self):
        """Test case 12."""

        self.check_markdown(
            R"^^^a^^b^^c ^ d^^",
            "<p><sup><ins>a</ins>b</sup>^c ^ d^^</p>"
        )

    def test_case13(self):
        """Test case 13."""

        self.check_markdown(
            R"^^^a^a^b^c ^ d^^",
            "<p><sup><sup><sup>a</sup>a</sup>b</sup>c ^ d^^</p>"
        )

    def test_case14(self):
        """Test case 14."""

        self.check_markdown(
            R"^^^ a a^ b^^^",
            "<p>^^^ a a^ b^^^</p>"
        )

    def test_case15(self):
        """Test case 15."""

        self.check_markdown(
            R"^^^aa^ b^^^",
            "<p><ins><sup>aa</sup> b</ins>^</p>"
        )

    def test_case16(self):
        """Test case 16."""

        self.check_markdown(
            R"^^^aaa^^ ^b^ c^",
            "<p>^<ins>aaa</ins> <sup>b</sup> c^</p>"
        )

    def test_case17(self):
        """Test case 17."""

        self.check_markdown(
            R"^^^aaa^^^b^^c c^",
            "<p><sup><ins>aaa</ins></sup>b^^c c^</p>"
        )

    def test_case18(self):
        """Test case 18."""

        self.check_markdown(
            R"^^^aaa^^^^b^^ ^c c^",
            "<p><sup><ins>aaa</ins></sup>^b^^ ^c c^</p>"
        )

    def test_case19(self):
        """Test case 19."""

        self.check_markdown(
            R"^^^a b^ c^^",
            "<p>^<ins>a b^ c</ins></p>"
        )

    def test_case20(self):
        """Test case 20."""

        self.check_markdown(
            "^a ^^b^^",
            '<p>^a <ins>b</ins></p>'
        )

    def test_case21(self):
        """Test case 21."""

        self.check_markdown(
            "^^^a ^b^^",
            '<p>^^^a <sup>b</sup>^</p>'
        )

    def test_complex_cases(self):
        """Test some complex cases."""

        self.check_markdown(
            R'''
            ^^^I'm\ insert\ and\ sup^ I am just insert.^^

            ^^^I'm\ insert\ and\ sup!^^\ I\ am\ just\ sup.^

            ^sup\ and\ ^^sup\ insert^^^ and ^sup^

            ^^insert and ^sup\ insert^^^ and ^sup^

            ^^^I'm\ sup\ and\ insert^ I am just insert.^^ ^sup^

            ^^^I'm\ insert\ and\ sup!^^\ I\ am\ just\ sup.^ ^sup^

            ^sup\ and\ ^^sup\ insert^^^ and not sup^

            ^^insert and ^sup\ insert^^^ and not sup^

            ^sup\ and\ ^^sup\ insert^^^

            ^^insert and ^sup\ insert^^^

            ^sup\ ^^sup\ insert^^\ sup^

            ^^^sup\ and\ insert^ insert^^: foo bar ^^insert^^

            ^^^sup\ and\ insert^^\ sup^ foo bar ^^insert^^

            ^sup\ and\ ^^sup\ insert^^^ ^^insert^^

            ^^insert and ^sup\ insert^^^ ^^insert^^
            ''',
            '''
            <p><ins><sup>I'm insert and sup</sup> I am just insert.</ins></p>
            <p><sup><ins>I'm insert and sup!</ins> I am just sup.</sup></p>
            <p><sup>sup and <ins>sup insert</ins></sup> and <sup>sup</sup></p>
            <p><ins>insert and <sup>sup insert</sup></ins> and <sup>sup</sup></p>
            <p><ins><sup>I'm sup and insert</sup> I am just insert.</ins> <sup>sup</sup></p>
            <p><sup><ins>I'm insert and sup!</ins> I am just sup.</sup> <sup>sup</sup></p>
            <p><sup>sup and <ins>sup insert</ins></sup> and not sup^</p>
            <p><ins>insert and <sup>sup insert</sup></ins> and not sup^</p>
            <p><sup>sup and <ins>sup insert</ins></sup></p>
            <p><ins>insert and <sup>sup insert</sup></ins></p>
            <p><sup>sup <ins>sup insert</ins> sup</sup></p>
            <p><ins><sup>sup and insert</sup> insert</ins>: foo bar <ins>insert</ins></p>
            <p><sup><ins>sup and insert</ins> sup</sup> foo bar <ins>insert</ins></p>
            <p><sup>sup and <ins>sup insert</ins></sup> <ins>insert</ins></p>
            <p><ins>insert and <sup>sup insert</sup></ins> <ins>insert</ins></p>
            ''',
            True
        )


class TestCaretNoSmartNoSup(util.MdCase):
    """Test cases for Caret without smart enabled and no superscript."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {
        "pymdownx.caret": {
            "smart_insert": False,
            "superscript": False
        }
    }

    def test_complex_cases(self):
        """Test some complex cases."""

        self.check_markdown(
            R"""
            Test: ^^ Won't insert ^^

            Test: ^^Will insert^^

            Test: \^\^Escaped\^\^

            Test: ^^All will ^ be insert^^

            Test: ^^All will^^^ not be insert^^

            Test: ^^All will ^^^ be insert^^
            """,
            """
            <p>Test: ^^ Won't insert ^^</p>
            <p>Test: <ins>Will insert</ins></p>
            <p>Test: ^^Escaped^^</p>
            <p>Test: <ins>All will ^ be insert</ins></p>
            <p>Test: <ins>All will</ins>^ not be insert^^</p>
            <p>Test: <ins>All will ^^^ be insert</ins></p>
            """,
            True
        )


class TestCaretNoInsert(util.MdCase):
    """Test cases for Caret without insert."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {
        "pymdownx.caret": {
            "insert": False
        }
    }

    def test_complex_cases(self):
        """Test some complex cases."""

        self.check_markdown(
            R"""
            x^2^ + y^2^ = 4

            Text^superscript^

            Text^superscript failed^

            Text^superscript\ success^

            Test: ^^Won't insert^^
            """,
            """
            <p>x<sup>2</sup> + y<sup>2</sup> = 4</p>
            <p>Text<sup>superscript</sup></p>
            <p>Text^superscript failed^</p>
            <p>Text<sup>superscript success</sup></p>
            <p>Test: ^^Won't insert^^</p>
            """,
            True
        )


class TestCaretNoSup(util.MdCase):
    """Test cases for Caret without superscript."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {
        "pymdownx.caret": {
            "superscript": False
        }
    }

    def test_complex_cases(self):
        """Test some complex cases."""

        self.check_markdown(
            R"""
            Test: ^^ Won't insert ^^

            Test: ^^Will insert^^

            Test: \^\^Escaped\^\^

            Test: ^^This will NOT all be inserted ^^because of the placement of the center carets.^^

            Test: ^^This will all be inserted ^^ because of the placement of the center carets.^^

            Test: ^^This will NOT all be inserted^^ because of the placement of the center caret.^^

            Test: ^^This will all be inserted^ because of the token is less than that of the caret.^^
            """,
            """
            <p>Test: ^^ Won't insert ^^</p>
            <p>Test: <ins>Will insert</ins></p>
            <p>Test: ^^Escaped^^</p>
            <p>Test: ^^This will NOT all be inserted <ins>because of the placement of the center carets.</ins></p>
            <p>Test: <ins>This will all be inserted ^^ because of the placement of the center carets.</ins></p>
            <p>Test: <ins>This will NOT all be inserted</ins> because of the placement of the center caret.^^</p>
            <p>Test: <ins>This will all be inserted^ because of the token is less than that of the caret.</ins></p>
            """,
            True
        )


class TestCaretSpaces(util.MdCase):
    """Test Caret with spaces allowed."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {
        "pymdownx.caret": {
            "no_space": False
        }
    }

    def test_spaces(self):
        """Test allowed spaces."""

        self.check_markdown(
            R"""
            ^^^I'm sup and ins^ I am just ins.^^

            ^^^I'm sup and ins!^^ I am just ins.^

            ^ins and ^^ins sup^^^ and ^ins^

            ^^sup and ^ins sup^^^ and ^ins^

            ^^^I'm ins and sup^ I am just sup.^^ ^ins^

            ^^^I'm sup and ins!^^ I am just ins.^ ^ins^

            ^ins and ^^ins sup^^^ and not ins^

            ^^sup and ^ins sup^^^ and not sup^

            ^ins and ^^ins sup^^^

            ^^sup and ^ins sup^^^

            ^ins ^^ins sup^^ ins^

            ^^^ins and sup^ sup^^: foo bar ^^ins^^

            ^^^ins and sup^^ ins^ foo bar ^^ins^^

            ^ins and ^^ins sup^^^ ^^ins^^

            ^^sup and ^ins sup^^^ ^^ins^^

            ^^sup^ins sup^^^
            """,
            """
            <p><ins><sup>I'm sup and ins</sup> I am just ins.</ins></p>
            <p><sup><ins>I'm sup and ins!</ins> I am just ins.</sup></p>
            <p><sup>ins and <ins>ins sup</ins></sup> and <sup>ins</sup></p>
            <p><ins>sup and <sup>ins sup</sup></ins> and <sup>ins</sup></p>
            <p><ins><sup>I'm ins and sup</sup> I am just sup.</ins> <sup>ins</sup></p>
            <p><sup><ins>I'm sup and ins!</ins> I am just ins.</sup> <sup>ins</sup></p>
            <p><sup>ins and <ins>ins sup</ins></sup> and not ins^</p>
            <p><ins>sup and <sup>ins sup</sup></ins> and not sup^</p>
            <p><sup>ins and <ins>ins sup</ins></sup></p>
            <p><ins>sup and <sup>ins sup</sup></ins></p>
            <p><sup>ins <ins>ins sup</ins> ins</sup></p>
            <p><ins><sup>ins and sup</sup> sup</ins>: foo bar <ins>ins</ins></p>
            <p><sup><ins>ins and sup</ins> ins</sup> foo bar <ins>ins</ins></p>
            <p><sup>ins and <ins>ins sup</ins></sup> <ins>ins</ins></p>
            <p><ins>sup and <sup>ins sup</sup></ins> <ins>ins</ins></p>
            <p><ins>sup<sup>ins sup</sup></ins></p>
            """,
            True
        )


class TestCaretMixed(util.MdCase):
    """Test mixed with emphasis."""

    extension = [
        'pymdownx.caret',
        'pymdownx.betterem'
    ]
    extension_configs = {}

    def test_mixed(self):
        """Test mixed cases."""

        self.check_markdown(
            """
            **a ^b c d^^^ e**

            **a ^b c ^d e**

            ^b **c** d^^^

            ^b **c** ^d

            ***bold and italic^^^insert^^sup^** italic*

            **bold a^^b^ bold**
            """,
            """
            <p><strong>a ^b c d^^^ e</strong></p>
            <p><strong>a ^b c ^d e</strong></p>
            <p>^b <strong>c</strong> d^^^</p>
            <p>^b <strong>c</strong> ^d</p>
            <p><em><strong>bold and italic<sup><ins>insert</ins>sup</sup></strong> italic</em></p>
            <p><strong>bold a^^b^ bold</strong></p>
            """,
            True
        )

    def test_run_before_line_break(self):
        """Test that a line break after a run counts as white space, even when matching inside the run."""

        # As `a***  \nb**` in CommonMark, the run can only close, and nothing before it can open.
        self.check_markdown(
            '*a^^^  \nb^^',
            '<p>*a^^^<br />\nb^^</p>'
        )


class TestNoPunctuationRules(util.MdCase):
    """Test no punctuation rules."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {}

    def test_no_punct(self):
        """Test no punctuation rules."""

        self.check_markdown(
            'a^-3^',
            '<p>a<sup>-3</sup></p>'
        )
        self.check_markdown(
            r'a^\-3^',
            '<p>a<sup>-3</sup></p>'
        )


class TestDefaultPunctuationRulesNoSuperscript(util.MdCase):
    """Test that punctuation rules are used by default without superscript."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {'pymdownx.caret': {'superscript': False}}

    def test_punct(self):
        """Test that punctuation rules are used by default without superscript."""

        self.check_markdown(
            'a^^-3^^',
            '<p>a^^-3^^</p>'
        )


class TestNoPunctuationRulesNoSuperscript(util.MdCase):
    """Test that punctuation rules can be disabled without superscript."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {'pymdownx.caret': {'superscript': False, 'punctuation': False}}

    def test_punct(self):
        """Test that punctuation rules can be disabled without superscript."""

        self.check_markdown(
            'a^^-3^^',
            '<p>a<ins>-3</ins></p>'
        )


class TestNoSpaceCommonMarkOrder(util.MdCase):
    """Test that the "no space" rule is applied while pairing in the same order as CommonMark."""

    extension = ['pymdownx.caret']
    extension_configs = {'pymdownx.caret': {'smart_insert': False}}

    def test_only_single_rejected(self):
        """Test that only the single token span is dropped when its content has white space."""

        self.check_markdown('^^^a b^^^', '<p>^<ins>a b</ins>^</p>')
        self.check_markdown('^^^^a b^^^', '<p>^^<ins>a b</ins>^</p>')

    def test_skip_single_opener(self):
        """Test that a closer skips a single token opener that cannot contain the white space."""

        self.check_markdown('^^a ^b c^^', '<p><ins>a ^b c</ins></p>')

    def test_nearest_opener(self):
        """Test that the nearest opener is used first, as in CommonMark."""

        self.check_markdown('^^^a ^b^^', '<p>^^^a <sup>b</sup>^</p>')

    def test_nested_white_space(self):
        """Test that white space in nested content is not allowed in a single token span."""

        self.check_markdown('^a ^^b^^^', '<p>^a <ins>b</ins>^</p>')
        self.check_markdown('^a^^b c^^^', '<p>^a<ins>b c</ins>^</p>')

    def test_line_break(self):
        """Test that a hard line break is white space."""

        self.check_markdown('^a  \nb^', '<p>^a<br />\nb^</p>')

    def test_escaped_space(self):
        """Test that escaped spaces are allowed."""

        self.check_markdown('^a\\ ^^b^^^', '<p><sup>a <ins>b</ins></sup></p>')


class TestPunctuationRules(util.MdCase):
    """Test punctuation rules."""

    extension = [
        'pymdownx.caret'
    ]
    extension_configs = {'pymdownx.caret': {'punctuation': True}}

    def test_partial_closer_after_escaped_space(self):
        """Test that the rest of a closing run after an escaped space is classified like the whole run."""

        # The run can only close (as `*ab**.*` in CommonMark), so what is left of it cannot open.
        self.check_markdown(r'^a\ ^^.^', '<p><sup>a </sup>^.^</p>')

    def test_punct(self):
        """Test punctuation rules, which apply to escaped punctuation as well."""

        self.check_markdown(
            R"""
            a^-3^

            a^\-3^

            a ^\-3^

            a^3\ b^c
            """,
            """
            <p>a^-3^</p>
            <p>a^-3^</p>
            <p>a <sup>-3</sup></p>
            <p>a<sup>3 b</sup>c</p>
            """,
            True
        )


@pytest.mark.parametrize("space", [" ", "\n", "\u00a0", "\u2003"])
def test_reject_unescaped_whitespace(space):
    """Test that all white spaces are handled."""

    source = f"^a{space}b^"
    assert markdown.markdown(source, extensions=['pymdownx.caret']) == f"<p>{source}</p>"
