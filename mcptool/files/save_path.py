import os
from mcptool.files.path import MCPToolPath

class SaveMCPToolPath:
    @staticmethod
    def save():
        """
        Save the MCPTool path.
        """
        path_file = os.path.join(MCPToolPath.get_mcptool_data_path(), "path")
        with open(path_file, "w") as f:
            f.write(os.getcwd())