import os
import subprocess
import json
from typing import Optional
from rich.console import Console
from ezjsonpy import load_configuration, remove_configuration
from mcptool.commands.base import BaseCommand
from mcptool.commands.validator import Validator
from mcptool.files.local_files import MCPToolPath
from mcptool.gui.language import Msg

console: Console = Console()

class SettingsCommand(BaseCommand):
    def __init__(self):
        super().__init__(name="settings")

    def custom_validate_arguments(self, user_arguments):
        '''
Custom validation method to validate the settings command arguments.
:param user_arguments: list: The arguments to validate
:return: bool: True if the arguments are valid, False otherwise
'''
        if os.name != 'nt':
            console.print(Msg.get('errors.windowsOnly'))
            return False
        return True

    def run(self, arguments, authentication):
        '''
Run the seeker command.

:param list arguments: The arguments to run the command
:param Authentication authentication: Auth object
:return bool: True if the command was executed successfully, False otherwise
'''
        if not self.validate_arguments(arguments):
            return False
        settings_path = os.path.join(MCPToolPath.get_mcptool_data_path(), "settings.json")
        default_config = "default"
        try:
            with open(settings_path, 'r') as file:
                old_config = file.read()
            subprocess.run(["notepad", settings_path], shell=True)
            with open(settings_path, 'r') as file:
                new_config = file.read()
            json.loads(new_config)
            remove_configuration(default_config)
            load_configuration(default_config, settings_path)
            console.print(Msg.get(f"commands.{self.name}.messages.settingsUpdated"))
            return True
        except json.JSONDecodeError:
            console.print(Msg.get('errors.invalidNewSettingsFile'))
            with open(settings_path, 'w') as file:
                file.write(old_config)
            return True