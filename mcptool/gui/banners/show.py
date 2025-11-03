from rich.console import Console
from rich.align import Align
from rich.columns import Columns
from rich.panel import Panel
from rich.text import Text
from mcptool.gui.language import Msg

console: Console = Console()

class MCPToolBanner:
    @staticmethod
    def show_mcptool_banner(auth) -> None:
        """
        Display the MCPTool banner with account information.

        :param auth: The authentication object containing user details.
        """
        username = auth.username
        plan = auth.plan.capitalize()
        account_info = "Account Information"
        username_label = "Username: "
        plan_label = "Plan: "
        padding = 2
        max_length = max(len(account_info), len(username_label + username), len(plan_label + plan)) + padding
        top_border = f"[red1]╒{'═' * max_length}╕"
        account_info_line = f"[red1]│ [white]{account_info}{' ' * (max_length - len(account_info) - 2)} [red1]│"
        username_line = f"[red1]│ [white]{username_label}{username}{' ' * (max_length - len(username_label + username) - 2)} [red1]│"
        plan_color = "yellow"
        if plan.lower() == "pro":
            plan_color = "bright_green"
        elif plan.lower() in ["staff", "admin"]:
            plan_color = "bright_red"
        plan_line = f"[red1]│ [white]{plan_label}[{plan_color}]{plan}{' ' * (max_length - len(plan_label + plan) - 2)} [red1]│"
        bottom_border = f"[red1]╘{'═' * max_length}╛"
        account_info_block = f"{top_border}\n{account_info_line}\n{username_line}\n{plan_line}\n{bottom_border}"
        banner = (
            "\n  [red1]         ╔╦╗╔═╗╔═╗[bold white]╔╦╗┌─┐┌─┐┬\n"
            "  [red1]         ║║║║  ╠═╝[bold white] ║ │ ││ ││\n"
            "  [red1]         ╩ ╩╚═╝╩  [bold white] ╩ └─┘└─┘┴─┘\n"
            "  [red1]   ══╦═══════════════════════════╦══\n"
            "  [red1]╒════╩═══════════════════════════╩════╕\n"
            "  [red1]│ [white]Advanced Minecraft Pentesting Tool [red1] │\n"
            "  [red1]╘═════════════════════════════════════╛\n"
            "  [white]   Hello [underline]@{username}[/underline]. Welcome to [bold red]MCPTool[/bold red]\n"
            "  [white] To view the list of commands, type [bold red]help[/bold red]"
        )
        columns = Columns([Align(banner, "left"), Align(account_info_block, "right")], expand=True)
        console.print(columns)

    @staticmethod
    def show_install_banner() -> None:
        """Display the installation banner."""
        banner = (
            "\n  [red1]███    ███  ██████ ██████  [bold white]████████  ██████   ██████  ██      \n"
            "  [red1]████  ████ ██      ██   ██ [bold white]   ██    ██    ██ ██    ██ ██      \n"
            "  [red1]██ ████ ██ ██      ██████  [bold white]   ██    ██    ██ ██    ██ ██      \n"
            "  [red1]██  ██  ██ ██      ██      [bold white]   ██    ██    ██ ██    ██ ██      \n"
            "  [red1]██      ██  ██████ ██      [bold white]   ██     ██████   ██████  ███████\n"
        )
        console.print(banner)

    @staticmethod
    def show_login_banner() -> None:
        """Display the login banner."""
        text = Text.from_markup(Msg.get("auth.welcome"), justify="center")
        console.print(Panel(text, title=Msg.get("auth.title"), border_style="magenta"))

    __static_attributes__ = ()