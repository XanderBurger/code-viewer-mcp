# Reads code of a given working directory

### tools:

- set_working_directory(path: str)
- read_dir(dir: str)
- read_working_dir()
- read_file(filename: str)
- read_multiple_files(pattern: str)
- read_file_between_lines(filename: str, start_line: int, end_line: int)
- show_tree(max_depth: int = 5)

### features

- safe read
  - base on max file size, file type and file count

- basic ignore pattern
  - '.venv', '**pycache**', '.git', 'node_modules', '.pytest_cache', '.mypy_cache'
