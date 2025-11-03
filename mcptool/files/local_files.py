import subprocess
import zipfile
import shutil
import time
import sys
import os
from dataclasses import dataclass
from typing import Optional, List
import requests
from ezjsonpy import get_config_value
from rich.console import Console
from rich.progress import Progress, BarColumn, TimeRemainingColumn, TaskID
from loguru import logger
from mcptool.files.path import MCPToolPath
from mcptool.constants import MCPToolConstants, UrlConstants

console: Console = Console()

@dataclass
class MCPToolFile:
    name: str
    path: str
    size: Optional[int] = None
DATA_FOLDER = MCPToolPath.get_mcptool_data_path()
class MCPToolFiles:
    def __init__(self):
        self.files = [
            MCPToolFile(name='settings.json', path=os.path.join(DATA_FOLDER, 'settings.json')),
            MCPToolFile(name='languages/en.json', path=os.path.join(DATA_FOLDER, 'languages/en.json')),
            MCPToolFile(name='languages/es.json', path=os.path.join(DATA_FOLDER, 'languages/es.json')),
            MCPToolFile(name='languages/ru.json', path=os.path.join(DATA_FOLDER, 'languages/ru.json')),
            MCPToolFile(name='languages/ur.json', path=os.path.join(DATA_FOLDER, 'languages/ur.json')),
            MCPToolFile(name='languages/fr.json', path=os.path.join(DATA_FOLDER, 'languages/fr.json')),
            MCPToolFile(name='languages/fa.json', path=os.path.join(DATA_FOLDER, 'languages/fa.json')),
            MCPToolFile(name='languages/de.json', path=os.path.join(DATA_FOLDER, 'languages/de.json')),
            MCPToolFile(name='languages/pt.json', path=os.path.join(DATA_FOLDER, 'languages/pt.json')),
            MCPToolFile(name='languages/ja.json', path=os.path.join(DATA_FOLDER, 'languages/ja.json')),
            MCPToolFile(name='scanners/old_qubo.jar', path=os.path.join(DATA_FOLDER, 'scanners/old_qubo.jar')),
            MCPToolFile(name='scanners/qubo.jar', path=os.path.join(DATA_FOLDER, 'scanners/qubo.jar')),
            MCPToolFile(name='scanners/masscan', path=os.path.join(DATA_FOLDER, 'scanners/masscan')),
            MCPToolFile(name='scanners/rustscan', path=os.path.join(DATA_FOLDER, 'scanners/rustscan')),
            MCPToolFile(name='scanners/rustscan.exe', path=os.path.join(DATA_FOLDER, 'scanners/rustscan.exe')),
            MCPToolFile(name='velocity.toml', path=os.path.join(DATA_FOLDER, 'velocity.toml')),
            MCPToolFile(name='mcserver-scrapper.json', path=os.path.join(DATA_FOLDER, 'mcserver-scrapper.json')),
            MCPToolFile(name='config.yml', path=os.path.join(DATA_FOLDER, 'config.yml')),
            MCPToolFile(name='vulnservers', path=os.path.join(DATA_FOLDER, 'vulnservers')),
            MCPToolFile(name='proxies/fakeproxy/plugins/RFakeProxy.jar', path=os.path.join(DATA_FOLDER, 'proxies/fakeproxy/plugins/RFakeProxy.jar')),
            MCPToolFile(name='proxies/velocity/plugins/MCPToolVelocity.jar', path=os.path.join(DATA_FOLDER, 'proxies/velocity/plugins/MCPToolVelocity.jar')),
            MCPToolFile(name='mcptoolbot.json', path=os.path.join(DATA_FOLDER, 'mcptoolbot.json')),
            MCPToolFile(name='mcptoolBot.js', path=os.path.join(DATA_FOLDER, 'mcptoolBot.js')),
            MCPToolFile(name='response.mjs', path=os.path.join(DATA_FOLDER, 'response.mjs')),
            MCPToolFile(name='connect.mjs', path=os.path.join(DATA_FOLDER, 'connect.mjs')),
            MCPToolFile(name='kick.mjs', path=os.path.join(DATA_FOLDER, 'kick.mjs')),
            MCPToolFile(name='botter.mjs', path=os.path.join(DATA_FOLDER, 'botter.mjs')),
            MCPToolFile(name='utils.mjs', path=os.path.join(DATA_FOLDER, 'utils.mjs')),
            MCPToolFile(name='package.json', path=os.path.join(DATA_FOLDER, 'package.json')),
            MCPToolFile(name='icon.ico', path=os.path.join(DATA_FOLDER, 'icon.ico')),
        ]

    def get_files(self) -> List[MCPToolFile]:
        '''
Get the list of MCPTool files.

:return list[MCPToolFile]: The list of MCPTool files.
'''
        return self.files

    def get_mcptool_file_list(self) -> List[str]:
        '''
Get the list of MCPTool files.

:return list[str]: The list of MCPTool files.
'''
        return [
            'settings.json',
            'languages/en.json',
            'languages/es.json',
            'languages/ru.json',
            'languages/ur.json',
            'languages/fr.json',
            'languages/fa.json',
            'languages/de.json',
            'languages/pt.json',
            'languages/ja.json',
            'scanners/old_qubo.jar',
            'scanners/qubo.jar',
            'scanners/masscan',
            'scanners/rustscan',
            'scanners/rustscan.exe',
            'velocity.toml',
            'mcserver-scrapper.json',
            'config.yml',
            'vulnservers',
            'proxies/fakeproxy/plugins/RFakeProxy.jar',
            'proxies/velocity/plugins/MCPToolVelocity.jar',
            'mcptoolbot.json',
            'mcptoolBot.js',
            'response.mjs',
            'connect.mjs',
            'kick.mjs',
            'botter.mjs',
            'utils.mjs',
            'package.json',
            'icon.ico'
        ]

