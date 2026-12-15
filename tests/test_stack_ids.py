import asyncio
from unittest.mock import patch

import pytest
from aiogram import Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from aiogram_dialog import (
    Dialog,
    DialogManager,
    StartMode,
    Window,
    setup_dialogs,
)
from aiogram_dialog.api.entities.stack import new_id
from aiogram_dialog.api.protocols import StackIdGenerator
from aiogram_dialog.test_tools import BotClient, MockMessageManager
from aiogram_dialog.test_tools.keyboard import InlineButtonTextLocator
from aiogram_dialog.test_tools.memory_storage import JsonMemoryStorage
from aiogram_dialog.widgets.kbd import Cancel, Start
from aiogram_dialog.widgets.text import Const


def test_ids_unique_within_same_second():
    with patch("time.time", return_value=1_700_000_000.5):
        ids = [new_id() for _ in range(10_000)]
    assert len(set(ids)) == len(ids)


def test_id_length():
    with patch("time.time", return_value=1_799_999_999.5):
        ids = [new_id() for _ in range(10_000)]
    assert max(len(id_) for id_ in ids) <= 7


class CountingIdGenerator(StackIdGenerator):
    def __init__(self):
        self.stacks = 0
        self.intents = 0

    async def new_stack_id(self) -> str:
        self.stacks += 1
        return f"s{self.stacks}"

    async def new_intent_id(self) -> str:
        self.intents += 1
        return f"i{self.intents}"


class MainSG(StatesGroup):
    start = State()


class SubSG(StatesGroup):
    start = State()


async def start(message: Message, dialog_manager: DialogManager):
    await dialog_manager.start(MainSG.start, mode=StartMode.RESET_STACK)


async def start_new_stack(
        message: Message, dialog_manager: DialogManager,
):
    await dialog_manager.start(MainSG.start, mode=StartMode.NEW_STACK)


async def wait_background_tasks():
    # background manager schedules its task via `loop.call_soon`
    await asyncio.sleep(0)
    current = asyncio.current_task()
    await asyncio.gather(*(
        task for task in asyncio.all_tasks() if task is not current
    ))


@pytest.mark.asyncio
async def test_custom_generator():
    generator = CountingIdGenerator()
    message_manager = MockMessageManager()
    dp = Dispatcher(storage=JsonMemoryStorage())
    dp.message.register(start, CommandStart())
    dp.message.register(start_new_stack, Command("new"))
    dp.include_router(Dialog(
        Window(
            Const("Main"),
            Start(Const("Sub"), id="sub", state=SubSG.start),
            state=MainSG.start,
        ),
    ))
    dp.include_router(Dialog(
        Window(Const("Sub"), Cancel(), state=SubSG.start),
    ))
    setup_dialogs(
        dp,
        message_manager=message_manager,
        stack_id_generator=generator,
    )
    client = BotClient(dp)

    await client.send("/start")
    main_message = message_manager.one_message()
    button = main_message.reply_markup.inline_keyboard[0][0]
    assert button.callback_data.startswith("i1")

    message_manager.reset_history()
    callback_id = await client.click(
        main_message, InlineButtonTextLocator("Sub"),
    )
    message_manager.assert_answered(callback_id)
    sub_message = message_manager.one_message()
    button = sub_message.reply_markup.inline_keyboard[0][0]
    assert button.callback_data.startswith("i2")

    message_manager.reset_history()
    callback_id = await client.click(
        sub_message, InlineButtonTextLocator("Cancel"),
    )
    message_manager.assert_answered(callback_id)
    assert message_manager.one_message().text == "Main"
    assert generator.intents == 2
    assert generator.stacks == 0

    message_manager.reset_history()
    await client.send("/new")
    await wait_background_tasks()
    new_message = message_manager.last_message()
    assert new_message.text == "Main"
    button = new_message.reply_markup.inline_keyboard[0][0]
    assert button.callback_data.startswith("i3")
    assert generator.stacks == 1
