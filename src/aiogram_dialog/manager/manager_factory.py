from aiogram import Router

from aiogram_dialog.api.entities import ChatEvent
from aiogram_dialog.api.internal import DataGetter, DialogManagerFactory
from aiogram_dialog.api.protocols import (
    DialogManager,
    DialogRegistryProtocol,
    MediaIdStorageProtocol,
    MessageManagerProtocol,
    StackIdGenerator,
)
from .manager import ManagerImpl


class DefaultManagerFactory(DialogManagerFactory):
    def __init__(
            self,
            message_manager: MessageManagerProtocol,
            media_id_storage: MediaIdStorageProtocol,
            getter: DataGetter | None,
            stack_id_generator: StackIdGenerator | None = None,
    ) -> None:
        self.message_manager = message_manager
        self.media_id_storage = media_id_storage
        self.getter = getter
        self.stack_id_generator = stack_id_generator

    def __call__(
            self, event: ChatEvent, data: dict,
            registry: DialogRegistryProtocol,
            router: Router,
    ) -> DialogManager:
        return ManagerImpl(
            event=event,
            data=data,
            message_manager=self.message_manager,
            media_id_storage=self.media_id_storage,
            registry=registry,
            router=router,
            getter=self.getter,
            stack_id_generator=self.stack_id_generator,
        )
