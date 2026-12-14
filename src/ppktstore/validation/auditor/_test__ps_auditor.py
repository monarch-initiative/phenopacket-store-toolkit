import io

import pytest
from phenopackets.schema.v2.phenopackets_pb2 import Phenopacket
from stairval.notepad import create_notepad

from ._ps_auditor import LabelsAreBasicPrintableCharactersAuditor


class TestLabelsAreBasicPrintableCharactersAuditor:
    @pytest.fixture(scope="class")
    def checker(self) -> LabelsAreBasicPrintableCharactersAuditor:
        return LabelsAreBasicPrintableCharactersAuditor()

    @pytest.mark.parametrize(
        "val, expected",
        [
            ("!123abcABC~_-^'`", "No errors or warnings were found"),
            ("abc", "No errors or warnings were found"),
            ("abc", "No errors or warnings were found"),
            (" abc", "No errors or warnings were found"),
            ("\x7fabc", "`\x7fabc` includes forbidden character: '\x7f' (U+007F)"),
        ],
    )
    def test_phenopacket(
        self,
        checker: LabelsAreBasicPrintableCharactersAuditor,
        val: str,
        expected: str,
    ):
        notepad = create_notepad("top")
        pp = Phenopacket()
        pp.id = val

        checker.audit(pp, notepad)

        buf = io.StringIO()
        notepad.summarize(file=buf)
        msg = buf.getvalue()
        assert expected in msg

    @pytest.mark.parametrize(
        "val, expected",
        [
            ("α", True),
            ("Α", True),
            ("ς", True),  # sigma final form
            ("Ω", True),
            ("ω", True),
        ],
    )
    def test__is_basic_greek(
        self,
        val: str,
        expected: bool,
    ):
        u_code_point = ord(val)
        assert LabelsAreBasicPrintableCharactersAuditor._is_basic_greek(u_code_point) == expected

    @pytest.mark.parametrize(
        "val, expected",
        [
            ("Ä", True),
            ("ä", True),
            ("Ö", True),
            ("ö", True),
            ("Ü", True),
            ("ü", True),
            ("ß", True),
        ],
    )
    def test__is_latin1_supplement(
        self,
        val: str,
        expected: bool,
    ):
        u_code_point = ord(val)
        assert LabelsAreBasicPrintableCharactersAuditor._is_latin1_supplement(u_code_point) == expected
