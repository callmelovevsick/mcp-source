import json
import re
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
from typing import Optional, Any
from urllib.parse import urlparse, parse_qs, ParseResult
from loguru import logger
from mcptool.api.settings import APISettings
from mcptool.auth import Authentication
from mcptool.utilities.passwordsearch import PasswordSearch

class ThreadedHTTPServer(HTTPServer, ThreadingMixIn):
    daemon_threads = True

class MCPToolInternalAPI:
    def __init__(self, authentication: Authentication, port: int):
        self.authentication = authentication
        self.port = port
        self.server = None

    class APIHandler(BaseHTTPRequestHandler):
        def _send_response(self, status_code: int, data: dict):
            self.send_response(status_code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(data).encode('utf-8'))

        def do_GET(self):
            if self.client_address[0] != '127.0.0.1':
                self._send_response(403, {'error': 'Access denied'})
                return
            parsed_url = urlparse(self.path)
            query_params = parse_qs(parsed_url.query)
            try:
                if parsed_url.path == '/search':
                    self._handle_search(query_params)
                elif parsed_url.path == '/searchs':
                    self._handle_searchs(query_params)
                elif parsed_url.path == '/bots_attack_command':
                    self._handle_bots_attack_command(query_params)
                else:
                    self._send_response(404, {'error': 'Endpoint not found'})
            except Exception as e:
                logger.error(f"Error in MCPTool API: {e}")
                self._send_response(500, {'error': 'Internal server error'})

        def _handle_search(self, query_params: dict[str, list]) -> None:
            username = query_params.get('username', [None])[0]
            if not username:
                self._send_response(400, {'error': 'Username parameter is required'})
                return
            username = username.lower()
            results = PasswordSearch.search(self.server.authentication, username)
            logger.info(str(results))
            if not results:
                self._send_response(404, {'error': 'User not found in database'})
                return
            passwords = [result['password'] for result in results]
            self._send_response(200, {'results': ' '.join(passwords)})

        def _handle_searchs(self, query_params: dict[str, list]) -> None:
            usernames = query_params.get('usernames', [None])[0]
            if not usernames:
                self._send_response(400, {'error': 'Usernames parameter is required'})
                return
            usernames = usernames.split(',')
            results = []
            for username in usernames:
                username = username.strip().lower()
                search_results = PasswordSearch.search(self.server.authentication, username)
                if search_results:
                    results.extend([{'username': username, 'password': result['password']} for result in search_results])
            if not results:
                self._send_response(404, {'error': 'No users found in database'})
                return
            self._send_response(200, {'results': results})

        def _handle_bots_attack_command(self, query_params: dict[str, list]) -> None:
            command = query_params.get('command', [None])[0]
            if not command:
                self._send_response(400, {'error': 'Command parameter is required'})
                return
            if not re.fullmatch(r'[a-zA-Z0-9\s.,:/\\_\-\?!@#\$%\^&\*\(\)\[\]{}=+]+', command):
                self._send_response(400, {'error': 'Invalid characters in command'})
                return
            APISettings().set_bots_command(command)
            self._send_response(200, {'results': 'Ok'})

        def _handle_bots_click_slot(self, query_params: dict[str, list]) -> None:
            slot = query_params.get('slot', [None])[0]
            if not slot:
                self._send_response(400, {'error': 'Command parameter is required'})
                return
            if not re.fullmatch(r'[a-zA-Z0-9\s.,:/\\_\-\?!@#\$%\^&\*\(\)\[\]{}=+]+', slot):
                self._send_response(400, {'error': 'Invalid characters in command'})
                return
            APISettings().set_bots_command(slot)
            self._send_response(200, {'results': 'Ok'})

        def log_message(self, log_format: str, *args: Any) -> None:
            pass

    def run(self):
        try:
            self.server = ThreadedHTTPServer(('127.0.0.1', self.port), self.APIHandler)
            self.server.authentication = self.authentication
            self.server.serve_forever()
        except Exception as e:
            logger.error(f"Error in MCPTool API: {e}")

    def shutdown(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()