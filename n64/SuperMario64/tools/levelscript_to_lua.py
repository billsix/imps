#!/usr/bin/env python3
"""Turn a level's ``script.c`` into a Lua data file, and check the trip back to C.

Part of the pilot in github.com/billsix/imps
``tasks/mario64-rom-data-to-open-formats.md``. ``tools/levelscript_to_c.lua`` turns the
Lua file back into C; ``check`` proves that C is token-identical to the original (the
same tokens once comments and whitespace are gone), so the compiler sees the same
program. Alignment and the ``/*label*/`` comments are presentation: the labels become
the Lua field names and the generator writes them back.

Usage, from ``n64/SuperMario64/``::

    python3 tools/levelscript_to_lua.py export Ghostship/levels/bob/script.c OUT/bob.lua
    lua tools/levelscript_to_c.lua OUT/bob.lua > OUT/script.c
    python3 tools/levelscript_to_lua.py check Ghostship/levels/bob/script.c OUT/script.c

In the Lua file each script is ``{ name = ..., static = ..., commands = { ... } }``; a
command is ``{ "MACRO", { "label", value, ... }, ... }``, one group per ``/*label*/``,
with ``""`` as the label of arguments that have none. A decimal integer becomes a Lua
number; anything else (hex, a symbol, an expression) stays a string of C. A preprocessor
or comment line inside a script becomes ``{ raw = "..." }``, and text between scripts
(comments, forward declarations) becomes a ``{ raw = "..." }`` entry in ``scripts``.
"""

import pathlib
import re
import sys

# ARRAY: a level-script array head, e.g. "static const LevelScript level_main[]
# = {" (group 2 the name). LABEL: a "/*name*/" label comment (group 1 the name).
# TOKEN: one token: a hex number, a word, "<<", ">>" or any other single
# character. INTEGER: an optionally negative decimal integer.
ARRAY: re.Pattern[str] = re.compile(r"^(static )?const LevelScript (\w+)\[\] = \{$")
LABEL: re.Pattern[str] = re.compile(r"/\*(\w+)\*/")
TOKEN: re.Pattern[str] = re.compile(r"0[xX][0-9a-fA-F]+|\w+|<<|>>|\S")
INTEGER: re.Pattern[str] = re.compile(r"-?[0-9]+")


def split_arguments(text: str) -> list[str]:
    """Split a macro's argument text on top-level commas.

    Args:
        text: The text between the macro's parentheses.

    Returns:
        Each argument, stripped; empty when there are none.
    """
    depth: int = 0
    current: list[str] = []
    found: list[str] = []
    for char in text:
        match char:
            case "(":
                depth += 1
            case ")":
                depth -= 1
            case "," if depth == 0:
                found.append("".join(current).strip())
                current = []
                continue
            case _:
                pass
        current.append(char)
    tail: str = "".join(current).strip()
    return [*found, tail] if tail or found else []


def lua_string(text: str) -> str:
    """Quote text as a Lua string literal.

    Args:
        text: Any text without newlines.

    Returns:
        The quoted literal.
    """
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def lua_value(argument: str) -> str:
    """Write one C argument as a Lua value.

    Args:
        argument: The argument's C text, with no label.

    Returns:
        A Lua number for a decimal integer, else a quoted string.
    """
    if INTEGER.fullmatch(argument):
        return argument
    return lua_string(argument)


def command_to_lua(line: str) -> str:
    """Write one ``MACRO(args),`` line as a Lua command table.

    Args:
        line: The stripped source line.

    Returns:
        The command as Lua.
    """
    macro, _, rest = line.partition("(")
    groups: list[list[str]] = []
    label: str = ""
    for argument in split_arguments(rest.rstrip(",").removesuffix(")")):
        found: re.Match[str] | None = LABEL.match(argument)
        if found:
            label = found.group(1)
            argument = argument[found.end() :].strip()
            groups.append([f'"{label}"'])
        elif not groups:
            groups.append(['""'])
        groups[-1].append(lua_value(argument))
    body: str = "".join(f", {{ {', '.join(group)} }}" for group in groups)
    return f'{{ "{macro.strip()}"{body} }}'


def export(source: pathlib.Path, out: pathlib.Path) -> None:
    """Write a level script file as Lua.

    Args:
        source: The level's ``script.c``.
        out: The Lua file to write (outside the repository).
    """
    preamble: list[str] = []
    scripts: list[str] = []
    current: list[str] | None = None
    for raw in source.read_text().splitlines():
        line: str = raw.strip()
        header: re.Match[str] | None = ARRAY.match(line)
        if header:
            current = []
            static: str = "true" if header.group(1) else "false"
            scripts.append(
                f'  {{ name = "{header.group(2)}", static = {static}, commands = {{\n'
            )
        elif current is not None and line == "};":
            scripts[-1] += (
                "".join(f"    {command},\n" for command in current) + "  } },\n"
            )
            current = None
        elif current is not None:
            if line.startswith(("#", "//")):
                current.append(f"{{ raw = {lua_string(line)} }}")
            elif line:
                current.append(command_to_lua(line))
        elif not scripts:
            preamble.append(raw)
        elif line:
            scripts.append(f"  {{ raw = {lua_string(raw)} }},\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        "-- Level script data, from " + source.as_posix() + ".\n"
        "return {\n  preamble = [==[\n" + "\n".join(preamble).rstrip("\n") + "\n]==],\n"
        "  scripts = {\n" + "".join(scripts) + "  },\n}\n",
    )


def tokens(text: str) -> list[str]:
    """Return C's tokens with comments and whitespace removed.

    Args:
        text: C source.

    Returns:
        The token sequence.
    """
    # Comments, /* ... */ (over lines) and // to the end of the line, become a space.
    without: str = re.sub(r"/\*.*?\*/|//[^\n]*", " ", text, flags=re.DOTALL)
    return TOKEN.findall(without)


def check(original: pathlib.Path, regenerated: pathlib.Path) -> int:
    """Compare two C files token by token.

    Args:
        original: The level's ``script.c``.
        regenerated: The C the Lua generator wrote.

    Returns:
        0 when the token sequences are identical, else 1.
    """
    before: list[str] = tokens(original.read_text())
    after: list[str] = tokens(regenerated.read_text())
    if before == after:
        print(f"token-identical: {len(before)} tokens")
        return 0
    first: int = next(
        (i for i, (a, b) in enumerate(zip(before, after, strict=False)) if a != b),
        min(len(before), len(after)),
    )
    print(
        f"DIFFERS at token {first}: "
        f"{before[first : first + 8]} vs {after[first : first + 8]}",
    )
    return 1


def main(argv: list[str]) -> int:
    """Dispatch ``export`` or ``check``.

    Args:
        argv: The command-line arguments after the program name.

    Returns:
        The exit status.
    """
    match argv:
        case ["export", source, out]:
            export(pathlib.Path(source), pathlib.Path(out))
            return 0
        case ["check", original, regenerated]:
            return check(pathlib.Path(original), pathlib.Path(regenerated))
        case _:
            print(__doc__)
            return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
