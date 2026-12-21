# How to use it
bash
```
python filetool.py write notes.txt "Deployment started"
python filetool.py write notes.txt "Second line" --append
python filetool.py read notes.txt
python filetool.py search notes.txt "deploy"
```
The search is case-insensitive, so deploy will match Deployment. If nothing matches, the script exits with code 1, which is useful in automation because a CI/CD pipeline can detect the failure automatically.

## Key concepts explained
Exception handling with try and except
A try block contains code that might fail. The matching except block decides what to do when a specific error occurs.

python
```
try:
    with open("config.txt", "r", encoding="utf-8") as f:
        data = f.read()
except FileNotFoundError:
    print("The file does not exist")
except PermissionError:
    print("You do not have permission to read this file")
Catch specific exceptions first, because a bare except: hides real bugs. If you need cleanup code that always runs, add finally; if you need code that runs only when no exception occurred, add else.
```

python
```
try:
    value = int("42")
except ValueError:
    print("Not a number")
else:
    print("Conversion succeeded")
finally:
    print("This always runs")
```

## Reading and writing files
Using with open(...) is the preferred pattern because it closes the file automatically, even when an exception occurs. The main modes are:

Mode	Behaviour
"r"	Read an existing file
"w"	Write, overwriting the file or creating it
"a"	Append to the end of the file
"x"	Create a new file, fail if it already exists
The encoding="utf-8" argument avoids platform-dependent text decoding problems.

## Searching inside a file
Reading the file line by line keeps memory usage low, which matters for large logs. enumerate(f, start=1) gives you the line number while iterating.

python
```
with open("app.log", "r", encoding="utf-8") as f:
    for number, line in enumerate(f, start=1):
        if "ERROR" in line:
            print(number, line.strip())
```
For more advanced matching, use the re module for regular expressions.

## Concepts used in real DevOps automation scripts
- Real automation scripts are designed to run unattended, repeatedly, and safely. The important patterns are:

- Command-line arguments with argparse so the script can be configured without editing code, and so --help works automatically.

- Logging instead of print with timestamps and severity levels, so failures can be traced in CI logs or centralized logging systems.

- Meaningful exit codes such as 0 for success, 1 for a handled failure, and 130 for Ctrl+C, so pipelines know whether to continue or stop.

- Specific exception handling, catching expected failures such as missing files or permission errors while allowing unexpected bugs to surface.

- Idempotency, meaning the script can run twice without causing duplicate or damaging changes. Writing the same config file is idempotent; appending the same line twice is not.

- Dry-run mode with a --dry-run flag that prints what would happen without changing anything.

- Configuration through environment variables rather than hardcoded paths, credentials, or hostnames.

- Secrets management, keeping passwords and API keys out of source code and reading them from a vault or environment at runtime.

- Subprocess calls with check=True so a failed shell command raises an exception instead of being silently ignored.

- Timeouts and retries for network calls and external commands, so a hung service does not hang the whole pipeline.

- Atomic file writes for critical configuration: write to a temporary file, then replace the original with os.replace().

- Structured formats such as JSON, YAML, or CSV when the output will be consumed by another tool.

A typical DevOps subprocess pattern looks like this:

python
```
import subprocess

try:
    result = subprocess.run(
        ["systemctl", "is-active", "nginx"],
        capture_output=True,
        text=True,
        timeout=10,
        check=True,
    )
    print(result.stdout.strip())
except subprocess.CalledProcessError as exc:
    print(f"Command failed with exit code {exc.returncode}")
except subprocess.TimeoutExpired:
    print("Command took too long")
```

This combination of clear errors, logging, exit codes, and safe file handling is what turns a small Python script into something reliable enough for production automation

## Where pathlib is used
In the script you were given, from pathlib import Path is imported but not actually used. It is an unnecessary import and can be removed.

pathlib becomes useful when you want cleaner path handling:

python
```
from pathlib import Path

path = Path("logs") / "app.log"
print(path.exists())
print(path.parent)
path.parent.mkdir(parents=True, exist_ok=True)
```

It replaces string concatenation and many os.path calls with readable Path objects.

What Path("logs") means
Path("logs") is a relative path. Python resolves it against the process's current working directory, not the directory containing the Python script.

If you run the script from /home/user/project, then Path("logs") means /home/user/project/logs. If cron or systemd runs the same script from /, it means /logs.

That difference is a common source of "it works in my terminal but not in cron" bugs.

To make the path relative to the script file itself:

python
```
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "app.log"
```

__file__ is the script's path, .resolve() makes it absolute, and .parent gives the containing directory. This is the safer choice for automation scripts.

What path.parent.mkdir(parents=True, exist_ok=True) does
Suppose you have:

python
```
path = Path("logs/2026/12/app.log")
path.parent.mkdir(parents=True, exist_ok=True)
```
path.parent is logs/2026/12. The mkdir() call creates that directory.

parents=True creates any missing parent directories too. If logs and logs/2026 do not exist, they are created along with logs/2026/12.

exist_ok=True means "do not raise an error if the directory already exists." Without it, a second run would raise FileExistsError.

