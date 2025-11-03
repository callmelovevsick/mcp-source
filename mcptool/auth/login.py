import ssl
import subprocess
import json
import secrets
from urllib.parse import ParseResult
import certifi
import readchar
import time
import sys
import os
import requests
import http.client as http
import urllib.parse as urllib
from typing import Optional
from http.client import HTTPResponse
from loguru import logger
from rich.console import Console
from rich.prompt import Prompt
from mcptool.auth.system_code import UniqueCodeGenerator
from mcptool.constants import UrlConstants
from mcptool.files import MCPToolPath
from mcptool.utilities import URLFixer, SendNotification
from mcptool.gui.banners import MCPToolBanner
from mcptool.gui.language import Msg

console: Console = Console()


class NoOverrideMeta(type):
    def __setattr__(cls, name, value):
        if name == 'login':
            logger.debug('Overriding login')
            sys.exit(1)


class Authentication(metaclass=NoOverrideMeta):
    def __init__(self):
        self.username = None
        self.password = None
        self.system_code = None
        self.two_factor_code = None
        self.plan = None
        self.generator = UniqueCodeGenerator()
        self.logged_in = False

    def __setattr__(self, name, value):
        if name == 'login':
            logger.debug('Overriding login')
            sys.exit(1)
        super().__setattr__(name, value)

    def _https_get(self, url, params):
        _url = urllib.urlparse(url)
        path = _url.path + '?' + urllib.urlencode(params)
        context = ssl.create_default_context(cafile=certifi.where())
        conn = http.HTTPSConnection(_url.hostname, 443, context=context)
        conn.request('GET', path)
        response = conn.getresponse()
        if response.status == 200:
            try:
                return json.loads(response.read().decode())
            except Exception as e:
                logger.error(f'Failed to parse response: {e}')
                return None
        else:
            logger.error(f'HTTPS GET failed: {response.status}')
            return None

    def login(self):
        subprocess.run('clear || cls', shell=True)
        self._set_window_title()
        MCPToolBanner.show_login_banner()
        account_file = os.path.join(MCPToolPath.get_mcptool_data_path(), 'account')
        if os.path.exists(account_file):
            if not self._load_account():
                console.print(Msg.get('auth.failedLoadAccount'))
                return False
        else:
            console.print(Msg.get('auth.loginMessage'))
            self.username = Prompt.ask(Msg.get('auth.username'))
            self.password = self._prompt_password(Msg.get('auth.password'))
        console.print(Msg.get('auth.loggingIn'))
        self.system_code = self.generator.generate_unique_code()
        login_url = URLFixer.fix_double_slash(UrlConstants.LOGIN_URL)
        result = self._https_get(login_url, {
            'system_code': self.system_code,
            'password': self.password,
            'username': self.username
        })
        if not result:
            console.print(Msg.get('auth.apiOffline'))
            return False
        if result.get('success'):
            self.logged_in = True
            console.print(Msg.get('auth.success'))
            return True
        elif result.get('two_factor_required'):
            self.two_factor_code = Prompt.ask(Msg.get('auth.twoFactorPrompt'))
            verify_url = URLFixer.fix_double_slash(UrlConstants.TWO_FACTOR_URL)
            verify_result = self._https_get(verify_url, {
                'system_code': self.system_code,
                'two_factor_code': self.two_factor_code
            })
            if verify_result and verify_result.get('success'):
                self.logged_in = True
                console.print(Msg.get('auth.success'))
                return True
            else:
                console.print(Msg.get('auth.failedTwoFactor'))
                return False
        else:
            console.print(Msg.get('auth.invalidCredentials'))
            return False

    def verify_credentials(self):
        if not all([self.username, self.password]):
            logger.warning('Username or password not set.')
            return False
        verify_url = URLFixer.fix_double_slash(UrlConstants.VERIFY_CREDENTIALS_URL)
        result = self._https_get(verify_url, {
            'username': self.username,
            'password': self.password
        })
        if result and result.get('valid'):
            return True
        return False

    def _set_window_title(self):
        if os.name == 'nt':
            subprocess.run('title Log In - MCPTool', shell=True)

    def _load_account(self):
        account_file = os.path.join(MCPToolPath.get_mcptool_data_path(), 'account')
        try:
            with open(account_file, 'r') as f:
                data = json.load(f)
                self.username = data.get('username')
                self.password = data.get('password')
            return bool(self.username and self.password)
        except Exception as e:
            logger.error(f'Failed to load account file: {e}')
            return False

    def _prompt_password(self, prompt_message):
        console.print(prompt_message, end='', style='bold')
        password = ''
        while True:
            ch = readchar.readchar()
            if ch in ('\r', '\n'):
                break
            if ch == '\x08':  # backspace
                if len(password) > 0:
                    password = password[:-1]
                    console.print('\b \b', end='', soft_wrap=True)
            else:
                password += ch
                console.print('*', end='', soft_wrap=True)
        console.print()
        return password
