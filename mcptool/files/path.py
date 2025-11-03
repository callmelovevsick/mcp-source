import os
from loguru import logger

class MCPToolPath:
    @staticmethod
    def get_mcptool_installed_path() -> str:
        """
        Get the path of the MCPTool before installation.

        :return: The path of the MCPTool before installation.
        """
        folder_name = "MCPTool"
        if os.name == "nt":
            return os.path.abspath(os.path.join(os.getenv("APPDATA"), folder_name))
        else:
            return os.path.abspath(os.path.join(os.getenv("HOME"), ".config", folder_name))

    @staticmethod
    def get_mcptool_data_path() -> str:
        """
        Get the path of the MCPTool files.

        :return: The path of the MCPTool files.
        """
        folder_name = "MCPToolData"
        if os.name == "nt":
            path = os.path.abspath(os.path.join(os.getenv("APPDATA"), folder_name))
        else:
            path = os.path.abspath(os.path.join(os.getenv("HOME"), ".config", folder_name))
        if not os.path.exists(path):
            logger.info(f"Creating MCPTool files folder at {path}")
            os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def get_mcptool_path() -> str:
        """
        Get the path of the MCPTool.

        :return str: The path of the MCPTool.
        """
        return os.getcwd()