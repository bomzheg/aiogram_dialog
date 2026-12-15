from abc import abstractmethod
from typing import Protocol


class StackIdGenerator(Protocol):
    """
    Generates ids for new stacks and intents (dialog contexts).

    Ids must be unique among the stacks/intents existing in one chat
    at the same time, otherwise one context overwrites another.
    Intent id is a part of callback data of each inline button,
    so keep ids short: telegram limits callback data with 64 bytes.
    """

    @abstractmethod
    async def new_stack_id(self) -> str:
        raise NotImplementedError

    @abstractmethod
    async def new_intent_id(self) -> str:
        raise NotImplementedError
