import os
from fastmcp import FastMCP

mcp = FastMCP("filelist")

@mcp.tool()
def list_files(path: str = ".") -> list[str]:
    """
    Return list of files in a given directory path.
    Default: current directory.
    """
    try:
        return os.listdir(path)
    except Exception as e:
        return [f"Error: {e}"]

if __name__ == "__main__":
    mcp.run()
