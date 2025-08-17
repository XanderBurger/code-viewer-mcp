from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("Code Viewer")
CWD = Path('.')

@mcp.tool()
def set_working_directory(path: str):
    """Important! Set the working directory for file operations
    Args:
        path: The directory path to use as working directory
    """
    global CWD
    CWD = Path(path)
    return f"Working directory set to: {CWD.resolve()}"

@mcp.tool()
def read_dir(dir: str):
    """Read all files in the given directory path

    Args:
        dir: the requested directory path
    """

    files = Path(dir).glob("*")
    context_string = ""
    file_count = 0
    FILE_LIMIT = 30 # limit to prevent huge output

    for file in files:
        if file.is_file() and file_count < FILE_LIMIT:
            success, content = safe_read_file(file)
            context_string += f"\n=== {file} ===\n{content}\n"
            file_count += 1
            if file_count >= FILE_LIMIT:
                context_string += "\n=== NOTE ===\n File count limit was reached \n"

    return context_string if context_string else "No files found in directory."

@mcp.tool()
def read_working_dir():
    """Read all files in the current working directory
    """

    files = CWD.glob("*")
    context_string = ""
    file_count = 0
    FILE_LIMIT = 30 # limit to prevent huge output

    for file in files:
        if file.is_file() and file_count < FILE_LIMIT:
            success, content = safe_read_file(file)
            context_string += f"\n=== {file} ===\n{content}\n"
            file_count += 1
            if file_count >= FILE_LIMIT:
                context_string += "\n=== NOTE ===\n File count limit was reached \n"

    return context_string if context_string else "No files found in working directory"

@mcp.tool()
def read_file(filename: str):

    """Read all files that match the file name

    Args:
        filename: the file name of the requested file
    """

    context_string = ""

    found_files = [str(p) for p in CWD.rglob(filename)]

    for file in found_files:
        success, content = safe_read_file(file)
        context_string += f"\n=== {file} ===\n{content}\n"

    return context_string if context_string else "Could not find files with that name"

@mcp.tool()
def read_multiple_files(pattern: str) -> str:
    """Read all files matching a pattern

    Args:
        pattern: The matching pattern used in the Path.glob(pattern) function
    """

    files = CWD.glob(pattern)
    context_string = ""

    for file in files:
        success, content = safe_read_file(file)
        context_string += f"\n=== {file} ===\n{content}\n"

    return context_string if context_string else "Could not find files matching that pattern"

@mcp.tool()
def read_file_between_lines(filename: str, start_line: int, end_line: int):
    """Reads the file(s) with the given file name between the given lines
    Args:
        filename: the file name of the requested file
        start_line: the starting line number to read
        end_line: the ending line number to read
    """

    context_string = ""
    found_files = [str(p) for p in CWD.rglob(filename)]

    for file in found_files:
        success, content = safe_read_file(file)
        lines = content.splitlines()
        selected_lines = lines[start_line-1:end_line]  # 1-indexed to 0-indexed
        content = "\n".join(selected_lines)
        context_string += f"\n=== {file} (lines {start_line}-{end_line}) ===\n{content}\n"

    return context_string if context_string else "Could a file with that name"

@mcp.tool()
def show_tree(max_depth: int = 5):
    """Show directory tree structure
    Args:
        max_depth: Maximum depth to traverse (default 3)
    """
    def build_tree(path, prefix="", depth=0):
        if depth >= max_depth:
            return ""

        items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
        tree_str = ""

        for i, item in enumerate(items):
            if should_ignore_path(item):
                continue

            is_last = i == len(items) - 1
            current_prefix = "└── " if is_last else "├── "
            tree_str += f"{prefix}{current_prefix}{item.name}\n"

            if item.is_dir() and depth < max_depth - 1:
                next_prefix = prefix + ("    " if is_last else "│   ")
                tree_str += build_tree(item, next_prefix, depth + 1)

        return tree_str

    return f"{CWD.name}/\n" + build_tree(CWD)

def should_ignore_path(path: Path) -> bool:
    ignore_patterns = {'.venv', '__pycache__', '.git', 'node_modules', '.pytest_cache', '.mypy_cache'}
    return any(part in ignore_patterns for part in path.parts)

def safe_read_file(file_path, max_size_kb=100):
   """Safety wrapper for reading files
   Args:
       file_path: Path object or string path to file
       max_size_kb: Maximum file size in KB to read
   Returns:
       tuple: (success: bool, content: str)
   """
   try:
       path = Path(file_path)

       if should_ignore_path(path):
           return False, "[Ignored path]"

       if not path.exists():
           return False, "[File not found]"

       if not path.is_file():
           return False, "[Not a file]"

       # Check file size
       size_kb = path.stat().st_size / 1024
       if size_kb > max_size_kb:
           return False, f"[File too large: {size_kb:.1f}KB]"

       # Try to read as text
       content = path.read_text(encoding='utf-8')
       return True, content

   except UnicodeDecodeError:
       return False, "[Binary file]"
   except PermissionError:
       return False, "[Permission denied]"
   except Exception as e:
       return False, f"[Error: {str(e)}]"



if __name__ == "__main__":
    mcp.run(transport='stdio')
