from mcptool.commands.command import (
    HelpCommand, ServerCommand, UuidCommand, IPInfoCommand, IPHistoryCommand, DnsRecordsCommand,
    CheckerCommand, SubdomainsCommand, WebSearchCommand, ScanCommand, AutoScanCommand,
    ListeningCommand, ProxyCommand, FakeProxyCommand, ConnectCommand, SendCMDCommand,
    KickCommand, KickAllCommand, BotAttackCommand, RconCommand, BruteRconCommand,
    ShellCommand, MCListenerCommand, CustomPortCommand, WebhookCommand, ClearServersCommand,
    LanguageCommand, SettingsCommand, HistoryCommand, DebugCommand, ServerDataCommand,
    ClearCommand, RandomServers, PasswordCommand, VulnServerCommand, PterodactylCommand
)

class CommandLoader:
    __firstlineno__ = 9

    @staticmethod
    def load_commands():
        '''
        Load all available commands into a dictionary.
        :return: A dictionary containing all available commands.
        '''
        return {
            'help': HelpCommand(),
            'server': ServerCommand(),
            'uuid': UuidCommand(),
            'ipinfo': IPInfoCommand(),
            'iphistory': IPHistoryCommand(),
            'dnsrecords': DnsRecordsCommand(),
            'checker': CheckerCommand(),
            'subdomains': SubdomainsCommand(),
            'websearch': WebSearchCommand(),
            'scan': ScanCommand(),
            'autoscan': AutoScanCommand(),
            'listening': ListeningCommand(),
            'proxy': ProxyCommand(),
            'fakeproxy': FakeProxyCommand(),
            'connect': ConnectCommand(),
            'sendcmd': SendCMDCommand(),
            'kick': KickCommand(),
            'kickall': KickAllCommand(),
            'botattack': BotAttackCommand(),
            'rcon': RconCommand(),
            'brutercon': BruteRconCommand(),
            'shell': ShellCommand(),
            'password': PasswordCommand(),
            'mclistener': MCListenerCommand(),
            'customport': CustomPortCommand(),
            'webhook': WebhookCommand(),
            'vulnserver': VulnServerCommand(),
            'pterodactyl': PterodactylCommand(),
            'clearservers': ClearServersCommand(),
            'language': LanguageCommand(),
            'settings': SettingsCommand(),
            'history': HistoryCommand(),
            'debug': DebugCommand(),
            'serverdata': ServerDataCommand(),
            'randomservers': RandomServers(),
            'clear': ClearCommand()
        }

    __static_attributes__ = ()