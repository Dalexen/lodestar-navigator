#!/usr/bin/env python3
"""check-comments.py: fails if any line of code in this project has no comment.

A line passes if it has its own comment, or if the line above it is a comment.
Lines holding only closing brackets and lines inside multi-line text are skipped.
"""

import pathlib  # Handles file paths.
import re  # Finds comments with patterns.
import sys  # Reports failure to the shell.

ROOT = pathlib.Path(__file__).resolve().parent.parent  # Top folder of this project.
HASH = r"(^|\s)#"  # Comment style of shell, Python and settings files.
SLASH = r"//|/\*|\*/|^\s*\*"  # Comment style of Swift, JavaScript and CSS.
MARKUP = r"<!--|-->"  # Comment style of HTML and SVG.
STYLES = {".py": HASH, ".sh": HASH, "": HASH, ".ftl": HASH, ".properties": HASH, ".yml": HASH,  # Files that use #.
          ".swift": SLASH + "|///", ".js": SLASH, ".css": SLASH,  # Files that use slashes.
          ".html": MARKUP, ".xhtml": MARKUP, ".svg": MARKUP}  # Files that use markup comments.
SKIP = {"LICENSE", ".gitignore"}  # Files that are not code.


def missing(path, pattern):
    """Returns the numbers of the lines that have no comment."""
    result = []  # Collects the line numbers.
    previous = False  # True if the line above was only a comment.
    quoted = False  # True inside a multi-line Python string.
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):  # Read the file line by line.
        text = line.strip()  # Ignore the indentation.
        marks = text.count('"""') + text.count("'''") if path.suffix == ".py" else 0  # Count the triple quotes.
        inside = quoted or marks > 0  # Is this line part of multi-line text?
        quoted ^= marks % 2 == 1  # An odd count opens or closes the text.
        has = re.search(pattern, text) is not None  # Does the line hold a comment?
        plain = not text or inside or re.fullmatch(r"[\])}>;,]+", text)  # Lines with nothing to explain.
        if not (plain or has or previous or text.startswith(("def ", "func "))):  # Functions are explained by the text beside them.
            result.append(number)  # Remember the bare line.
        previous = has and re.match(pattern, text) is not None  # Let a comment cover the line below it.
    return result  # Hand the list back.


failed = False  # Becomes true when any file has a bare line.
for path in sorted(ROOT.rglob("*")):  # Look at every file.
    parts = path.relative_to(ROOT).parts  # Folder names on the way to the file.
    if not path.is_file() or path.name in SKIP or parts[0] in (".git", "dist"):  # Skip folders, Git data and built apps.
        continue  # Go to the next file.
    if path.suffix not in STYLES:  # Pictures and documents have no code comments.
        continue  # Go to the next file.
    for number in missing(path, STYLES[path.suffix]):  # Go through the bare lines.
        print(f"{path.relative_to(ROOT)}:{number}: no comment")  # Name the place.
        failed = True  # Remember the problem.
print("Some lines need comments." if failed else "Every line of code is commented.")  # Sum up.
sys.exit(1 if failed else 0)  # Tell the shell whether it passed.
