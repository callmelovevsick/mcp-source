from prompt_toolkit.history import InMemoryHistory
from mcptool.utilities.history import HistoryManager
history: InMemoryHistory = InMemoryHistory(HistoryManager.get_10_last_commands())