#!/usr/bin/env python3
import argparse
import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("filetool")


def write_file(path: str, text: str, append: bool = False) -> bool:
    """Write text to a file. Creates the file if it does not exist."""
    mode = "a" if append else "w"
    try:
        with open(path, mode, encoding="utf-8") as f:
            f.write(text)
        logger.info("Wrote to %s", path)
        return True
    except PermissionError:
        logger.error("No permission to write %s", path)
    except OSError as exc:
        logger.error("Could not write %s: %s", path, exc)
    return False


def read_file(path: str) -> str | None:
    """Return the file contents, or None if it cannot be read."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        logger.error("File not found: %s", path)
    except UnicodeDecodeError:
        logger.error("File is not valid UTF-8: %s", path)
    except (PermissionError, OSError) as exc:
        logger.error("Could not read %s: %s", path, exc)
    return None


def search_file(path: str, term: str) -> list[tuple[int, str]]:
    """Find all lines containing term, case-insensitively."""
    matches = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line_number, line in enumerate(f, start=1):
                if term.lower() in line.lower():
                    matches.append((line_number, line.rstrip()))
    except FileNotFoundError:
        logger.error("File not found: %s", path)
    except (PermissionError, OSError) as exc:
        logger.error("Could not search %s: %s", path, exc)
    return matches


def main() -> None:
    parser = argparse.ArgumentParser(description="Simple file utility")
    subparsers = parser.add_subparsers(dest="command", required=True)

    write_parser = subparsers.add_parser("write", help="Write text to a file")
    write_parser.add_argument("path")
    write_parser.add_argument("text")
    write_parser.add_argument("--append", action="store_true")

    read_parser = subparsers.add_parser("read", help="Print a file")
    read_parser.add_argument("path")

    search_parser = subparsers.add_parser("search", help="Search inside a file")
    search_parser.add_argument("path")
    search_parser.add_argument("term")

    args = parser.parse_args()

    if args.command == "write":
        sys.exit(0 if write_file(args.path, args.text, args.append) else 1)

    if args.command == "read":
        content = read_file(args.path)
        if content is None:
            sys.exit(1)
        print(content)
        sys.exit(0)

    if args.command == "search":
        matches = search_file(args.path, args.term)
        for line_number, line in matches:
            print(f"{line_number}: {line}")
        sys.exit(0 if matches else 1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("Cancelled by user")
        sys.exit(130)
    except Exception:
        logger.exception("Unexpected failure")
        sys.exit(1)