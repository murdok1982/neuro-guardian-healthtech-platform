from typing import Any, Dict, Type

from app.application.commands.base import Command, CommandHandler
from app.application.queries.base import Query, QueryHandler


class CommandBus:

    def __init__(self) -> None:
        self._handlers: Dict[Type[Command], CommandHandler] = {}

    def register(self, command_type: Type[Command], handler: CommandHandler) -> None:
        self._handlers[command_type] = handler

    def dispatch(self, command: Command) -> Any:
        handler = self._handlers.get(type(command))
        if handler is None:
            raise ValueError(f"No hay handler registrado para {type(command).__name__}")
        return handler.handle(command)


class QueryBus:

    def __init__(self) -> None:
        self._handlers: Dict[Type[Query], QueryHandler] = {}

    def register(self, query_type: Type[Query], handler: QueryHandler) -> None:
        self._handlers[query_type] = handler

    def ask(self, query: Query) -> Any:
        handler = self._handlers.get(type(query))
        if handler is None:
            raise ValueError(f"No hay handler registrado para {type(query).__name__}")
        return handler.handle(query)
