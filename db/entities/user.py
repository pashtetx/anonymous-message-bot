from .base import BaseEntity
from typing import List

class UserEntity(BaseEntity):

    fields: List[str] = ["username", "first_name", "last_name", "telegram_id"]

    def __init__(
        self, 
        username: str, 
        first_name: str, 
        last_name: str,
        telegram_id: int,
        _id: str = None,
    ):
        self._id = _id
        self.username = username
        self.first_name = first_name
        self.last_name = last_name
        self.telegram_id = telegram_id

    def is_need_to_update(self, username: str, first_name: str, last_name: str) -> bool:
        if username != self.username: return True
        if first_name != self.first_name: return True
        if last_name != self.last_name: return True

    @property
    def display_name(self) -> str:
        name = str()
        if self.username:
            name = "@{}".format(self.username)
        if self.first_name:
            name = "{}".format(self.first_name)
            if self.last_name:
                name += " {}".format(self.last_name)
        return name