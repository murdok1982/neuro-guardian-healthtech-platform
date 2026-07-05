from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

TCommand = TypeVar("TCommand")
TResult = TypeVar("TResult")


@dataclass
class Command(ABC):
    pass


class CommandHandler(ABC, Generic[TCommand, TResult]):

    @abstractmethod
    def handle(self, command: TCommand) -> TResult: ...
