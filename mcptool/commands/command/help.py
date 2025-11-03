from rich.console import Console
from rich.table import Table
from rich.padding import Padding
from ezjsonpy import translate_message
from mcptool.commands.base import BaseCommand
from mcptool.auth import Authentication

console: Console = Console()

class HelpCommand(BaseCommand):
    def __init__(self):
        super().__init__(name="help")

    def run(self, arguments, authentication):
        '''
Run the help command.

:param list arguments: The arguments to run the command
:param Authentication authentication: Auth object
:return bool: True if the command was executed successfully, False otherwise
'''
        commands_list = []
        for command in translate_message('commands'):
            if command != 'help':
                commands_list.append({
                    'name': command,
                    'args': ' '.join(translate_message(f'commands.{command}.args')),
                    'description': translate_message(f'commands.{command}.description')
                })

        table = Table(show_header=True, header_style='bright_red')
        table.add_column(translate_message('commands.help.table.commandName'), style='green1', width=20)
        table.add_column(translate_message('commands.help.table.args'), style='grey54', width=20)
        table.add_column(translate_message('commands.help.table.description'), style='bright_white', width=60)

        for command in commands_list:
            table.add_row(command['name'], command['args'], command['description'])

        console.print('')
        console.print(Padding(table, (0, 0, 0, 2)))
        return True