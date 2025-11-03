import os
import platform
import socket
import hashlib
import sys
import re
import subprocess
from typing import List, Optional
from loguru import logger

class UniqueCodeGenerator:
    def __init__(self):
        '''
Initializes the UniqueCodeGenerator with an empty data list.

:return None: This method does not return a value.
'''
        self.data = []

    def generate_unique_code(self):
        '''
Generates a unique code by hashing collected system information.

:return str: The generated unique code as a hexadecimal string.
'''
        self._get_username()
        self._get_hostname()
        self._get_mac_address()
        self._get_os_info()
        self._get_machine_id()
        combined_data = ''.join(self.data)
        return hashlib.sha256(combined_data.encode('utf-8')).hexdigest() + '-#-' + self._get_os_name()

    def _get_os_name(self):
        '''
Retrieves the operating system name

:return str: The operating system name.
'''
        try:
            if os.name == 'nt':
                version = sys.getwindowsversion()
                return f"Windows {version.major}.{version.minor}"
            elif os.name == 'posix':
                try:
                    os_release = platform.freedesktop_os_release()
                    return os_release['PRETTY_NAME']
                except (OSError, KeyError) as e:
                    logger.error(f"Error getting OS release: {e}")
                    return 'Linux'
            else:
                return 'Unknown OS'
        except Exception as e:
            logger.error(f"Error getting Windows version: {e}")
            return 'Windows'

    def _get_username(self):
        '''
Retrieves the current user's username and appends it to the data list

:return None: This method does not return a value.
'''
        try:
            username = os.getlogin()
        except Exception:
            username = 'unknown'
        self.data.append(username)

    def _get_hostname(self):
        '''
Retrieves the hostname of the machine and appends it to the data list

:return None: This method does not return a value.
'''
        try:
            hostname = socket.gethostname()
        except Exception:
            hostname = 'unknown'
        self.data.append(hostname)

    def _get_mac_address(self):
        '''
Retrieves the MAC address of the machine and appends it to the data list

:return None: This method does not return a value.
'''
        mac_address = 'unknown'
        try:
            if os.name == 'nt':
                output = subprocess.check_output('getmac', stderr=subprocess.DEVNULL, universal_newlines=True)
                macs = re.findall(r'([0-9A-Fa-f]{2}[-:]){5}([0-9A-Fa-f]{2})', output)
                if macs:
                    mac_address = ''.join(macs[0])
            else:
                output = subprocess.check_output('ifconfig', stderr=subprocess.DEVNULL, universal_newlines=True)
                macs = re.findall(r'ether ([0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2})', output)
                if not macs:
                    macs = re.findall(r'HWaddr ([0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2})', output)
                if macs:
                    mac_address = macs[0]
        except Exception:
            pass
        self.data.append(mac_address)

    def _get_os_info(self):
        '''
Retrieves the operating system information and appends it to the data list

:return None: This method does not return a value.
'''
        try:
            os_info = platform.platform()
        except Exception:
            os_info = 'unknown'
        self.data.append(os_info)

    def _get_machine_id(self):
        '''
Retrieves the machine ID or GUID and appends it to the data list

:return None: This method does not return a value.
'''
        machine_id = None
        try:
            if os.name == 'nt':
                import winreg
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography")
                machine_id, _ = winreg.QueryValueEx(key, "MachineGuid")
                winreg.CloseKey(key)
            elif os.name == 'posix':
                try:
                    with open('/etc/machine-id', 'r') as f:
                        machine_id = f.read().strip()
                except Exception:
                    try:
                        with open('/var/lib/dbus/machine-id', 'r') as f:
                            machine_id = f.read().strip()
                    except Exception:
                        pass
        except Exception:
            pass
        if machine_id:
            self.data.append(machine_id)