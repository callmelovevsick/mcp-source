from typing import Union
from loguru import logger
from ezjsonpy import translate_message
from mcptool.constants import MCPToolConstants

class Messages:
    @staticmethod
    def get(key: str) -> str:
        _var_var_0 = translate_message(key)
        if _var_var_0 is None or _var_var_0 == 'None':
            logger.error(f"Key {key} does not exist in the language file")
            return f"Key does not exist in the language file ({key})"
        if '%prefix%' in _var_var_0:
            _var_var_0 = _var_var_0.replace('%prefix%', MCPToolConstants.PREFIX)
        if '%spaces%' in _var_var_0:
            _var_var_0 = _var_var_0.replace('%spaces%', '  ')
        return _var_var_0

    __static_attributes__ = ()