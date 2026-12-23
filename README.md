# boraj

boraj checks crontab files for fields outside their allowed range: a small Python CLI tool with no dependencies that exits non-zero when it finds any.

Reads crontab lines and reports minute, hour, day, month and weekday values outside their ranges.

## Install

```sh
git clone https://github.com/gomyx/boraj
cd boraj
```

It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.cron
```

Pass several files at once, or `-` to read standard input. From your own code:

```python
from main import check

with open("sample.cron", encoding="utf-8") as f:
    for line, message in check(f.read()):
        print(line, message)
```

## What it checks

- A value outside its field's range (minute 0-59, hour 0-23, day 1-31, month 1-12, weekday 0-7).
- A field that is not a number, `*`, a range, a list or a step.
- A line with fewer than five time fields and a command; `@daily`-style macros and `VAR=value` lines are skipped.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.cron` file in this repository prints:

```text
sample.cron:4: hour 24 is outside 0-23
sample.cron:5: month 13 is outside 1-12
sample.cron:7: expected 5 time fields and a command, got 4 fields
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when boraj finds fields outside their allowed range in your crontab files, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. boraj only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Day-of-month and day-of-week are OR-ed in classic cron, not AND-ed, which surprises many people. Both 0 and 7 mean Sunday in the weekday field. Some cron implementations silently ignore a line with an out-of-range value instead of failing. A step such as */15 applies to the whole range, while 5/15 starts counting at 5.

## Limitations

Month and weekday names such as JAN or MON are reported as non-numeric.

## License

MIT. See [LICENSE](LICENSE).
