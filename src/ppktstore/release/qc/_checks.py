import typing

from collections import Counter, defaultdict

from phenopackets.schema.v2.phenopackets_pb2 import Phenopacket
from stairval.notepad import Notepad

from ppktstore.model import PhenopacketStore

from ._api import PhenopacketStoreAuditor, PhenopacketAuditor


class UniqueIdsCheck(PhenopacketStoreAuditor):
    """
    Check that phenopacket id is unique within the entire phenopacket store.
    """

    def make_id(self) -> str:
        return "unique_ids_check"

    def audit(
        self,
        item: PhenopacketStore,
        notepad: Notepad,
    ):
        id_counter = Counter()
        pp_id2cohort = defaultdict(set)

        for cohort in item.cohorts():
            for pp_info in cohort.phenopackets:
                pp_id = pp_info.phenopacket.id
                pp_id2cohort[pp_id].add(cohort.name)
                id_counter[pp_id] += 1

        repeated = {pp_id: count for pp_id, count in id_counter.items() if count > 1}

        for pp_id, count in repeated.items():
            msg = f"`{pp_id}` is present in {count} cohorts: {pp_id2cohort[pp_id]}"
            notepad.add_error(msg)


class NoUnwantedCharactersCheck(PhenopacketAuditor):
    """
    Check that phenopacket elements do not include any unwanted characters (e.g. whitespace).
    """

    @staticmethod
    def no_whitespace(
        whitespaces: typing.Iterable["str"] = ("\t", "\n", "\r\n"),
    ) -> "NoUnwantedCharactersCheck":
        return NoUnwantedCharactersCheck(whitespaces)

    def __init__(
        self,
        unwanted: typing.Iterable[str],
    ):
        self._unwanted = set(unwanted)

    def make_id(self) -> str:
        return "unwanted_characters_check"

    def audit(
        self,
        item: Phenopacket,
        notepad: Notepad,
    ):
        self._check_unwanted_characters(item.id, notepad.add_subsection("id"))
        _, subject_id_pad = notepad.add_subsections("subject", "id")
        self._check_unwanted_characters(item.subject.id, subject_id_pad)

        # Disease name in diseases and variant interpretations
        disease_pad = notepad.add_subsection("disease")
        for i, disease in enumerate(item.diseases):
            _, _, label_pad = disease_pad.add_subsections(f"#{i}", "term", "label")
            self._check_unwanted_characters(disease.term.label, label_pad)

        interpretation_pad = notepad.add_subsection("interpretations")
        for i, interpretation in enumerate(item.interpretations):
            id_pad = interpretation_pad.add_subsection("id")
            self._check_unwanted_characters(interpretation.id, id_pad)
            _, _, label_pad = interpretation_pad.add_subsections(
                "diagnosis", "disease", "label"
            )
            self._check_unwanted_characters(
                interpretation.diagnosis.disease.label, label_pad
            )

        # PubMed title
        _, ers_pad = notepad.add_subsections("meta_data", "external_references")
        for i, er in enumerate(item.meta_data.external_references):
            _, er_pad = ers_pad.add_subsections(f"#{i}", "description")
            self._check_unwanted_characters(er.description, er_pad)

    def _check_unwanted_characters(
        self,
        value: str,
        notepad: Notepad,
    ):
        forbidden = set(char for char in value if char in self._unwanted)
        if forbidden:
            val = ", ".join(forbidden)
            notepad.add_error(f"`{value}` includes forbidden character(s): `{val}`")


class LabelsAreBasicPrintableCharactersCheck(PhenopacketAuditor):
    """
    Check that the labels consist of basic printable characters.

    The checked labels include:
    - `subject | id`
    - `diseases | disease | term | label`
    - `interpretations | id`
    - `interpretations | diagnosis | disease | label`
    - `meta_data | external_references | description`

    The allowed printable characters include:
    - basic ASCII values (those in range [\u0020 - \u007E])
    - basic Greek letters ([\u0391 - \u03A9] or [\u03B1 - \u03C9])
    - latin extended A unicode block
    - latin 1 supplement ([\u00C0 - \u00FF])

    All other unicode characters will be highlighted for rejection.
    """

    def make_id(self) -> str:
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
            _, _, label_pad = interpretation_pad.add_subsections(
                "diagnosis", "disease", "label"
            )
            self._check_label(
                interpretation.diagnosis.disease.label, label_pad
            )

        # PubMed title
        _, ers_pad = notepad.add_subsections("meta_data", "external_references")
        for i, er in enumerate(item.meta_data.external_references):
            _, er_pad = ers_pad.add_subsections(f"#{i}", "description")
            self._check_label(er.description, er_pad)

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
                forbidden.add(char)

        if forbidden:
            val = ", ".join(forbidden)
            character = "character" if len(forbidden) == 1 else "characters"
            notepad.add_error(f"`{value}` includes forbidden {character}: `{val}`")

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


class DefaultPhenopacketStoreAuditor(PhenopacketStoreAuditor):
    def __init__(
        self,
        store_checks: typing.Iterable[PhenopacketStoreAuditor],
        phenopacket_checks: typing.Iterable[PhenopacketAuditor],
    ):
        self._store_checks = tuple(store_checks)
        self._pp_checks = tuple(phenopacket_checks)
        self._id = (
            "[" + ", ".join(check.make_id() for check in self._store_checks) + "]"
        )

    def audit(
        self,
        item: PhenopacketStore,
        notepad: Notepad,
    ):
        # First audit the phenopackets individually ...
        for cohort in item.cohorts():
            cohort_pad = notepad.add_subsection(cohort.name)
            for pp_info in cohort.phenopackets:
                pp_pad = cohort_pad.add_subsection(pp_info.path)
                pp = pp_info.phenopacket
                for check in self._pp_checks:
                    check.audit(
                        item=pp,
                        notepad=pp_pad,
                    )

        # ... and then the store as a whole.
        for check in self._store_checks:
            sub_notepad = notepad.add_subsection(check.make_id())
            check.audit(
                item=item,
                notepad=sub_notepad,
            )

    def make_id(self) -> str:
        return self._id
