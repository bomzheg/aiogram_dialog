from aiogram_dialog.api.entities.stack import new_id
from aiogram_dialog.api.protocols import StackIdGenerator


class DefaultStackIdGenerator(StackIdGenerator):
    async def new_stack_id(self) -> str:
        return new_id()

    async def new_intent_id(self) -> str:
        return new_id()
