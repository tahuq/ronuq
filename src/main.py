"""ronuq: rtl map.

Maps locale identifiers to a canonical BCP 47 tag and the text direction
(rtl or ltr), with plural-form count, decimal separator and fallback chain.
One locale per line; the file is read incrementally.

>>> normalize("ar_EG.UTF-8")
'ar-EG'
>>> normalize("sr_RS@latin")
'sr-RS'
>>> direction("ar-EG"), direction("ku-Arab"), direction("ku-Latn"), direction("en-US")
('rtl', 'rtl', 'ltr', 'ltr')
>>> chain("zh-Hant-TW")
['zh-Hant-TW', 'zh-Hant', 'zh']
>>> check("he_IL")[0], check("he-IL")[0]
('FIXABLE', 'OK')
>>> check("zh-TW")[1].startswith("script subtags like zh-Hant")
True
>>> check("xx-YY")[0]
'WARN'
>>> check("de-DE")[1]
'de-DE: ltr, 2 plural forms, decimal comma (1.234,5), fallback de-DE > de'
>>> run([])
2
"""
import json
import re
import sys

VERSION = "0.3.6"

RTL_LANGS = {"ar", "he", "fa", "ur", "ps", "sd", "ug", "yi", "dv", "ckb", "syr", "ks", "ku-arab"}
RTL_SCRIPTS = {"Arab", "Hebr", "Thaa", "Syrc", "Nkoo", "Adlm"}
LTR_LANGS = set("ku en fr de es it pt nl sv da nb no fi pl cs sk hu ro bg ru uk el tr hi bn ta te th vi id ms ja ko zh sr hr sl lt lv et ca eu gl cy ga sw af".split())
PLURALS = {"ar": 6, "cy": 6, "ru": 4, "uk": 4, "pl": 4, "cs": 4, "sl": 4, "he": 3, "ga": 5, "ja": 1, "zh": 1, "ko": 1, "th": 1, "vi": 1, "id": 1, "ms": 1}
DECIMAL_COMMA = set("de fr es it pt nl sv da nb no fi pl cs sk hu ro bg ru uk el tr id vi hr sl lt lv et ca eu gl".split())


def normalize(tag):
    """Turn a POSIX locale such as ar_EG.UTF-8@latin into a BCP 47 style tag."""
    t = re.split(r"[.@]", tag.strip(), maxsplit=1)[0].replace("_", "-")
    parts = t.split("-")
    out = [parts[0].lower()]
    for p in parts[1:]:
        out.append(p.title() if len(p) == 4 else p.upper() if len(p) == 2 else p)
    return "-".join(out)


def direction(tag):
    parts = tag.split("-")
    script = next((p for p in parts[1:] if len(p) == 4 and p.isalpha()), None)
    if script:
        return "rtl" if script in RTL_SCRIPTS else "ltr"
    return "rtl" if parts[0] in RTL_LANGS else "ltr"


def chain(tag):
    """Fallback chain: drop the last subtag until only the language remains."""
    parts = tag.split("-")
    return ["-".join(parts[:k]) for k in range(len(parts), 0, -1)]


def check(raw):
    """Return (level, message, fixed_tag) for one locale identifier."""
    tag = normalize(raw)
    if not re.fullmatch(r"[a-z]{2,3}(-[A-Z][a-z]{3})?(-([A-Z]{2}|\d{3}))?", tag):
        return "WARN", "%s is not a well-formed language[-script][-region] tag" % raw.strip(), raw.strip()
    lang = tag.split("-")[0]
    if lang not in LTR_LANGS and lang not in RTL_LANGS:
        return "WARN", "%s: unknown language %r, direction cannot be mapped" % (tag, lang), tag
    if lang == "zh" and not re.search(r"-(Hans|Hant)", tag):
        return "WARN", "script subtags like zh-Hant matter more than region for Chinese: %s should name Hans or Hant" % tag, tag
    dec = "comma (1.234,5)" if lang in DECIMAL_COMMA else "point (1,234.5)"
    pl = PLURALS.get(lang, 2)
    msg = "%s: %s, %d plural form%s, decimal %s, fallback %s" % (tag, direction(tag), pl, "" if pl == 1 else "s", dec, " > ".join(chain(tag)))
    if tag != raw.strip():
        return "FIXABLE", "BCP 47 tags use hyphens while POSIX locales use underscores: %s -> %s" % (raw.strip(), msg), tag
    return "OK", msg, tag


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    first, stop, quiet, as_json, stdin, apply = None, False, False, False, False, False
    files, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--first":
            i += 1
            if i >= len(argv) or not argv[i].isdigit() or int(argv[i]) < 1:
                print("ronuq: --first needs a positive integer", file=sys.stderr)
                return 2
            first = int(argv[i])
        elif a == "--stop":
            stop = True
        elif a == "--no-output":
            quiet = True
        elif a == "--json":
            as_json = True
        elif a == "--apply":
            apply = True
        elif a in ("--from-stdin", "-"):
            stdin = True
        elif a.startswith("--"):
            print("ronuq: unknown option " + a, file=sys.stderr)
            return 2
        else:
            files.append(a)
        i += 1
    if not files and not stdin:
        print("usage: ronuq FILE", file=sys.stderr)
        return 2
    try:
        fh = sys.stdin if stdin else open(files[0], encoding="utf-8")
    except OSError:
        print("ronuq: cannot read " + files[0], file=sys.stderr)
        return 2
    found, fixed, n = [], [], 0
    try:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            n += 1
            if first and n > first:
                break
            lv, msg, tag = check(line)
            found.append({"locale": n, "level": lv, "message": msg})
            fixed.append(tag)
            if stop and lv != "OK":
                break
    except UnicodeDecodeError:
        print("ronuq: cannot read " + ("stdin" if stdin else files[0]), file=sys.stderr)
        return 2
    if not quiet:
        if as_json:
            print(json.dumps(found, indent=2))
        else:
            for f in found:
                print("[%s] ronuq locale=%d %s" % (f["level"], f["locale"], f["message"]))
    if apply:
        data = "".join(t + "\n" for t in fixed)
        if stdin:
            sys.stdout.write(data)
        else:
            with open(files[0] + ".fixed", "w", encoding="utf-8") as f:
                f.write(data)
    return 1 if any(f["level"] != "OK" for f in found) else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
