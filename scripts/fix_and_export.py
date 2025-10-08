#!/usr/bin/env python3
"""
Emergency data recovery script.

If you have a crashed generator with data in memory dumps or logs,
this script can help reconstruct and export it properly.
"""

import json
import sys
from pathlib import Path

def fix_mixed_format_data(input_file: Path, output_file: Path):
    """
    Fix a JSONL file that might have mixed dict/object formats.

    This handles the case where library text processing created raw dicts
    mixed with properly formatted examples.
    """
    examples = []
    errors = []

    print(f"Reading from: {input_file}")

    with open(input_file, 'r') as f:
        for i, line in enumerate(f, 1):
            if not line.strip():
                continue

            try:
                data = json.loads(line)

                # Ensure it has the right format
                if "messages" in data:
                    # Good format
                    if "metadata" not in data:
                        data["metadata"] = {}
                    examples.append(data)
                else:
                    errors.append(f"Line {i}: Missing 'messages' field")

            except json.JSONDecodeError as e:
                errors.append(f"Line {i}: JSON decode error: {e}")

    print(f"\n✓ Successfully read {len(examples)} examples")
    if errors:
        print(f"✗ {len(errors)} errors:")
        for err in errors[:10]:  # Show first 10
            print(f"  - {err}")
        if len(errors) > 10:
            print(f"  ... and {len(errors) - 10} more")

    # Write cleaned data
    print(f"\nWriting to: {output_file}")
    with open(output_file, 'w') as f:
        for example in examples:
            f.write(json.dumps(example) + '\n')

    print(f"✓ Exported {len(examples)} examples")

    return len(examples)


def count_examples(file_path: Path):
    """Count examples in a JSONL file"""
    count = 0
    with open(file_path, 'r') as f:
        for line in f:
            if line.strip():
                count += 1
    return count


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Check a file:  python scripts/fix_and_export.py check <file.jsonl>")
        print("  Fix a file:    python scripts/fix_and_export.py fix <input.jsonl> <output.jsonl>")
        print("  Count:         python scripts/fix_and_export.py count <file.jsonl>")
        sys.exit(1)

    command = sys.argv[1]

    if command == "check":
        if len(sys.argv) < 3:
            print("Usage: python scripts/fix_and_export.py check <file.jsonl>")
            sys.exit(1)

        file_path = Path(sys.argv[2])
        if not file_path.exists():
            print(f"✗ File not found: {file_path}")
            sys.exit(1)

        print(f"Checking {file_path}...")
        count = 0
        errors = 0

        with open(file_path, 'r') as f:
            for i, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                    if "messages" not in data:
                        print(f"Line {i}: Missing 'messages' field")
                        errors += 1
                    count += 1
                except json.JSONDecodeError as e:
                    print(f"Line {i}: JSON error: {e}")
                    errors += 1

        print(f"\n✓ Total examples: {count}")
        print(f"✗ Errors: {errors}")

    elif command == "fix":
        if len(sys.argv) < 4:
            print("Usage: python scripts/fix_and_export.py fix <input.jsonl> <output.jsonl>")
            sys.exit(1)

        input_file = Path(sys.argv[2])
        output_file = Path(sys.argv[3])

        if not input_file.exists():
            print(f"✗ Input file not found: {input_file}")
            sys.exit(1)

        fix_mixed_format_data(input_file, output_file)

    elif command == "count":
        if len(sys.argv) < 3:
            print("Usage: python scripts/fix_and_export.py count <file.jsonl>")
            sys.exit(1)

        file_path = Path(sys.argv[2])
        if not file_path.exists():
            print(f"✗ File not found: {file_path}")
            sys.exit(1)

        count = count_examples(file_path)
        print(f"Total examples: {count}")

    else:
        print(f"Unknown command: {command}")
        print("Valid commands: check, fix, count")
        sys.exit(1)


if __name__ == "__main__":
    main()
