import io

import pytest

from phenopackets.schema.v2.phenopackets_pb2 import Phenopacket
from stairval.notepad import create_notepad
from ._checks import LabelsArePrintableAsciiCheck


class TestOnlyWhitelistedCharactersCheck:
    @pytest.fixture(scope="class")
    def checker(self) -> LabelsArePrintableAsciiCheck:
        return LabelsArePrintableAsciiCheck()

    @pytest.mark.parametrize(
        "val, expected",
        [
            ("!123abcABC~", "No errors or warnings were found"),
            ("abc", "No errors or warnings were found"),
            (" abc", "` abc` includes forbidden character(s): ` `"),
            ("\x7Fabc", "`\x7Fabc` includes forbidden character(s): `\x7F`"),
        ]
    )
    def test_phenopacket(
        self,
        checker: LabelsArePrintableAsciiCheck,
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
        
