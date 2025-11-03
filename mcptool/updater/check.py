import requests
from loguru import logger
from mcptool.constants import UrlConstants, MCPToolConstants
from mcptool.utilities.url import URLFixer

class UpdaterCheck:
    @staticmethod
    def update_available() -> bool:
        """
        Check if a new version is available
        :return: bool
        """
        try:
            response = requests.get(URLFixer.fix_double_slash(UrlConstants.MCPTOOL_VERSION_URL))
            if response.status_code != 200:
                return False
            version = response.json()['version']
            if version != MCPToolConstants.VERSION:
                return True
            return False
        except Exception as e:
            logger.error(f"Error checking for updates: {e}")
            return False