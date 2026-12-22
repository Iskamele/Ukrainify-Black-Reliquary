# -*- coding: utf-8 -*-
"""Merge a batch into translation/texts.tsv.

    py tools/merge.py <batch.tsv>
    py tools/merge.py <export.csv>

A .tsv batch is UTF-8 text, one "key<TAB>Ukrainian" per line, with \\n and \\t escapes.
A .csv export (Prima) has the columns key and translation, with real line breaks
and tabs inside quoted cells; empty translations are skipped. Its src column, when
there is one, is kept as the line's fingerprint: a line whose English has changed
since the export stays stale. The quote Prima puts before a cell that a spreadsheet
would read as a formula is taken off.
"""
import csv, re, sys
import br


def read_tsv(path):
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if line:
                key, uk = line.split("\t", 1)
                yield number, key, br.unesc(uk), ""


def unprotect(uk, en):
    """Take off the quote Prima adds before = + - @ (tabs may stand between them),
    unless the English line starts with a quote of its own."""
    if uk.startswith("'") and not en.startswith("'") and uk[1:].lstrip("\t\r").startswith(("=", "+", "-", "@")):
        return uk[1:]
    return uk


def read_csv(path, source):
    with open(path, encoding="utf-8-sig", newline="") as f:
        sample = f.readline()
        f.seek(0)
        delimiter = ";" if sample.count(";") > sample.count(",") else ","
        for number, row in enumerate(csv.DictReader(f, delimiter=delimiter), 2):
            uk = (row.get("translation") or "").replace("\r\n", "\n")
            if uk.strip():
                key = row["key"].strip()
                yield number, key, unprotect(uk, source.get(key, "")), (row.get("src") or "").strip()


def main():
    path = sys.argv[1]
    source = {k: en for name in br.tables() for k, _, en in br.read_table(name)}
    lines = br.read_translation()
    added = 0
    batch = read_csv(path, source) if path.lower().endswith(".csv") else read_tsv(path)
    for number, key, uk, src in batch:
        if key not in source:
            sys.exit(f"line {number}: unknown key {key}")
        en = source[key]
        # Tooltip layout relies on the zero-width padding at the end of a line.
        pad = re.search(br.ZERO_WIDTH + "+$", en)
        lines[key] = (src or br.fingerprint(en), uk.replace(br.ZERO_WIDTH, "") + (pad.group() if pad else ""))
        added += 1
    br.write_translation(lines)
    print(f"{added} lines merged, {len(lines)} in total")


if __name__ == "__main__":
    main()
