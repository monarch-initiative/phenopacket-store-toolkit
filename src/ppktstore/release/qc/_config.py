from ._api import PhenopacketStoreAuditor
from ._checks import DefaultPhenopacketStoreAuditor, UniqueIdsCheck
from ._checks import LabelsArePrintableAsciiCheck


def configure_qc_checker() -> PhenopacketStoreAuditor:
    store_checks = (
        UniqueIdsCheck(),
    )
    phenopacket_checks = (
        LabelsArePrintableAsciiCheck(),
    )
    return DefaultPhenopacketStoreAuditor(
        store_checks=store_checks,
        phenopacket_checks=phenopacket_checks,
    )
