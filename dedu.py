#!/usr/bin/env python3
"""
Dedu - A comprehensive deduplication tool

Supports:
- File deduplication by content hash
- Line deduplication (with ordering preserved or sorted)
- Directory traversal with configurable filters
"""

import os
import sys
import hashlib
import argparse
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set, Tuple


class FileDuplicateFinder:
    """Find duplicate files by content hash"""

    def __init__(self, block_size: int = 65536):
        self.block_size = block_size
        self.hash_map: Dict[str, List[str]] = defaultdict(list)

    def get_file_hash(self, filepath: str) -> str:
        """Calculate SHA256 hash of file content"""
        sha256_hash = hashlib.sha256()
        try:
            with open(filepath, "rb") as f:
                for block in iter(lambda: f.read(self.block_size), b""):
                    sha256_hash.update(block)
            return sha256_hash.hexdigest()
        except (IOError, OSError) as e:
            print(f"Error reading {filepath}: {e}", file=sys.stderr)
            return None

    def scan_directory(self, directory: str, extensions: List[str] = None) -> None:
        """Scan directory for files and store their hashes"""
        path = Path(directory)
        if not path.is_dir():
            print(f"Error: {directory} is not a directory", file=sys.stderr)
            return

        for filepath in path.rglob("*"):
            if filepath.is_file():
                if extensions and filepath.suffix not in extensions:
                    continue

                file_hash = self.get_file_hash(str(filepath))
                if file_hash:
                    self.hash_map[file_hash].append(str(filepath))

    def find_duplicates(self) -> Dict[str, List[str]]:
        """Return only files that have duplicates"""
        return {k: v for k, v in self.hash_map.items() if len(v) > 1}

    def scan_file(self, filepath: str) -> None:
        """Add a single file to the hash map"""
        if not os.path.isfile(filepath):
            print(f"Error: {filepath} is not a file", file=sys.stderr)
            return

        file_hash = self.get_file_hash(filepath)
        if file_hash:
            self.hash_map[file_hash].append(filepath)


class LineDuplicateRemover:
    """Remove duplicate lines from files"""

    def __init__(self, preserve_order: bool = True, case_sensitive: bool = True):
        self.preserve_order = preserve_order
        self.case_sensitive = case_sensitive

    def deduplicate_file(self, filepath: str, output_filepath: str = None) -> List[str]:
        """Remove duplicate lines from a file"""
        if not os.path.isfile(filepath):
            print(f"Error: {filepath} is not a file", file=sys.stderr)
            return []

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except (IOError, OSError) as e:
            print(f"Error reading {filepath}: {e}", file=sys.stderr)
            return []

        seen: Set[str] = set()
        deduplicated: List[str] = []

        for line in lines:
            # Preserve the original line but normalize for comparison
            compare_line = line if self.case_sensitive else line.lower()

            if compare_line not in seen:
                seen.add(compare_line)
                deduplicated.append(line)

        # Write to output file if specified
        if output_filepath:
            try:
                with open(output_filepath, "w", encoding="utf-8") as f:
                    f.writelines(deduplicated)
                print(f"Deduplicated file written to: {output_filepath}")
            except (IOError, OSError) as e:
                print(f"Error writing to {output_filepath}: {e}", file=sys.stderr)

        return deduplicated

    def deduplicate_text(self, text: str) -> str:
        """Remove duplicate lines from text string"""
        lines = text.split("\n")
        seen: Set[str] = set()
        deduplicated: List[str] = []

        for line in lines:
            compare_line = line if self.case_sensitive else line.lower()
            if compare_line not in seen:
                seen.add(compare_line)
                deduplicated.append(line)

        return "\n".join(deduplicated)


