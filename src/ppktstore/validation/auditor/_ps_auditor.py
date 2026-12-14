from phenopackets.schema.v2 import Phenopacket
from phenosentry.auditor import PhenopacketAuditor
from stairval.notepad import Notepad


class LabelsAreBasicPrintableCharactersAuditor(PhenopacketAuditor):
    """
    Check that the labels consist of basic printable characters.

    The checked labels include:
    - `subject | id`
    - `diseases | disease | term | label`
    - `interpretations | id`
    - `interpretations | diagnosis | disease | label`

    The allowed printable characters include:
    - basic ASCII values (those in range [\u0020 - \u007e])
    - basic Greek letters ([\u0391 - \u03a9] or [\u03b1 - \u03c9])
    - latin extended A unicode block
    - latin 1 supplement ([\u00c0 - \u00ff])

    All other unicode characters will be highlighted for rejection.
    """

    def id(self) -> str:
        return "whitelisted_characters_check"

    def audit(
        self,
        item: Phenopacket,
        notepad: Notepad,
    ):
        self._check_label(item.id, notepad.add_subsection("id"))
        _, subject_id_pad = notepad.add_subsections("subject", "id")
        self._check_label(item.subject.id, subject_id_pad)

        # Disease name in diseases and variant interpretations
        disease_pad = notepad.add_subsection("disease")
        for i, disease in enumerate(item.diseases):
            _, _, label_pad = disease_pad.add_subsections(f"#{i}", "term", "label")
            self._check_label(disease.term.label, label_pad)

        interpretation_pad = notepad.add_subsection("interpretations")
        for i, interpretation in enumerate(item.interpretations):
            id_pad = interpretation_pad.add_subsection("id")
            self._check_label(interpretation.id, id_pad)
            _, _, label_pad = interpretation_pad.add_subsections("diagnosis", "disease", "label")
            self._check_label(interpretation.diagnosis.disease.label, label_pad)

    def _check_label(
        self,
        value: str,
        notepad: Notepad,
    ):
        forbidden = set()
        for char in value:
            u_code_point = ord(char)
            if not (
                self._is_basic_ascii(u_code_point)
                or self._is_basic_greek(u_code_point)
                or self._is_latin_extended_a(u_code_point)
                or self._is_latin1_supplement(u_code_point)
            ):
                forbidden.add(f"'{char}' (U+{u_code_point:04X})")

        if forbidden:
            val = ", ".join(forbidden)
            character = "character" if len(forbidden) == 1 else "characters"
            notepad.add_error(f"`{value}` includes forbidden {character}: {val}")

    @staticmethod
    def _is_basic_ascii(u_code_point: int) -> bool:
        # return 0x20 <= u_code_point <= 0x2E or 0x30 <= u_code_point <= 0x7E
        return 0x20 <= u_code_point <= 0x7E

    @staticmethod
    def _is_basic_greek(u_code_point: int) -> bool:
        return 0x0391 <= u_code_point <= 0x03A9 or 0x03B1 <= u_code_point <= 0x03C9

    @staticmethod
    def _is_latin_extended_a(u_code_point: int) -> bool:
        return 0x0100 <= u_code_point <= 0x0148 or 0x014A <= u_code_point <= 0x017F

    @staticmethod
    def _is_latin1_supplement(u_code_point: int) -> bool:
        return 0x00C0 <= u_code_point <= 0x00FF
