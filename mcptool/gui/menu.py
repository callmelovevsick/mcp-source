import sys
import threading
import struct
import socks
import time
import re
import os
import pypresence
from pypresence import PipeClosed
from rich.console import Console
from ezjsonpy import get_config_value
from prompt_toolkit.shortcuts import prompt
from prompt_toolkit.styles import Style
from loguru import logger
from mcptool.gui.banners import MCPToolBanner
from mcptool.commands import CommandLoader
from mcptool.gui.completer.command_completer import CommandCompleter, CommandValidator
from mcptool.gui.completer.command_history import history
from mcptool.gui.language import Msg
from mcptool.auth.login import Authentication
from mcptool.files.save_path import SaveMCPToolPath
from mcptool.utilities.history import HistoryManager
from mcptool.constants import MCPToolConstants, UrlConstants
from mcptool.utilities.termux import TermuxUtilities

console: Console = Console()

custom_style: Style = Style.from_dict({
    '': '#ffffff',
    'prompt': '#e82525 bold',
    'completion-menu': 'bg:#444444 #ffffff',
    'completion-menu.completion': 'bg:#444444 #ffffff',
    'completion-menu.completion.current': 'bg:#000000 #ffffff',
    'input': '#ffffff bg:#000000',
    'validation-toolbar': 'bg:#ff0000 #ffffff',
    'cursor': 'underline #ffffff',
    'scrollbar.arrow': 'bg:#ffffff #000000',
    'scrollbar': 'bg:#888888',
    'scrollbar.background': 'bg:#444444'
})

class MCPToolGUI:
    """Main GUI class for the MCPTool command-line interface."""
    __static_attributes__ = ('active_command', 'authentication', 'command_counter', 'command_list', 'commands')

    def __init__(self, authentication: Authentication) -> None:
        """
        Initialize the MCPTool GUI with an authentication object.
        
        Args:
            authentication: Authentication object for user session.
        """
        if not isinstance(authentication, Authentication):
            logger.debug('MCPToolGUI: Authentication must be of type Authentication.')
            sys.exit(1337)
        if not hasattr(authentication, '_session_signature') or not isinstance(authentication._session_signature, str):
            logger.debug('MCPToolGUI: Authentication signature must be of type str.')
            sys.exit(1338)
        self.authentication = authentication
        self.commands = CommandLoader.load_commands()
        self.command_list = list(self.commands.keys())
        self.active_command = 'In the main menu'
        self.command_counter = 0

    def menu(self) -> None:
        """
        Run the main menu loop, handling user input and command execution.
        """
        os.system('cls' if os.name == 'nt' else 'clear')
        MCPToolBanner.show_mcptool_banner(auth=self.authentication)
        SaveMCPToolPath.save()
        
        if get_config_value('discordPresence') and not TermuxUtilities.is_termux():
            discord_thread = threading.Thread(target=self._update_rich_presence, args=())
            discord_thread.daemon = True
            discord_thread.start()

        while True:
            try:
                user_input = prompt(
                    '\n  [>] ',
                    completer=CommandCompleter(self.command_list),
                    validator=CommandValidator(self.command_list),
                    complete_while_typing=True,
                    style=custom_style,
                    history=history
                )
                user_input = re.sub(r'\s{2,}', ' ', user_input)
                command = user_input.split(' ')[0].lower()
                args = user_input.split(' ')[1:] if len(user_input.split(' ')) > 1 else []

                if command == 'exit':
                    console.print(Msg.get('exit'))
                    break

                if command not in self.commands:
                    console.print(Msg.get('invalidCommand'))
                    continue

                command_obj = self.commands[command]
                result = command_obj.run(args, self.authentication)
                
                if result:
                    HistoryManager.add_to_history(user_input)
                    self.active_command = command_obj.name
                    self.command_counter += 1

            except (KeyboardInterrupt, EOFError, socks.GeneralProxyError, RuntimeError):
                console.print(Msg.get('ctrlC'))
                continue
            except KeyboardInterrupt:
                console.print(Msg.get('exit'))
                break

    def _update_rich_presence(self) -> None:
        """
        Update Discord rich presence with the current application state.
        """
        client = pypresence.Presence(MCPToolConstants.DISCORD_CLIENT_ID)
        start_time = int(time.time())
        
        while True:
            try:
                client.connect()
                logger.info('Connected to the Discord client')
                
                client.update(
                    state=self.active_command,
                    details=f"{Msg.get('discordPresence.title')} (v{MCPToolConstants.VERSION})",
                    start=start_time,
                    large_image='logo',
                    large_text=Msg.get('discordPresence.title').replace('%version%', MCPToolConstants.VERSION),
                    small_image='small_logo',
                    small_text=Msg.get('discordPresence.title'),
                    buttons=[
                        {'label': 'Website', 'url': UrlConstants.MCPTOOL_WEBSITE_URL},
                        {'label': 'Discord', 'url': UrlConstants.DISCORD_INVITE_URL}
                    ]
                )
                time.sleep(1)
                
            except (pypresence.exceptions.DiscordNotFound, struct.error, pypresence.exceptions.ServerError,
                    pypresence.exceptions.ResponseTimeout, BrokenPipeError, PipeClosed):
                logger.error(f"Failed to connect to the Discord client. Error: {sys.exc_info()[1]}. Retrying in 30 seconds...")
                time.sleep(30)
                continue
            except (KeyboardInterrupt, ValueError, RuntimeError, OSError):
                logger.error('Failed to connect to the Discord client. Retrying in 30 seconds...')
                time.sleep(30)
                continue