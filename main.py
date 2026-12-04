"""error-has-a-manager entry: writes the one-sentence office joke to a text file.

The line is written exactly as given, with no trailing newline, and the
result is read back and checked byte-for-byte before the program exits.
Only the Python standard library is used.
"""

import argparse
import hashlib
import sys
from pathlib import Path

LINE = "IT closed my ticket as \"user error.\" The user was IT. The error is still open, but now it has a manager."

MIN_LENGTH = 1
MAX_LENGTH = 200
DEFAULT_OUT = Path("/output/entry.txt")


def validate_line(line: str) -> bytes:
    """Check the entry line and return its UTF-8 encoding."""
    length = len(line)
    if not MIN_LENGTH <= length <= MAX_LENGTH:
        raise ValueError(
            f"line length {length} is outside the {MIN_LENGTH}-{MAX_LENGTH} range"
        )
    if line != line.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must not contain a newline")
    return line.encode("utf-8")


def sha256_hex(data: bytes) -> str:
    """Return the SHA-256 hex digest of ``data``."""
    return hashlib.sha256(data).hexdigest()


def check_entry(out: Path) -> None:
    """Verify an existing file at ``out`` holds exactly LINE, without rewriting."""
    expected = validate_line(LINE)
    actual = out.read_bytes()
    if actual != expected:
        raise RuntimeError(
            f"check failed: {out} holds {len(actual)} bytes, expected {len(expected)}"
        )
    print(f"OK: {out} holds {len(actual)} bytes ({len(LINE)} characters), "
          f"sha256={sha256_hex(actual)}")


def write_entry(out: Path) -> None:
    """Write LINE to ``out`` and verify the file's bytes match exactly."""
    expected = validate_line(LINE)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(expected)

    actual = out.read_bytes()
    if actual != expected:
        raise RuntimeError(
            f"verification failed: wrote {len(actual)} bytes, expected {len(expected)}"
        )
    print(f"Wrote {len(actual)} bytes ({len(LINE)} characters) to {out}, "
          f"sha256={sha256_hex(actual)}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Write the one-sentence-office-joke entry line to a text file."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help=f"output path (default: {DEFAULT_OUT})",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the existing output file instead of writing it",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.check:
        check_entry(args.out)
    else:
        write_entry(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
