#!/usr/bin/env python3
"""
Example usage of the dedu deduplication tool
"""

import os
import tempfile
from dedu import FileDuplicateFinder, LineDuplicateRemover, DeduplicationStats


def example_file_deduplication():
    """Example: Find duplicate files"""
    print("=" * 60)
    print("EXAMPLE 1: File Deduplication")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmpdir:
        # Create sample files
        print("\nCreating sample files...")
        
        # Create duplicate files
        files = {
            "document1.txt": "This is an important document",
            "document2.txt": "This is an important document",
            "photo1.jpg": b"fake image data",
            "photo2.jpg": b"fake image data",
            "unique.txt": "This is unique",
        }

        for name, content in files.items():
            filepath = os.path.join(tmpdir, name)
            if isinstance(content, bytes):
                with open(filepath, "wb") as f:
                    f.write(content)
            else:
                with open(filepath, "w") as f:
                    f.write(content)

        # Find duplicates
        print(f"Scanning directory: {tmpdir}")
        finder = FileDuplicateFinder()
        finder.scan_directory(tmpdir)

        duplicates = finder.find_duplicates()
        total_files = len(finder.hash_map)

        DeduplicationStats.print_file_stats(duplicates, total_files)

        if duplicates:
            print("DUPLICATE DETAILS:")
            print("-" * 60)
            DeduplicationStats.print_duplicate_details(duplicates)


def example_line_deduplication():
    """Example: Remove duplicate lines"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Line Deduplication")
    print("=" * 60)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        # Sample data with duplicates
        data = """apple
banana
cherry
apple
date
banana
elderberry
apple
"""
        f.write(data)
        f.flush()

        print(f"\nOriginal content:")
        print("-" * 40)
        print(data)

        # Remove duplicates
        remover = LineDuplicateRemover(case_sensitive=True)
        deduplicated = remover.deduplicate_file(f.name)

        print("After deduplication:")
        print("-" * 40)
        print("".join(deduplicated))

        # Cleanup
        os.unlink(f.name)


def example_case_insensitive():
    """Example: Case-insensitive deduplication"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Case-Insensitive Line Deduplication")
    print("=" * 60)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        data = """Python
python
PYTHON
JavaScript
javascript
"""
        f.write(data)
        f.flush()

        print(f"\nOriginal content:")
        print("-" * 40)
        print(data)

        # Case-sensitive
        print("Case-sensitive deduplication:")
        print("-" * 40)
        remover = LineDuplicateRemover(case_sensitive=True)
        result = "".join(remover.deduplicate_file(f.name))
        print(result)

        # Case-insensitive
        print("Case-insensitive deduplication:")
        print("-" * 40)
        remover = LineDuplicateRemover(case_sensitive=False)
        result = "".join(remover.deduplicate_file(f.name))
        print(result)

        # Cleanup
        os.unlink(f.name)


def main():
    """Run all examples"""
    try:
        example_file_deduplication()
        example_line_deduplication()
        example_case_insensitive()

        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)
        print("\nFor command-line usage, run:")
        print("  python dedu.py --help")

    except Exception as e:
        print(f"Error running examples: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
