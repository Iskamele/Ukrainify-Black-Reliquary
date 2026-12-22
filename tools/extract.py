# -*- coding: utf-8 -*-
"""Write the game's English for every line.

    local/source/strings.tsv     key, fingerprint, English
    translation/source.tsv       the working table, when translation/ is linked:
                                 key, table, id, en, src, uk, state

state: ✓ proofread, stale (the English changed since it was translated), or empty.
Zero-width padding is left out of en; merge.py puts it back.
"""
import os
import br


def main():
    os.makedirs(os.path.join(br.LOCAL, "source"), exist_ok=True)
    path = os.path.join(br.LOCAL, "source", "strings.tsv")
    rows = [(key, id_, en) for name in br.tables() for key, id_, en in br.read_table(name)]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("key\tsrc\ten\n")
        for key, _, en in rows:
            f.write(f"{key}\t{br.fingerprint(en)}\t{br.esc(en)}\n")
    print(f"{len(rows)} lines -> {path}")

    folder = os.path.dirname(br.TRANSLATION)
    if not os.path.isdir(folder):
        return
    import proof
    translation, proofread = br.read_translation(), proof.proofread_keys()
    table = os.path.join(folder, "source.tsv")
    with open(table, "w", encoding="utf-8", newline="\n") as f:
        f.write("key\ttable\tid\ten\tsrc\tuk\tstate\n")
        for key, id_, en in rows:
            src = br.fingerprint(en)
            done, uk = translation.get(key, ("", ""))
            state = "stale" if uk and done != src else "✓" if key in proofread else ""
            clean = lambda s: br.esc(s.replace(br.ZERO_WIDTH, ""))
            f.write(f"{key}\t{key.split('/')[0]}\t{id_}\t{clean(en)}\t{src}\t{clean(uk)}\t{state}\n")
    print(f"{len(rows)} lines -> {table}")


if __name__ == "__main__":
    main()
