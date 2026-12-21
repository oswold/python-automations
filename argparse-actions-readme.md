# argparse Actions: A Practical Guide

A reference for the `action` parameter in Python's built-in `argparse` module.

`action` tells `argparse` how to process an option when it appears on the command line. It controls whether the option takes a value, stores `True`, appends to a list, counts occurrences, and so on.

No installation is required. `argparse` ships with Python.

---

## Table of Contents

- [Quick Reference](#quick-reference)
- [store](#store)
- [store_true](#store_true)
- [store_false](#store_false)
- [store_const](#store_const)
- [append](#append)
- [append_const](#append_const)
- [extend](#extend)
- [count](#count)
- [help](#help)
- [version](#version)
- [BooleanOptionalAction](#booleanoptionalaction)
- [Custom Actions](#custom-actions)
- [Related Settings](#related-settings)
- [Choosing the Right Action](#choosing-the-right-action)
- [Complete Example](#complete-example)

---

## Quick Reference

| Action | Takes a value? | Result |
|---|---|---|
| `store` | Yes | Stores the supplied value |
| `store_true` | No | Stores `True`; default is `False` |
| `store_false` | No | Stores `False`; default is `True` |
| `store_const` | No | Stores a fixed value |
| `append` | Yes | Appends each value to a list |
| `append_const` | No | Appends a fixed value each time the flag appears |
| `extend` | Yes, often multiple | Extends a list with each supplied item |
| `count` | No | Counts occurrences |
| `help` | No | Prints help and exits |
| `version` | No | Prints the version and exits |
| `BooleanOptionalAction` | No | Creates both `--flag` and `--no-flag` |

---

## store

The default action. It requires a value and stores it.

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--output", action="store")
args = parser.parse_args()
print(args.output)
```

```bash
python app.py --output report.txt
```

```text
report.txt
```

You normally omit `action="store"` because it is the default:

```python
parser.add_argument("--output")
```

Use `store` for options that carry data: file paths, hostnames, ports, environment names, or numeric settings.

---

## store_true

A boolean flag that takes no value. It stores `True` when present and defaults to `False`.

```python
parser.add_argument("--verbose", action="store_true")
```

```bash
python app.py --verbose
```

```python
print(args.verbose)  # True
```

Without the flag:

```bash
python app.py
```

```python
print(args.verbose)  # False
```

This is useful for switches that are off by default:

```python
parser.add_argument("--dry-run", action="store_true")
parser.add_argument("--force", action="store_true")
parser.add_argument("--debug", action="store_true")
```

The flag takes no value, so this is invalid:

```bash
python app.py --verbose yes
```

That leaves `yes` as an unexpected positional argument.

---

## store_false

The opposite of `store_true`. It stores `False` when the flag is present and defaults to `True`.

```python
parser.add_argument("--color", action="store_false", default=True)
```

```bash
python app.py --color
```

```python
print(args.color)  # False
```

This pattern is useful for features that are enabled by default and can be disabled:

```python
parser.add_argument("--cache", action="store_false", default=True)
parser.add_argument("--progress", action="store_false", default=True)
```

A flag named `--no-color` is often clearer than `--color` with `store_false`:

```python
parser.add_argument("--no-color", action="store_true")
```

---

## store_const

Stores a fixed value when the flag appears. The value is specified with `const`.

```python
parser.add_argument(
    "--fast",
    action="store_const",
    const="fast",
    default="normal",
    dest="mode",
)
```

```bash
python app.py --fast
```

```python
print(args.mode)  # "fast"
```

Without the flag:

```python
print(args.mode)  # "normal"
```

This is useful when a flag represents a named mode rather than a true/false value.

```python
parser.add_argument(
    "--production",
    action="store_const",
    const="prod",
    default="dev",
    dest="environment",
)
```

---

## append

Stores a list and adds each value to it. The option can be repeated.

```python
parser.add_argument("--tag", action="append")
```

```bash
python app.py --tag dev --tag prod --tag api
```

```python
print(args.tag)  # ["dev", "prod", "api"]
```

This is useful for labels, multiple input files, allowed hosts, or repeated key-value pairs.

```python
parser.add_argument("--env", action="append", default=[])
```

A common gotcha is using a mutable default such as `default=[]` incorrectly across multiple parser runs. For a single parse, it is fine. For reusable parsers, prefer `default=None` and create the list in your code.

```python
parser.add_argument("--env", action="append")
...
envs = args.env or []
```

---

## append_const

Appends a fixed value each time the flag appears. The value is specified with `const`.

```python
parser.add_argument(
    "-v",
    "--verbose",
    action="append_const",
    const="verbose",
    dest="features",
)
parser.add_argument(
    "--dry-run",
    action="append_const",
    const="dry-run",
    dest="features",
)
```

```bash
python app.py -v --dry-run
```

```python
print(args.features)  # ["verbose", "dry-run"]
```

This is useful for building a list of enabled features without requiring a value for each flag.

---

## extend

Extends a list with every item from a multi-value argument. It is typically combined with `nargs="+"` or `nargs="*"`.

```python
parser.add_argument("--files", nargs="+", action="extend")
```

```bash
python app.py --files a.txt b.txt c.txt
```

```python
print(args.files)  # ["a.txt", "b.txt", "c.txt"]
```

The difference from `append` is important:

```python
# append
parser.add_argument("--files", nargs="+", action="append")
# --files a.txt b.txt -> [["a.txt", "b.txt"]]

# extend
parser.add_argument("--files", nargs="+", action="extend")
# --files a.txt b.txt -> ["a.txt", "b.txt"]
```

Use `extend` when you want a flat list. Use `append` when each occurrence should remain a grouped sub-list.

---

## count

Counts how many times a flag appears.

```python
parser.add_argument("-v", "--verbose", action="count", default=0)
```

```bash
python app.py -vvv
```

```python
print(args.verbose)  # 3
```

This is the standard pattern for increasing verbosity:

```python
parser.add_argument("-v", "--verbose", action="count", default=0)
parser.add_argument("-q", "--quiet", action="count", default=0)
```

Then map the count to logging levels:

```python
import logging

levels = {
    0: logging.WARNING,
    1: logging.INFO,
    2: logging.DEBUG,
}
level = levels.get(args.verbose, logging.DEBUG)
logging.basicConfig(level=level)
```

`count` is also useful for repeated operations such as `-ddd`.

---

## help

Prints the help message and exits. `argparse` adds `-h` and `--help` automatically.

```python
parser.add_argument(
    "--help",
    action="help",
    help="Show this help message and exit",
)
```

You rarely need to add this manually. It is useful when you want a custom help flag or want to disable the default with `add_help=False`.

```python
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("-h", "--help", action="help")
```

---

## version

Prints a version string and exits.

```python
parser.add_argument(
    "--version",
    action="version",
    version="%(prog)s 1.2.0",
)
```

```bash
python app.py --version
```

```text
app.py 1.2.0
```

The `%(prog)s` placeholder is replaced with the program name.

You can also use `argparse`'s built-in version action with `version`:

```python
parser = argparse.ArgumentParser(prog="app", version="1.2.0")
```

---

## BooleanOptionalAction

Creates both a positive and a negative form of a boolean flag.

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--color", action=argparse.BooleanOptionalAction)
args = parser.parse_args()
```

It automatically supports:

```bash
python app.py --color
python app.py --no-color
```

```python
print(args.color)  # True or False
```

This is clearer than `store_true` when users need to override a default in both directions.

```python
parser.add_argument(
    "--cache",
    action=argparse.BooleanOptionalAction,
    default=True,
)
```

```bash
python app.py --no-cache
```

```python
print(args.cache)  # False
```

`BooleanOptionalAction` is available in Python 3.9 and later.

---

## Custom Actions

You can create your own action by subclassing `argparse.Action`.

```python
import argparse


class UppercaseAction(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        setattr(namespace, self.dest, values.upper())


parser = argparse.ArgumentParser()
parser.add_argument("--name", action=UppercaseAction)
args = parser.parse_args()
print(args.name)
```

```bash
python app.py --name alice
```

```text
ALICE
```

Custom actions are useful for validation, transformation, or side effects. Keep them small and predictable; complex business logic usually belongs in the main program, not in the parser.

---

## Related Settings

These are not actions, but they are commonly used alongside `action`.

| Setting | Purpose | Example |
|---|---|---|
| `type` | Converts the value | `type=int` |
| `choices` | Restricts allowed values | `choices=["dev", "prod"]` |
| `default` | Value when the option is omitted | `default="dev"` |
| `required` | Makes the option mandatory | `required=True` |
| `nargs` | Number of values | `nargs="+"` |
| `dest` | Attribute name in the namespace | `dest="environment"` |
| `metavar` | Name shown in help output | `metavar="ENV"` |
| `help` | Description in help output | `help="Deployment environment"` |

### type

```python
parser.add_argument("--port", type=int, default=8080)
```

```bash
python app.py --port 9090
```

`args.port` is an integer, not a string.

### choices

```python
parser.add_argument(
    "--env",
    choices=["dev", "staging", "prod"],
    default="dev",
)
```

An invalid value produces an error and exits with status `2`.

### nargs

```python
parser.add_argument("--files", nargs="+")
```

```bash
python app.py --files a.txt b.txt
```

`args.files` is `["a.txt", "b.txt"]`.

Common values:

| `nargs` | Meaning |
|---|---|
| `"?"` | Zero or one value |
| `"*"` | Zero or more values |
| `"+"` | One or more values |
| `2` | Exactly two values |

### required

```python
parser.add_argument("--token", required=True)
```

Use this sparingly for options. Positional arguments are usually a better fit for mandatory input.

---

## Choosing the Right Action

| If you need... | Use |
|---|---|
| A normal option with a value | `store` or omit `action` |
| An on/off switch, off by default | `store_true` |
| An on/off switch, on by default | `store_false` |
| A flag that selects a fixed mode | `store_const` |
| A repeatable option that collects values | `append` |
| A flag that adds a fixed item to a list | `append_const` |
| A flat list from multiple values | `extend` |
| A verbosity counter | `count` |
| Both `--flag` and `--no-flag` | `BooleanOptionalAction` |
| Custom validation or transformation | Subclass `argparse.Action` |

A simple rule:

- Boolean decision: `store_true`, `store_false`, or `BooleanOptionalAction`.
- Carries data: `store`.
- Repeated data: `append` or `extend`.
- Repetition count: `count`.
- Fixed named mode: `store_const`.

---

## Complete Example

```python
import argparse
import logging


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="filetool",
        description="A small file utility",
    )

    parser.add_argument(
        "--verbose",
        "-v",
        action="count",
        default=0,
        help="Increase verbosity (-v, -vv, -vvv)",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without changing files",
    )

    parser.add_argument(
        "--color",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Enable or disable colored output",
    )

    parser.add_argument(
        "--tag",
        action="append",
        help="Add a tag; may be repeated",
    )

    parser.add_argument(
        "--files",
        nargs="+",
        action="extend",
        help="One or more input files",
    )

    parser.add_argument(
        "--mode",
        choices=["read", "write", "search"],
        default="read",
        help="Operation mode",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    levels = {
        0: logging.WARNING,
        1: logging.INFO,
        2: logging.DEBUG,
    }
    logging.basicConfig(level=levels.get(args.verbose, logging.DEBUG))

    logging.info("Mode: %s", args.mode)
    logging.info("Files: %s", args.files)
    logging.info("Tags: %s", args.tag)
    logging.info("Color: %s", args.color)
    logging.info("Dry run: %s", args.dry_run)


if __name__ == "__main__":
    main()
```

Run it:

```bash
python filetool.py \
  --mode search \
  --files app.log error.log \
  --tag prod \
  --tag api \
  --no-color \
  -vv \
  --dry-run
```

Expected namespace values:

```text
mode      = "search"
files     = ["app.log", "error.log"]
tag       = ["prod", "api"]
color     = False
verbose   = 2
dry_run   = True
```

---

## Summary

`action` is the switch that determines how `argparse` handles an option:

- `store` for values.
- `store_true` and `store_false` for boolean flags.
- `append` and `extend` for lists.
- `count` for repetition.
- `store_const` and `append_const` for fixed values.
- `BooleanOptionalAction` for explicit positive and negative flags.

Choose the action that matches the shape of the data, and keep validation and business logic outside the parser where possible.
