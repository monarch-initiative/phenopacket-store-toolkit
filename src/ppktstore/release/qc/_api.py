import abc
import typing

from phenopackets.schema.v2.phenopackets_pb2 import Phenopacket

from ppktstore.model import PhenopacketStore
from stairval import Auditor

T = typing.TypeVar("T")
"""
Any `T`
"""


class PhenopacketStoreAuditorMixin(
    typing.Generic[T], Auditor[T], metaclass=abc.ABCMeta
):
    @abc.abstractmethod
    def make_id(self) -> str:
        """
        Get a `str` with the auditor id.
        """
        pass


class PhenopacketStoreAuditor(
    PhenopacketStoreAuditorMixin[PhenopacketStore], metaclass=abc.ABCMeta
):
    pass


class PhenopacketAuditor(
    PhenopacketStoreAuditorMixin[Phenopacket], metaclass=abc.ABCMeta
):
    pass
