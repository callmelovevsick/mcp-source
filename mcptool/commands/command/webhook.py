from typing import Optional
from rich.console import Console
from mcptool.commands.base import BaseCommand
from mcptool.commands.validator import Validator
from mcptool.auth import Authentication
from mcptool.gui.language import Msg
from mcptool.utilities.webhook import WebhookUtils

console: Console = Console()

class WebhookCommand(BaseCommand):
    def __init__(self):
        super().__init__(name="webhook")
        self.subcommand: str = ""

    def custom_validate_arguments(self, user_arguments: list) -> bool:
        if len(user_arguments) < 1:
            console.print(Msg.get("errors.invalidArguments"))
            return False
        self.subcommand = user_arguments[0]
        if not Validator.is_valid_customport_option(str(self.subcommand)):
            console.print(
                Msg.get(f"commands.{self.name}.messages.invalidOption")
            )
            return False
        return True

    def run(self, arguments: list, _: Authentication) -> bool:
        if not self.validate_arguments(arguments):
            return False
        if self.subcommand == "add":
            WebhookUtils.add_webhook()
        elif self.subcommand == "remove":
            WebhookUtils.remove_webhook()
        elif self.subcommand == "list":
            WebhookUtils.list_webhooks()
        return True