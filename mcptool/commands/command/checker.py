import os
import re
from typing import Optional
from rich.console import Console
from mcptool.gui.language import Msg
from mcptool.commands.base import BaseCommand
from mcptool.utilities.minecraft.get_servers import GetServersData, ServersFound
from mcptool.logs import LogsManager
from mcptool.auth.login import Authentication

console: Console = Console()

class CheckerCommand(BaseCommand):
    def __init__(self):
        super().__init__(name='checker')
        self.file = ''
        self.logs_manager = None

    def custom_validate_arguments(self, user_arguments: list) -> bool:
        self.file = user_arguments[0]
        if not os.path.exists(self.file):
            console.print(Msg.get('errors.invalidFile'))
            return False
        return True

    def run(self, arguments: list, authentication: Authentication) -> bool:
        if not self.validate_arguments(arguments):
            return False
        self.custom_validate_arguments(arguments)
        self.logs_manager = LogsManager()
        servers = GetServersData.load(self.file)
        found = ServersFound.find(servers)
        console.print(f"Servers found: {len(found)}")
        return True