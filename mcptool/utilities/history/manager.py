import os
from typing import Optional
from loguru import logger
from rich.console import Console
from ezjsonpy import get_config_value
from mcptool.gui.language import Msg
from mcptool.files.path import MCPToolPath
from mcptool.constants import MCPToolConstants

console: Console = Console()

class HistoryManager:
    __firstlineno__ = 15
    COMMANDS_TO_IGNORE: list = [
        'history',
        'help',
        'exit',
        'settings',
        'clear',
        'cls'
    ]

    @staticmethod
    def get_history(limit: Optional[int] = None):
        """
        Get the last N commands from the history file.
        :param limit: Optional[int] - Number of commands to retrieve.
        :return: list[str] - List of commands.
        """
        history_path = os.path.join(MCPToolPath.get_mcptool_data_path(), "history.txt")
        try:
            with open(history_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            if not lines or len(lines) == 0:
                console.print(Msg.get("commands.history.messages.historyEmpty"))
                return []
            if limit:
                lines = lines[-limit:]
            return [line.strip() for line in lines]
        except FileNotFoundError:
            console.print(Msg.get("commands.history.messages.historyEmpty"))
            return []
        except Exception as e:
            logger.error(f"Error while reading history file: {e}")
            return []

    @staticmethod
    def get_10_last_commands():
        """
        Get the last 10 commands from the history file.
        :return: list[str] - List of last 10 commands.
        """
        return HistoryManager.get_history(10)

    @staticmethod
    def add_to_history(command: str):
        """
        Add a command to the history file.
        :param command: str - Command to add.
        """
        if command.split(' ')[0] in HistoryManager.COMMANDS_TO_IGNORE:
            return
        history_path = os.path.join(MCPToolPath.get_mcptool_data_path(), "history.txt")
        try:
            with open(history_path, "a", encoding="utf-8") as f:
                f.write(command.strip() + "\n")
        except Exception as e:
            logger.error(f"Error while writing to history file: {e}")

    __static_attributes__ = ()