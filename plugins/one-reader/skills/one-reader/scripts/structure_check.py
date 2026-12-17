#!/usr/bin/env python3
"""Structure check: the machine-checkable part of references/structure.md (English and German).

Usage:  python3 -I structure_check.py draft.txt [older1.txt older2.txt ...]
Older texts are compared with the draft: do they share one skeleton?

Everything printed is a HINT to think about, never a verdict. The judgement audits
(is the point over-explained, is it too tidy) stay with the reader. A clean result says
nothing about quality or AI detectors. Exit 0 = ran, 2 = usage or file error.
"""
import re
import statistics
import sys

GREETING = re.compile(r"^\s*(sehr geehrte|liebe[rs]?\b|hallo\b|guten (?:tag|morgen)|servus\b|dear\b|hi\b|hello\b)[^\n]{0,60}[,!:]?\s*$", re.I)
SIGNOFF = re.compile(r"^\s*(kind regards|best regards|warm regards|all the best|best wishes|best|regards|yours (?:sincerely|faithfully)|sincerely|thanks|thank you|cheers|(?:mit )?(?:freundlichen|besten|lieben|herzlichen) grüßen|(?:freundliche|beste|liebe|herzliche|schöne) grüße|lg|mfg)\s*[,!.]?\s*$", re.I)
# These words also open ordinary lines, so they only count near the very end.
WEAK_SIGNOFF = re.compile(r"^\s*(thanks|thank you|best|cheers)\s*[,!.]?\s*$", re.I)
SUBJECT = re.compile(r"^\s*(subject|betreff)\s*:", re.I)

PATTERNS = [
    ("stated lesson", [
        r"(?:this|that|it) (?:experience )?(?:has )?(?:taught|showed|shown) me\b",
        r"\bi (?:learned|learnt|realised|realized) (?:that )?(?:the (?:importance|value) of)",
        r"\bthe (?:real |key |big )?(?:lesson|takeaway|moral) (?:here )?(?:is|was)\b",
        r"\bwhat this means (?:for you )?is\b", r"\bthe bottom line\b", r"\blet that sink in\b",
        r"\bwhich is (?:exactly )?why\b", r"\b(?:that|this) is (?:exactly )?(?:why|what) .{0,40}\bmatters\b",
        r"\b(?:das|dies) hat mir (?:gezeigt|beigebracht)\b", r"\bdabei habe ich gelernt\b", r"\bgenau das ist\b",
    ], "say it once or let the fact carry it"),
    ("feeling acted out", [
        r"\b(?:my|his|her|their) (?:chest|throat|stomach|jaw) (?:tighten|clench|knot|sank|dropped)\w*",
        r"\b(?:my|his|her|their) heart (?:pound|race|sank|skip)\w*",
        r"\bheld (?:my|his|her|their) breath\b", r"\ba knot in (?:my|his|her|their) stomach\b",
        r"\bmein herz (?:klopfte|raste|sank)\b", r"\bein kloß im hals\b",
    ], "name the feeling plainly or leave it out"),
    ("vague reference", [
        r"\b(?:experts|researchers|studies|research) (?:say|show|suggest|agree|argue|indicate)s?\b",
        r"\byour (?:innovative|esteemed|renowned|leading|prestigious|dynamic) (?:company|firm|team|organi[sz]ation)\b",
        r"\b(?:various|several|numerous|a variety of|a range of) (?:projects|tools|technologies|tasks|roles|skills)\b",
        r"\b(?:experten|studien) (?:sagen|zeigen)\b",
        r"\b(?:diverse[nr]?|verschiedene[nr]?|zahlreiche[nr]?) (?:projekte|aufgaben|tools|technologien)n?\b",
        r"\bihr (?:innovatives|renommiertes|führendes) unternehmen\b",
    ], "name the thing"),
]

CLOSER = re.compile(r"\b(overall|ultimately|in short|in summary|in conclusion|in the end|all in all|with this background|i (?:am convinced|firmly believe|believe that)|zusammenfassend|letztendlich|insgesamt|abschließend|ich bin (?:davon )?überzeugt)\b", re.I)
VERDICT = re.compile(r"^(that(?: is|'s| was)\b|this (?:is|was|taught|showed|makes)\b|and that\b|it (?:taught|showed) me\b|which\b|das (?:ist|war|hat)\b|genau das\b|und das\b)", re.I)


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n").replace("\u2019", "'")


def body(text):
    """Paragraphs without subject line, greeting, sign-off and signature."""
    keep = []
    lines = text.split("\n")
    for i, line in enumerate(lines):
        # A sign-off only counts when nothing but a few short name or contact lines follow.
        rest = [x for x in lines[i + 1:] if x.strip()]
        weak_inside = WEAK_SIGNOFF.match(line) and not (len(rest) <= 4 and all(len(x.split()) <= 10 for x in rest))
        if SIGNOFF.match(line) and keep and not weak_inside:
            break
        if SUBJECT.match(line) or GREETING.match(line):
            keep.append("")
            continue
        keep.append(line)
    paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", "\n".join(keep))]
    return [p for p in paras if p]


