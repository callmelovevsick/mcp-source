from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.validation import Validator, ValidationError

class CommandCompleter(Completer):
    def __init__(self, commands_list: list) -> None:
        self.commands = commands_list

    def get_completions(self, document, complete_event):
        _var_var_0 = document.text.strip()
        _var_var_1 = _var_var_0.split()
        if len(_var_var_1) == 1 and not document.text.endswith(' '):
            _var_var_2 = _var_var_1[0].lower()
            _var_var_4 = [cmd for cmd in self.commands if cmd.startswith(_var_var_2)]
            for _var_var_5 in _var_var_4:
                yield Completion(_var_var_5, start_position=-len(_var_var_2))

    __static_attributes__ = ()

class CommandValidator(Validator):
    def __init__(self, commands_list: list) -> None:
        self.commands = commands_list

    def validate(self, document):
        _var_var_0 = document.text.strip()
        _var_var_1 = _var_var_0.split()
        if len(_var_var_1) > 0:
            _var_var_3 = _var_var_1[0].lower()
            if _var_var_3 not in self.commands:
                raise ValidationError(message=f"Command \"{_var_var_3}\" is not valid.", cursor_position=len(_var_var_3))

    __static_attributes__ = ()