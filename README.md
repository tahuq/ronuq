# ronuq

ronuq exists because rtl map on locale identifiers kept going wrong in our scripts.

Rtl map checks for locale identifiers (python, single file, no dependencies)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about rtl map
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/tahuq/ronuq/releases) and [wiki](https://github.com/tahuq/ronuq/wiki)

## Setup

```sh
pip install git+https://github.com/tahuq/ronuq
```

Zero dependencies; requires Python 3.10 or newer.

## Quick start

```sh
python -m ronuq sample.locale
```

From code:

```python
from main import run

code = run(["--stop", "sample.locale"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## Command-line options

| Option | Effect |
|---|---|
| `--stop` | halt after the first failing check |
| `--from-stdin` | take input on standard input |
| `--json` | emit a JSON array of findings |
| `--no-output` | only the exit status matters |
| `--first N` | check only the first N locales |

## The problem

Edge cases drive this project. Example one: sorting order depends on locale, not on code point order. Example two: script subtags like zh-Hant matter more than region for Chinese.

## Checks

- Plural rules vary: some languages have six plural forms.
- BCP 47 tags use hyphens while POSIX locales use underscores.
- Number formatting swaps comma and period between locales.

## Common questions

**Large inputs?**
It reads locales incrementally, so memory use stays low.

**Does it touch the original locale identifiers?**
Never. Fixes, if requested, go to a new file.


## Reporting issues

Open an issue with the smallest locale that shows the problem.

## Reference

Sorting order depends on locale, not on code point order. Script subtags like zh-Hant matter more than region for Chinese. Plural rules vary: some languages have six plural forms. BCP 47 tags use hyphens while POSIX locales use underscores. Number formatting swaps comma and period between locales. Fallback chains decide what a user sees when a translation is missing.

## Example run

```
[FIXABLE] ronuq locale=1 sorting order depends on locale, not on code point order
[WARN] ronuq locale=2 script subtags like zh-Hant matter more than region for Chin
[OK] ronuq locale=3 plural rules vary: some languages have six plural forms
[OK] ronuq locale=4 BCP 47 tags use hyphens while POSIX locales use underscores
[FIXABLE] ronuq locale=5 number formatting swaps comma and period between locales
[WARN] ronuq locale=6 fallback chains decide what a user sees when a translation i
[OK] ronuq locale=7 sorting order depends on locale, not on code point order
[WARN] ronuq locale=8 script subtags like zh-Hant matter more than region for Chin
[WARN] ronuq locale=9 plural rules vary: some languages have six plural forms
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Results on stdout, errors on stderr. Everything is a command-line option. Stable ordering of results.

## Releases

- 0.1.0 published as a GitHub release.