class LocalFilesChecker:
    def __init__(self):
        self.files = MCPToolFiles().get_files()

    def check(self, skip_nodejs: bool) -> bool:
        '''
Check if the local files are present.

:return bool: True if the local files are present, False otherwise.
'''
        missing_files = []
        for file in self.files:
            if not os.path.exists(file.path):
                missing_files.append(file.name)
        if missing_files:
            logger.error(f"Missing files: {missing_files}")
            return False
        if not skip_nodejs:
            nodejs_path = shutil.which("node")
            if nodejs_path is None:
                logger.error("Node.js is not installed or not found in PATH.")
                return False
        return True

    def restore(self):
        '''Restore the local files '''
        for file in self.files:
            if not os.path.exists(file.path):
                url = UrlConstants.MCPTOOL_FILES_URL + file.name
                try:
                    response = requests.get(url, stream=True)
                    response.raise_for_status()
                    os.makedirs(os.path.dirname(file.path), exist_ok=True)
                    with open(file.path, "wb") as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    logger.info(f"Restored {file.name}")
                except Exception as e:
                    logger.error(f"Failed to restore {file.name}: {e}")

    def create_settings_file(self):
        '''
Create the settings file when the actual file is invalid.
'''
        settings_path = os.path.join(DATA_FOLDER, 'settings.json')
        default_settings = {
            "language": "en",
            "theme": "dark",
            "auto_update": True
        }
        os.makedirs(os.path.dirname(settings_path), exist_ok=True)
        with open(settings_path, "w") as f:
            import json
            json.dump(default_settings, f, indent=4)
        logger.info("Created default settings.json")

    def _extract_zip(self, file: str):
        '''Extract the zip file '''
        if not zipfile.is_zipfile(file):
            logger.error(f"{file} is not a valid zip file.")
            return
        with zipfile.ZipFile(file, 'r') as zip_ref:
            zip_ref.extractall(DATA_FOLDER)
        logger.info(f"Extracted {file} to {DATA_FOLDER}")