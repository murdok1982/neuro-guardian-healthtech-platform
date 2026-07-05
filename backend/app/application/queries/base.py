from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

TQuery = TypeVar("TQuery")
TResult = TypeVar("TResult")


@dataclass
class Query(ABC):
    pass


class QueryHandler(ABC, Generic[TQuery, TResult]):

    @abstractmethod
    def handle(self, query: TQuery) -> TResult: ...