def words(s):
    return re.findall(r"[^\W_]+(?:['-][^\W_]+)*", s)


def sents(p):
    p = re.sub(r"\b(e\.g|i\.e|z\. ?B|Mr|Ms|Mrs|Dr|Prof|Mag|Nr|no|approx)\.", lambda m: m.group().replace(".", "§"), p)
    p = re.sub(r"(\d)\.(\d)", r"\1§\2", p)
    return [s.replace("§", ".").strip() for s in re.split(r"(?<=[.!?])\s+", p) if s.strip()]


def opening(paras):
    s = sents(paras[0])[0].lower() if paras else ""
    first = s.split()[0] if s.split() else ""
    if s.endswith("?"):
        return "question"
    if first in ("i", "i'm", "i've", "ich", "my", "mein", "meine"):
        return "about the sender"
    if re.match(r"(you|your|sie|ihr|ihre)\b", first):
        return "about the reader"
    if re.match(r"(since|last|when|yesterday|today|on|in|after|during|seit|letzte[sn]?|als|gestern|heute|nach|im|am)\b", first):
        return "a time or moment"
    if re.match(r"\d", first):
        return "a number"
    return "a statement"


def ending(paras):
    s = sents(paras[-1])[-1].lower() if paras else ""
    if s.endswith("?"):
        return "question"
    if re.search(r"look(?:ing)? forward|freue mich|hear from you", s):
        return "looking forward"
    if re.search(r"glad to|happy to|would (?:like|love) to|gerne?\b", s):
        return "offer to talk"
    if re.search(r"\b(available|free|start|ab|verfügbar)\b|january|february|march|april|june|july|august|september|october|november|december", s):
        return "date or availability"
    if re.search(r"thank|danke", s):
        return "thanks"
    return "a statement"


def shape(paras):
    return "".join("S" if len(words(p)) < 25 else "M" if len(words(p)) < 60 else "L" for p in paras)


def check(path, older):
    text = read(path)
    paras = body(text)
    hints = []
    if not paras:
        return ["no body text found"], {}
    low = " ".join(paras).lower()
    for label, pats, advice in PATTERNS:
        for pat in pats:
            for m in re.finditer(pat, low):
                hints.append("%s: '%s' -> %s" % (label, m.group()[:60], advice))
    m = CLOSER.search(paras[-1])
    if m:
        hints.append("wrap-up at the end: '%s' -> end on the request, date or result" % m.group())
    verdicts = [sents(p)[-1] for p in paras if len(sents(p)) > 1 and VERDICT.match(sents(p)[-1]) and len(words(sents(p)[-1])) <= 14]
    for v in verdicts:
        hints.append("paragraph ends with a verdict: '%s' -> is anything lost without it?" % v[:70])
    lengths = [len(words(p)) for p in paras]
    total = sum(lengths)
    if len(paras) >= 4:
        cv = statistics.pstdev(lengths) / statistics.mean(lengths)
        if cv < 0.2:
            hints.append("all paragraphs about the same length (spread %.2f) -> give the important one more room" % cv)
    full = " ".join(paras)
    digits = len(re.findall(r"\d+", full))
    names = [w for p in paras for s in sents(p) for w in words(s)[1:]
             if w[:1].isupper() and w not in ("I", "I'm", "I've", "I'd", "I'll")]
    german = len(re.findall(r"\b(und|ich|der|die|das|ist)\b", low)) > len(re.findall(r"\b(and|i|the|is|to)\b", low))
    if total > 80 and not digits and (german or not names):
        hints.append("no number%s in %d words -> add a concrete detail that is true" % ("" if german else " or name", total))
    mine = (opening(paras), ending(paras), len(paras), shape(paras))
    for other in older:
        p2 = body(read(other))
        if not p2:
            continue
        theirs = (opening(p2), ending(p2), len(p2), shape(p2))
        same = [n for n, a, b in zip(("opening type", "ending type", "paragraph count", "length pattern"), mine, theirs) if a == b]
        if len(same) >= 3:
            hints.append("same skeleton as %s (%s) -> change opening, order or ending" % (other, ", ".join(same)))
    stats = {"paragraphs": len(paras), "words": total, "opening": mine[0], "ending": mine[1], "shape": mine[3]}
    return hints, stats


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) > 1 else 2
    try:
        hints, stats = check(argv[1], argv[2:])
    except (OSError, UnicodeDecodeError) as e:
        print("Cannot read file: %s" % e, file=sys.stderr)
        return 2
    for h in dict.fromkeys(hints):
        print("HINT   " + h)
    print("Stats: " + ", ".join("%s %s" % (k, v) for k, v in stats.items()))
    print("Result: hints: %d. Audits 1 to 6 still need your own reading." % len(dict.fromkeys(hints)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