It creates directories, not the file. The file app.log is still created later by open(..., "w") or by the atomic write function.

A compact version for a log directory is:

python
```
log_dir = Path(__file__).resolve().parent / "logs"
log_dir.mkdir(parents=True, exist_ok=True)
```
This is effectively the Python equivalent of mkdir -p logs.

## Subprocess output and errors
By default, subprocess.run() does not raise an exception when a command exits with a non-zero status. It returns a CompletedProcess object with a returncode attribute, and if you do not inspect that attribute, the failure is effectively ignored.

python
```
result = subprocess.run(["aws", "s3", "ls", "s3://missing-bucket"])
print(result.returncode)  # non-zero, but no exception
```

With check=True, a non-zero exit code raises subprocess.CalledProcessError:

python
```
subprocess.run(
    ["aws", "s3", "ls", "s3://missing-bucket"],
    check=True,
)
```

Output is a separate matter. By default, the child process inherits the parent's standard output and standard error, so the AWS CLI's output and error messages appear in your terminal. If you add capture_output=True, the output is captured instead of printed:

python
```
result = subprocess.run(
    ["aws", "s3", "ls"],
    capture_output=True,
    text=True,
    check=True,
)
print(result.stdout)
```
So the four behaviours are independent:

## Setting	Effect
Default	Output goes to the terminal
capture_output=True	Output is stored in stdout and stderr
Default, non-zero exit	No exception; inspect returncode yourself
check=True, non-zero exit	Raises CalledProcessError
If you want both captured output and an exception on failure, combine both options. Also note that check=True does not catch a command that does not exist. A missing executable raises FileNotFoundError, so production scripts often catch both.

python
```
try:
    subprocess.run(["aws", "s3", "ls"], check=True)
except FileNotFoundError:
    logger.error("AWS CLI is not installed")
except subprocess.CalledProcessError as exc:
    logger.error("AWS command failed with code %s", exc.returncode)
```

## Does re reduce memory usage?
No. The re module does not make file reading more memory-efficient. Memory usage is controlled by how much of the file you load at once.

### Reading a file this way loads one line at a time:

python
```
with open("app.log", encoding="utf-8") as f:
    for line in f:
        if "ERROR" in line:
            print(line)
```

Only the current line is held in memory, so a 10 GB file does not require 10 GB of RAM.

### Using re on each line keeps the same low memory profile:

python
```
import re

pattern = re.compile(r"ERROR|CRITICAL")

with open("app.log", encoding="utf-8") as f:
    for line in f:
        if pattern.search(line):
            print(line)
```
The regex is applied to one line at a time, so memory stays flat. But this is because of the line-by-line loop, not because of re.

### The memory-heavy version is this:

python
```
content = f.read()
matches = re.findall(pattern, content)
```
That loads the entire file into memory before matching. A large file can cause a MemoryError, regardless of whether you use re or a plain string search.

Use re when you need pattern matching, such as matching timestamps, IP addresses, or optional words. Use the simpler in operator when you only need a literal substring, because it is easier to read and usually faster for simple searches. Either way, process the file line by line if memory matters.

## When another service already has the file open
The result depends on the operating system and how the other service opened the file.

On Windows, a file can be opened with sharing restrictions. If another process holds it exclusively, Python commonly raises:

python
```
PermissionError: [WinError 32] The process cannot access the file because it is being used by another process
```
This is a subclass of OSError, so both of these catch it:

python
```
try:
    with open("shared.log", "a", encoding="utf-8") as f:
        f.write("new line\n")
except PermissionError as exc:
    logger.error("File is locked: %s", exc)
except OSError as exc:
    logger.error("Filesystem error: %s", exc)
```

### On Linux and macOS, the usual behaviour is different. Unix does not enforce mandatory file locks for ordinary open() calls, so your script can usually open a file another process is using. Instead of an immediate error, you may see:

A partially written line if the other service is writing at the same time.

Unexpectedly truncated content if the other service is rewriting the file.

An incomplete JSON or CSV parse, leading to JSONDecodeError or a parsing error.

A UnicodeDecodeError if you catch the file midway through a multi-byte character.

No problem at all, because Unix allows multiple readers.

### If the other service uses an advisory lock such as flock, Python will still open the file unless your script also checks that lock. Advisory locks only work when both programs cooperate.

For automation, the safer patterns are:

Retry with a short delay instead of failing immediately.

Read a copy or snapshot rather than the live file.

Have the writer use atomic replacement: write to a temporary file, then os.replace() it.

Use a lock file or database queue to coordinate access.

Avoid deleting or renaming a file on Windows while another process has it open.

A simple retry looks like this:

python
```
import time

def open_with_retry(path, mode="r", attempts=5, delay=1):
    for attempt in range(1, attempts + 1):
        try:
            return open(path, mode, encoding="utf-8")
        except PermissionError:
            if attempt == attempts:
                raise
            logger.warning("File busy, retrying (%s/%s)", attempt, attempts)
            time.sleep(delay)
```
Be careful with the returned file object: the caller still needs to close it with a with block. For production scripts, a context manager or a small helper that performs the whole read inside the retry loop is usually cleaner.