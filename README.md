# xaqip

Lint-style split archive checks for archives, implemented in Python with zero dependencies.

Split archive checks for archives (python, single file, no dependencies)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about split archive
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/tahuq/xaqip/releases) and [wiki](https://github.com/tahuq/xaqip/wiki)

## The problem

Edge cases drive this project. Example one: the central directory at the end of a zip is the authoritative index. Example two: entries with ../ in the name can write outside the target directory (zip slip).

## Setup

```sh
pip install git+https://github.com/tahuq/xaqip
```

Zero dependencies; requires Python 3.10 or newer.

## Quick start

```sh
python3 src/main.py sample.zip
```

From code:

```python
from main import run

code = run(["--json", "sample.zip"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## Command-line options

| Option | Effect |
|---|---|
| `--no-output` | only the exit status matters |
| `--from-stdin` | take input on standard input |
| `--json` | emit a JSON array of findings |

## Checks

- Timestamps in zip have two-second resolution and no time zone.
- A small archive can expand to a huge size (decompression bombs).
- ZIP file names have no fixed encoding unless the UTF-8 flag is set.
- Tar stores Unix permissions and owners that zip usually does not.

## Common questions

**CI friendly?**
Yes; exit status plus optional JSON.

**Large inputs?**
It reads entrys incrementally, so memory use stays low.


## Not supported

No automatic repair of broken entrys; they are listed instead.

## Reporting issues

Please paste the exact input; most bugs are edge cases.

## Reference

The central directory at the end of a zip is the authoritative index. Entries with ../ in the name can write outside the target directory (zip slip). Timestamps in zip have two-second resolution and no time zone. A small archive can expand to a huge size (decompression bombs). ZIP file names have no fixed encoding unless the UTF-8 flag is set. Tar stores Unix permissions and owners that zip usually does not.

## Example run

```
[WARN] xaqip entry=1 the central directory at the end of a zip is the authoritati
[FIXABLE] xaqip entry=2 entries with ../ in the name can write outside the target di
[OK] xaqip entry=3 timestamps in zip have two-second resolution and no time zon
[FIXABLE] xaqip entry=4 a small archive can expand to a huge size (decompression bom
[WARN] xaqip entry=5 ZIP file names have no fixed encoding unless the UTF-8 flag 
[OK] xaqip entry=6 tar stores Unix permissions and owners that zip usually does
[OK] xaqip entry=7 the central directory at the end of a zip is the authoritati
[FIXABLE] xaqip entry=8 entries with ../ in the name can write outside the target di
[OK] xaqip entry=9 timestamps in zip have two-second resolution and no time zon
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Unclear input is flagged rather than interpreted. Fails closed; options open it up. Results on stdout, errors on stderr.

## Releases

- 0.1.0 published as a GitHub release.
