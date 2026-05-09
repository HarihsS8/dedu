# Dedu - Deduplication Tool

A comprehensive Python tool for finding and removing duplicates in files and directories.

## Features

- **File Deduplication**: Find duplicate files in directories using content-based hashing (SHA256)
- **Line Deduplication**: Remove duplicate lines from text files while preserving order
- **Detailed Reports**: Get statistics on wasted storage from duplicates
- **Flexible Filtering**: Filter by file extensions
- **Case-Insensitive Comparison**: Option for case-insensitive line comparison

## Installation

### Requirements
- Python 3.6+

### Setup
No external dependencies required. Uses only Python standard library.

```bash
chmod +x dedu.py
```

## Usage

### Finding Duplicate Files

Find all duplicate files in a directory:

```bash
python dedu.py find-files /path/to/directory
```

With detailed information:

```bash
python dedu.py find-files /path/to/directory --detailed
```

Filter by file extensions:

```bash
python dedu.py find-files /path/to/directory -e .txt,.pdf,.jpg
```

### Removing Duplicate Lines

Remove duplicate lines from a file (preserves order):

```bash
python dedu.py remove-lines data.txt --output dedup.txt
```

Case-insensitive deduplication:

```bash
python dedu.py remove-lines data.txt --case-insensitive --output dedup.txt
```

Print to stdout instead of file:

```bash
python dedu.py remove-lines data.txt
```

## Examples

### Example 1: Find duplicate files in Downloads

```bash
$ python dedu.py find-files ~/Downloads --detailed

Scanning directory: /home/user/Downloads
============================================================
DEDUPLICATION REPORT
============================================================
Total files scanned:        42
Duplicate groups found:    3
Redundant files:           5
Unique files:              37
============================================================

DUPLICATE DETAILS:
------------------------------------------------------------
Group 1:
  Hash: a1b2c3d4e5f6...
  File size: 2.50 MB
  Wasted space: 5.00 MB (2 copies)
    1. /home/user/Downloads/document.pdf
    2. /home/user/Downloads/backup/document.pdf
```

### Example 2: Clean up a list of usernames

```bash
$ python dedu.py remove-lines users.txt --output unique_users.txt

Original lines: 1000
Deduplicated lines: 847
Duplicates removed: 153
```

## How It Works

### File Deduplication

1. Scans all files in specified directory (recursively)
2. Calculates SHA256 hash of each file's content
3. Groups files by hash
4. Reports groups with 2+ files (duplicates)
5. Provides storage impact analysis

### Line Deduplication

1. Reads file line by line
2. Tracks seen lines (case-sensitive or case-insensitive)
3. Keeps only first occurrence of each line
4. Preserves original order
5. Writes to output file or stdout

## Command Reference

```
usage: dedu.py [-h] {find-files,remove-lines} ...

positional arguments:
  {find-files,remove-lines}
    find-files          Find duplicate files in a directory
    remove-lines        Remove duplicate lines from a file

optional arguments:
  -h, --help            show this help message and exit

find-files options:
  -e, --extensions      File extensions to include (comma-separated)
  -d, --detailed        Show detailed information about duplicates

remove-lines options:
  -o, --output          Output file (if not specified, prints to stdout)
  --case-insensitive    Treat duplicate detection as case-insensitive
```

## Performance

- **Large Directories**: Efficiently handles thousands of files using buffered hashing
- **Large Files**: Configurable block size for memory-efficient hashing
- **Line Deduplication**: O(n) complexity with minimal memory overhead

## License

MIT
