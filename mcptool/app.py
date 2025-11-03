import subprocess
import threading
import time
import sys
import os
from typing import Union
from loguru import logger
from rich.console import Console
from ezjsonpy import load_language, load_configuration, get_config_value, set_language
from mcptool.api.settings import APISettings
from mcptool.files import LocalFilesChecker, MCPToolPath
from mcptool.gui import MCPToolGUI
from mcptool.auth import Authentication
from mcptool.constants import MCPToolConstants
from mcptool.gui.banners import MCPToolBanner
from mcptool.files import WindowsInstaller
from mcptool.utilities.input import Input
from mcptool.updater import UpdaterCheck
from mcptool.api.api import MCPToolInternalAPI
from mcptool.utilities.tcp.port_checker import PortChecker
from mcptool.security.manager import SecurityManager

console = Console()
logger.add(sys.stdout, colorize=True, format='<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>')
logger.remove()
logger.add(os.path.join(MCPToolPath.get_mcptool_data_path(), 'logs.log'), level='DEBUG', format='[{time} {level} - {file}, {line}] ⮞ <level>{message}</level>', rotation='30 MB')
APISettings()

class MCPTool:
    def __init__(self):
        self.skip_nodejs = False
        self.skip_installer = False
        
        if '--update' in sys.argv[1:]:
            WindowsInstaller().update()
            sys.exit(0)
            
        if '--skip-nodejs' in sys.argv:
            self.skip_nodejs = True
            
        if '--skip-installer' in sys.argv:
            self.skip_installer = True
            
        if not self._files_check():
            logger.error('Local files not found after restore')
            return
            
        self._load()
        
        if not self.skip_installer:
            self._installer()
            
        self._update_check()
        SecurityManager()
        self.auth = Authentication()
        
        if not self.auth.login():
            console.print('\n\n[red1]Exiting MCPTool...')
            time.sleep(2)
            sys.exit(0)
            
        try:
            self.run()
        except KeyboardInterrupt:
            console.print('\n\n[red1]Exiting MCPTool...')
            time.sleep(2)
            sys.exit(0)

    def _files_check(self):
        """Check if the MCPTool files are present

        :return bool: True if the files are present, False otherwise
        """
        checker = LocalFilesChecker()
        if not checker.check(skip_nodejs=self.skip_nodejs):
            checker.restore()
            return checker.check(skip_nodejs=self.skip_nodejs)
        return True

    @staticmethod
    def _update_check():
        """Check if an update is available"""
        if not UpdaterCheck.update_available():
            return
            
        if os.name == 'nt':
            logger.info('An update is available')
            WindowsInstaller().update()
        else:
            console.print(f"{MCPToolConstants.INFO_PREFIX} [bright white]An update is available. Go to the MCPTool website to download it. (Linux update not implemented yet)")
            time.sleep(5)
            sys.exit(0)

    def _load(self):
        """Load MCPTool settings and language"""
        try:
            load_configuration(config_name='default', config_path=os.path.join(MCPToolPath.get_mcptool_data_path(), 'settings.json'))
            
            for lang in MCPToolConstants.LANGUAGES:
                if not os.path.exists(os.path.join(MCPToolPath.get_mcptool_data_path(), 'languages', f'{lang}.json')):
                    logger.warning(f'{lang}.json not found')
                    sys.exit(1)
                load_language(os.path.join(MCPToolPath.get_mcptool_data_path(), 'languages', f'{lang}.json'))
                
            language = str(get_config_value('language'))
            if language == 'language':
                set_language('en')
            else:
                set_language(language)
                
        except ValueError:
            logger.error('Error loading the settings file. (Invalid JSON format)')
            logger.info('Creating a new settings file')
            LocalFilesChecker().create_settings_file()
            self._load()

    @staticmethod
    def _installer():
        """Run MCPTool installer"""
        if os.path.exists(MCPToolPath.get_mcptool_installed_path()) or os.path.exists(os.path.join(MCPToolPath.get_mcptool_data_path(), 'portable.mcptool')):
            return
            
        subprocess.run('clear || cls', shell=True)
        MCPToolBanner.show_install_banner()
        
        user_input = Input.get_input(
            input_message=f"{MCPToolConstants.SPACES}{MCPToolConstants.INPUT_PREFIX} Do you want to install MCPTool? [Y/n]",
            input_type='boolean'
        )
        print()
        
        if user_input is None:
            return
            
        if not user_input:
            with open(os.path.join(MCPToolPath.get_mcptool_data_path(), 'portable.mcptool'), 'w') as f:
                f.write(' ')
            return
            
        if os.name == 'nt':
            WindowsInstaller().install()

    def run(self):
        """Run MCPTool"""
        if os.name == 'nt':
            subprocess.run(f'title MCPTool v{MCPToolConstants.VERSION} - By @wrrulos', shell=True)
            
        if PortChecker.check(int(get_config_value('api.port'))):
            logger.info('The mcptool API port is already in use!')
            
        if get_config_value('api.enabled'):
            if self.auth.plan != 'basic':
                api_thread = threading.Thread(
                    target=MCPToolInternalAPI(authentication=self.auth, port=int(get_config_value('api.port'))).run,
                    daemon=True
                )
                api_thread.start()
                
        MCPToolGUI(authentication=self.auth).menu()