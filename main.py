"""Read, edit, and summarize records in a text log."""

import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

LEVELS = ("ERROR", "INFO", "WARNING", "DEBUG")
SAMPLE = (
    "2026-12-01 09:00:00 INFO App started\n"
    "2026-12-01 09:05:00 WARNING Disk space is low\n"
    "2026-12-02 10:00:00 ERROR Database connection failed\n"
)
MENU = """
1. Add a record
2. Read the main log
3. Read the main log and a second file
4. Edit a record by line number
5. Count records on a date
6. Show dates with the most errors
7. Export errors to ERROR.log
0. Exit"""


def read_line(prompt=""):
    while True:
        print(prompt, end="", flush=True)
        line = sys.stdin.buffer.readline()
        if not line:
            raise EOFError
        try:
            return line.decode(sys.stdin.encoding or "utf-8").rstrip("\r\n")
        except UnicodeDecodeError:
            print("Invalid text encoding. Enter the line again.")


def replace_text(path, text):
    # Finish writing a temporary sibling before replacing the original.
    staged = NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(staged.name)
    try:
        with staged:
            staged.write(text.encode("utf-8"))
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def parse(line):
    parts = line.split(maxsplit=3)
    if len(parts) != 4:
        raise ValueError("Expected date, time, level, and message.")
    day, clock, level, _ = parts
    stamp = datetime.strptime(f"{day} {clock}", "%Y-%m-%d %H:%M:%S")
    if stamp.isoformat(sep=" ") != f"{day} {clock}":
        raise ValueError("Use YYYY-MM-DD HH:MM:SS.")
    if level not in LEVELS:
        raise ValueError("Choose ERROR, INFO, WARNING, or DEBUG.")
    return day, level


def read_log(path):
    with path.open(encoding="utf-8", newline="") as file:
        lines = file.readlines()
    entries = []
    bad = False
    for number, line in enumerate(lines, start=1):
        if line.strip():
            try:
                day, level = parse(line)
            except ValueError as error:
                print(f"Line {number}: {error}")
                bad = True
            else:
                entries.append((number, day, level, line.strip()))
    return lines, entries, bad


def show_log(path, entries):
    print(f"\n{path}")
    if not entries:
        print("No valid records.")
    for number, _, _, line in entries:
        print(f"{number}. {line}")


def new_record():
    line = read_line("Record (YYYY-MM-DD HH:MM:SS LEVEL MESSAGE): ").strip()
    parse(line)
    return line + "\n"


def use_log(path, choice):
    if choice == "1":
        new = new_record()
        # Insert a separator when an existing file has no final newline.
        with path.open("a+b") as file:
            if file.tell():
                file.seek(-1, 2)
                if file.read(1) != b"\n":
                    file.write(b"\n")
            file.write(new.encode("utf-8"))
        print("Record added.")
        return
    lines, entries, bad = read_log(path)
    if choice in ("2", "3"):
        show_log(path, entries)
        if choice == "3":
            second = Path(read_line("Second log path: ").strip()).expanduser()
            _, second_entries, _ = read_log(second)
            show_log(second, second_entries)
    elif choice == "4":
        if bad:
            print("Fix invalid lines before editing this file.")
            return
        number = int(read_line("Line number: "))
        if number not in {entry[0] for entry in entries}:
            print("Choose the line number of a valid record.")
            return
        lines[number - 1] = new_record()
        replace_text(path, "".join(lines))
        print("Record updated.")
    elif choice == "5":
        day = read_line("Date (YYYY-MM-DD): ").strip()
        parse(f"{day} 00:00:00 INFO date")
        counts = Counter(level for _, when, level, _ in entries if when == day)
        for level in LEVELS:
            print(f"{level}: {counts[level]}")
        print(f"TOTAL: {sum(counts.values())}")
    elif choice == "6":
        counts = Counter(day for _, day, level, _ in entries if level == "ERROR")
        if counts:
            peak = max(counts.values())
            days = sorted(day for day, count in counts.items() if count == peak)
            print(f"Most errors ({peak}): {', '.join(days)}")
        else:
            print("No ERROR records.")
    elif choice == "7":
        output = Path("ERROR.log")
        if output.exists() and output.samefile(path):
            print("The main log and ERROR.log are the same file.")
            return
        errors = [line for _, _, level, line in entries if level == "ERROR"]
        replace_text(output, "".join(line + "\n" for line in errors))
        print(f"Exported {len(errors)} ERROR records to {output}.")


def main():
    path = Path(read_line("Main log path [app.log]: ").strip() or "app.log").expanduser()
    try:
        with path.open("x", encoding="utf-8") as file:
            file.write(SAMPLE)
    except FileExistsError:
        pass

    while True:
        print(MENU)
        choice = read_line("Choose 0–7: ").strip()
        if choice == "0":
            print("Goodbye!")
            return
        if choice not in ("1", "2", "3", "4", "5", "6", "7"):
            print("Choose a number from 0 to 7.")
            continue
        try:
            use_log(path, choice)
        except UnicodeError:
            print("This log could not be read or saved as UTF-8.")
        except ValueError as error:
            print(f"Invalid log input: {error}")
        except OSError as error:
            print(f"File operation failed: {error}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
    except OSError as error:
        print(f"Unable to open the main log: {error}")