class DeduplicationStats:
    """Generate statistics about deduplication"""

    @staticmethod
    def print_file_stats(
        duplicates: Dict[str, List[str]], original_count: int
    ) -> None:
        """Print statistics about duplicate files"""
        if not duplicates:
            print("No duplicates found.")
            return

        total_duplicate_files = sum(len(files) - 1 for files in duplicates.values())
        duplicate_groups = len(duplicates)

        print(f"\n{'='*60}")
        print(f"{'DEDUPLICATION REPORT':^60}")
        print(f"{'='*60}")
        print(f"Total files scanned:        {original_count}")
        print(f"Duplicate groups found:    {duplicate_groups}")
        print(f"Redundant files:           {total_duplicate_files}")
        print(f"Unique files:              {original_count - total_duplicate_files}")
        print(f"{'='*60}\n")

    @staticmethod
    def print_duplicate_details(duplicates: Dict[str, List[str]]) -> None:
        """Print detailed information about each duplicate group"""
        for i, (file_hash, files) in enumerate(sorted(duplicates.items()), 1):
            size_mb = os.path.getsize(files[0]) / (1024 * 1024)
            total_wasted_mb = (size_mb * (len(files) - 1))

            print(f"Group {i}:")
            print(f"  Hash: {file_hash}")
            print(f"  File size: {size_mb:.2f} MB")
            print(f"  Wasted space: {total_wasted_mb:.2f} MB ({len(files)-1} copies)")
            for j, filepath in enumerate(files, 1):
                print(f"    {j}. {filepath}")
            print()


def main():
    parser = argparse.ArgumentParser(
        description="Dedu - Comprehensive deduplication tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Find duplicate files in a directory
  python dedu.py find-files ~/Documents

  # Find duplicate files and show details
  python dedu.py find-files ~/Documents --detailed

  # Deduplicate lines in a file
  python dedu.py remove-lines data.txt --output dedup.txt

  # Remove duplicates, case-insensitive
  python dedu.py remove-lines data.txt --case-insensitive --output dedup.txt
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Find duplicate files command
    find_parser = subparsers.add_parser(
        "find-files", help="Find duplicate files in a directory"
    )
    find_parser.add_argument("directory", help="Directory to scan")
    find_parser.add_argument(
        "-e",
        "--extensions",
        help="File extensions to include (comma-separated, e.g., '.txt,.pdf')",
    )
    find_parser.add_argument(
        "-d",
        "--detailed",
        action="store_true",
        help="Show detailed information about duplicates",
    )

    # Remove duplicate lines command
    line_parser = subparsers.add_parser(
        "remove-lines", help="Remove duplicate lines from a file"
    )
    line_parser.add_argument("file", help="File to process")
    line_parser.add_argument(
        "-o",
        "--output",
        help="Output file (if not specified, prints to stdout)",
    )
    line_parser.add_argument(
        "--case-insensitive",
        action="store_true",
        help="Treat duplicate detection as case-insensitive",
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "find-files":
        finder = FileDuplicateFinder()
        extensions = (
            [ext if ext.startswith(".") else f".{ext}" 
             for ext in args.extensions.split(",")]
            if args.extensions
            else None
        )

        print(f"Scanning directory: {args.directory}")
        finder.scan_directory(args.directory, extensions)

        duplicates = finder.find_duplicates()
        total_files = len(finder.hash_map) if finder.hash_map else 0

        DeduplicationStats.print_file_stats(duplicates, total_files)

        if args.detailed and duplicates:
            print("DUPLICATE DETAILS:")
            print("-" * 60)
            DeduplicationStats.print_duplicate_details(duplicates)

    elif args.command == "remove-lines":
        remover = LineDuplicateRemover(case_sensitive=not args.case_insensitive)
        deduplicated = remover.deduplicate_file(args.file, args.output)

        if not args.output:
            print("".join(deduplicated))
        else:
            original_lines = sum(
                1 for _ in open(args.file, encoding="utf-8", errors="ignore")
            )
            removed = original_lines - len(deduplicated)
            print(f"Original lines: {original_lines}")
            print(f"Deduplicated lines: {len(deduplicated)}")
            print(f"Duplicates removed: {removed}")


if __name__ == "__main__":
    main()
