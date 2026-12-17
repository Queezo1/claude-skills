#!/usr/bin/env python3
"""Style check: known AI patterns, invisible characters and form errors (English and German).

Usage:  python3 -I stylecheck.py text.txt --type email|letter|web|free [--clean out.txt]
Exit 0 = no ERROR, 1 = at least one ERROR, 2 = usage or file error.
A clean result says NOTHING about what an AI detector will report, and it does not
touch statistical text watermarks.
"""
import argparse
import re
import statistics
import sys
import unicodedata

INVISIBLE = {
    "\u200b": "zero width space", "\u200c": "zero width non-joiner",
    "\u200d": "zero width joiner", "\u2060": "word joiner", "\ufeff": "byte order mark",
    "\u00ad": "soft hyphen", "\u180e": "Mongolian separator", "\u034f": "combining grapheme joiner",
    "\u200e": "left-to-right mark", "\u200f": "right-to-left mark",
}
for _r, _n in (((0x202A, 0x202F), "bidi control"), ((0x2061, 0x2065), "invisible operator"),
               ((0x2066, 0x206A), "bidi control"), ((0x2065, 0x2066), "reserved ignorable"),
               ((0xFE00, 0xFE10), "variation selector"), ((0xE0100, 0xE01F0), "variation selector"),
               ((0xE0000, 0xE0080), "tag character"), ((0xFFF0, 0xFFF9), "reserved ignorable"),
               ((0xE000, 0xF900), "private use character"), ((0xFDD0, 0xFDF0), "noncharacter"),
               ((0xFFFE, 0x10000), "noncharacter")):
    for _cp in range(*_r):
        INVISIBLE[chr(_cp)] = "%s U+%04X" % (_n, _cp)

SPECIAL_SPACES = {"\u00a0": "non-breaking space", "\u3000": "ideographic space",
                  "\u205f": "mathematical space", "\u202f": "narrow no-break space"}
for _cp in range(0x2000, 0x200B):
    SPECIAL_SPACES[chr(_cp)] = "typographic space U+%04X" % _cp

# (pattern, advice). All HINTs: warning signs, not bans.
PHRASES = [
    # English
    (r"\b(delv(?:e|es|ed|ing)|leverag(?:e|es|ed|ing)|showcas\w+|underscor(?:e|es|ed|ing)|pivotal|tapestry|testament|seamless(?:ly)?|meticulous(?:ly)?|foster(?:s|ed|ing)? (?:a |an |the )?(?:culture|innovation|collaboration|growth|sense|environment)|elevat(?:e|es|ing) (?:your|our|the) (?:\w+ )?(?:experience|brand|business|game|presence)|spearhead\w*|embark\w*|realm)\b", "typical AI style word"),
    (r"\b(crucial|vibrant|intricate|cutting-edge|ever-evolving|fast-paced|game-?changer)\b", "typical AI style word"),
    (r"\b(harness(?:es|ed|ing)?|unlock(?:s|ed|ing)?) (?:(?:the|its|your|our) (?:\w+ )?(?:power|potential) of|(?:your|our|its) (?:full )?potential)\b", "say what actually happens"),
    (r"i am writing to (express|apply)|i(?: am|'m) (?:thrilled|excited|eager) to|keen interest|aligns? (?:perfectly |closely |well )?with my|resonat(?:es|ed|e)\b", "start with the reason itself"),
    (r"highly motivated|detail[- ]oriented|\bpassionate\b|results[- ](?:oriented|driven)|ideal candidate|dynamic (?:team|environment)|team player", "give proof instead of a label"),
    (r"proven track record|valuable (?:asset|addition|contribution)|strong foundation|keen eye|honed (?:my|a)\b|esteemed", "name the concrete thing"),
    (r"i am confident (?:that )?(?:my|i)\b|look forward to the opportunity", "plain sentence instead"),
    (r"i hope this (?:e-?mail|message|letter) finds you well|look no further|it(?:'s| is) worth noting|in conclusion|in today's (?:[\w-]+ )?(?:world|age|era|landscape|market)", "delete"),
    (r"(?m)(?:^|(?<=[.!?] ))(?:furthermore|moreover|additionally),", "just continue with the sentence"),
    (r",\s+(?:highlighting|showcasing|underscoring|emphasi[sz]ing|ensuring|allowing|enabling|making|reflecting|demonstrating|fostering|solidifying|cementing)\b", "tail clause: give it its own sentence or drop it"),
    (r"not only\b[^.!?]{0,120}\bbut\b(?: also)?|(?:it|this|that)(?:'s| is)(?: not|n't)(?: just| only| merely)?\b[^.!?]{0,80}[,;.] ?(?:it|this|that)(?:'s| is)\b|\bnot just\b[^.!?]{0,80}\bbut\b", "reflex pattern: say the strong part directly"),
    (r"\b(serves as|stands as|boasts|nestled|breathtaking|renowned|world-class|best-in-class|supercharg\w+|unleash\w*|garner\w*|interplay|enduring)\b", "plain words: what is it or what does it do"),
    (r"transform your \w+|to the next level|\breimagined\b", "say what it literally does"),
    (r"here'?s the thing|let'?s dive|\bdeep dive\b|at its core|what really matters|let that sink in", "cut the run-up and state the point"),
    (r"great question|i hope this helps|certainly!", "chat phrase: does the writer really say this here?"),
    (r"\b(?:experts|studies|research) (?:say|show|suggest|agree|argue|indicate)s?\b", "name the source or drop it"),
    (r"\bin order to\b|due to the fact that|at this point in time|has the ability to", "filler: use the short form"),
    # German
    (r"mit großem interesse", "gleich den Grund nennen"),
    (r"hiermit bewerbe ich mich", "steht schon im Betreff"),
    (r"wertvolle[nr]? (?:beitrag|bereicherung)|eine bereicherung für", "konkrete Aufgabe nennen"),
    (r"hoch ?motiviert|teamorientiert|teamfähig|zielorientiert|lösungsorientiert", "Situation erzählen statt Eigenschaft nennen"),
    (r"perfekt (?:in|zu) (?:ihr|das|euer)|ideale[rn]? (?:kandidat|besetzung)", "Beleg statt Selbsturteil"),
    (r"leidenschaft|ich brenne für", "zeigen, was du getan hast"),
    (r"innovative[nsm]? (?:unternehmen|lösungen|firma)", "Produkt oder Projekt nennen"),
    (r"nahtlos|ganzheitlich|maßgeschneidert|facettenreich|vielschichtig|vielfältig|wegweisend|zukunftsweisend|renommiert", "weglassen oder genau beschreiben"),
    (r"(?:zentrale|entscheidende|wichtige) rolle", "wofür genau?"),
    (r"zunehmend an bedeutung|in der heutigen (?:\w+ )?(?:zeit|welt|arbeitswelt)|im digitalen zeitalter|im zeitalter der", "Anlass nennen oder streichen"),
    (r"darüber hinaus|des weiteren|nicht zuletzt|vor diesem hintergrund", "Satz direkt anschließen"),
    (r"es ist wichtig zu (?:beachten|erwähnen)|es ist erwähnenswert|zusammenfassend (?:lässt|kann)|abschließend lässt sich", "streichen"),
    (r"nicht nur\b[^.!?]{0,120}\bsondern|(?:geht|ging) (?:es )?(?:mir )?nicht (?:nur )?um\b[^.!?]{0,80}\bsondern", "Reflexmuster: Aussage direkt machen"),
    (r"eintauchen|nächste[sn]? level|entfesseln", "normales Verb"),
    (r"herzlich willkommen auf", "mit dem Angebot beginnen"),
    (r"(?:würden?(?: ich| wir| es)? (?:mich|uns)|(?:mich|uns) würde)\b[^.!?\n]{0,60}?\bfreuen", "ohne Konjunktiv: 'Ich freue mich ...'"),
    (r"mit großer (?:begeisterung|freude|motivation)|engagierte[rn]? (?:student|studentin|mitarbeiter|bewerber)\w*|meine journey\b|über den tellerrand|am puls der zeit", "Floskel: Grund oder Beispiel nennen"),
    (r"(?:significant|major|important|key|huge) milestone|(?:plays?|played) a (?:vital|key|crucial|central|significant) role|(?:evolving|changing|dynamic) landscape|made all the difference|the future (?:looks|is) bright|despite these challenges", "inflated or formula phrase: state the plain fact"),
    (r"based on (?:the )?available information|in this (?:e-?mail|letter|message),? i (?:will|would like to|am going to)|it is important to note", "delete and say the thing"),
    (r"driven and dedicated|unique (?:blend|mix|combination) of (?:skills|experience)|forward[- ]thinking|\bmy journey (?:in|into|with)\b|hit the ground running|go(?:ing)? the extra mile|wealth of experience|thrive in (?:a )?(?:fast|dynamic|collaborative|team)", "stock self-praise: give one concrete fact"),
    (r"(?m)(?:^|(?<=[.!?] ))no [\w' -]{1,25}\. no [\w' -]{1,25}\. (?:just|only)\b", "reflex pattern: say what the reader gets"),
    (r"(?m)(?:^|(?<=[.!?] ))keine? [\wäöüß' -]{1,25}\. keine? [\wäöüß' -]{1,25}\. (?:nur|einfach)\b", "Reflexmuster: sagen, was man bekommt"),
]

LOOKALIKE_GREEK = set("\u03f2\u03f3ΑΒΕΖΗΙΚΜΝΟΡΤΥΧαινορυκ")
PLACEHOLDER_WORDS = re.compile(r"\b(name|company|firma|unternehmen|platzhalter|placeholder|date|datum|phone|telefon|e-?mail|link|role|stelle|insert|your|dein\w*|ihr\w*|nr|no(?=\.)|number|firstname|lastname|vorname|nachname|telefonnummer|weeks?|months|dates|projects|topic|start|example|title|position|address|adresse|ms|mr|frau|herr|availability|verfügbarkeit|period|zeitraum|area|bereich|reason|grund|beleg|proof|detail|product|produkt|team|project|projekt|month|monat)\b", re.I)

MAIL_TAGS = {"EXTERNAL", "EXTERN", "URGENT", "PDF", "SPAM", "FWD"}
SIGNOFF_LINE = re.compile(r"(?i)^\s*(kind regards|best regards|warm regards|regards|yours (?:sincerely|faithfully)|sincerely|(?:mit )?(?:freundlichen|besten|lieben|herzlichen) grüßen|(?:freundliche|beste|liebe|herzliche) grüße)\s*[,!.]?\s*$")

_UK_END = r"(?!ms?\b|ts?\b|tic)"
UK_US = [("colour", "color"), ("organis" + _UK_END, "organiz"), ("optimis" + _UK_END, "optimiz"),
         ("analys(?:e|ed|ing)\\b", "analyz"), ("behaviour", "behavior"), ("favourite", "favorite"), ("centre", "center\\b"),
         ("specialis" + _UK_END, "specializ"), ("summaris" + _UK_END, "summariz"),
         ("prioritis" + _UK_END, "prioritiz"), ("recognis" + _UK_END, "recogniz"), ("modelling", "modeling\\b")]

ABBREV = ["z. B.", "z.B.", "u. a.", "u.a.", "d. h.", "d.h.", "bzw.", "Mag.", "Dr.", "Prof.", "DI.",
          "Ing.", "Nr.", "Ref.", "ref.", "no.", "ca.", "inkl.", "evtl.", "ggf.", "usw.", "etc.", "Mr.", "Ms.",
          "Mrs.", "e.g.", "i.e.", "vs.", "approx.", "St.", "Okt.", "Sept.", "Dez.", "Feb.", "Aug.", "Jan.", "Oct.", "Dec."]
GREETING_RE = re.compile(r"^(sehr geehrte|liebe[rs]?\b|hallo\b|guten (tag|morgen)|servus\b|dear\b|hi\b|hello\b)", re.I)
LOWER_AFTER = {"Ich", "Mein", "Meine", "Seit", "Durch", "Als", "Bei", "Wir", "Am", "Im", "Während", "Vor",
               "Für", "Über", "Nach", "Auf", "Mit", "Da", "Weil", "Der", "Die", "Das", "Ein", "Eine",
               "Vielen", "Gerne", "In", "Zu", "Aktuell", "Derzeit", "Von"}


def other_script(c):
    """Letter or mark of a script that uses invisible characters or wide spaces legitimately."""
    if not c or c == "\u3000":
        return False
    o = ord(c)
    return (0x0590 <= o <= 0x109F or 0x1100 <= o <= 0x11FF or 0x1780 <= o <= 0x18AF
            or 0x3001 <= o <= 0x9FFF or 0xA000 <= o <= 0xD7FF or 0xFB1D <= o <= 0xFDFF
            or 0xFE70 <= o <= 0xFEFC or 0xFF00 <= o <= 0xFFEF or 0x20000 <= o <= 0x3FFFF)


def keep_positions(text):
    """Positions where an invisible character belongs to an emoji or a complex script."""
    keep = set()
    for i, ch in enumerate(text):
        prev = text[i - 1] if i else ""
        nxt = text[i + 1] if i < len(text) - 1 else ""
        if ch in "\u200e\u200f\u061c\u202a\u202b\u202c\u2066\u2067\u2068\u2069":
            start = text.rfind("\n", 0, i) + 1
            end = text.find("\n", i)
            line = text[start:end if end >= 0 else len(text)]
            if any(unicodedata.bidirectional(c) in ("R", "AL") for c in line if c not in "\u200f\u061c"):
                keep.add(i)
        elif ch in "\u200b\u200c\u200d\u180e\u3000" and (other_script(prev) or other_script(nxt)):
            keep.add(i)
        elif ch == "\u200d" and prev and nxt and ord(prev) > 0x2000 and ord(nxt) > 0x2000:
            keep.add(i)
        elif "\ufe00" <= ch <= "\ufe0f" and prev:
            if ord(prev) > 0x2000 or prev in "\u00a9\u00ae" or (prev in "#*0123456789" and nxt == "\u20e3"):
                keep.add(i)
        elif "\U000E0100" <= ch <= "\U000E01EF" and prev and ord(prev) >= 0x3400:
            keep.add(i)
    for m in re.finditer("\U0001F3F4[\U000E0020-\U000E007E]+\U000E007F", text):
        keep.update(range(m.start() + 1, m.end()))
    return keep


def mask(text):
    """Blank out URLs and Markdown references (positions stay)."""
    blank = lambda m: " " * len(m.group())
    for pat in (r"(?m)^\[[^\]\n]+\]:[ \t]*(?=https?://|www\.)", r"(?:https?://|www\.)\S+",
                r"\[[^\]\n]*\]\[(?:\d+|[a-z0-9_-]{0,20})\]", r"\[(?:\^?\d+|sic!?|\.\.\.|…)\]"):
        text = re.sub(pat, blank, text)
    return text


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def language(text):
    words = re.findall(r"[^\W\d_]+", text.lower())
    en = sum(w in {"the", "and", "to", "of", "my", "i", "you", "for", "is", "your"} for w in words)
    de = sum(w in {"der", "die", "und", "ich", "das", "ist", "mit", "für", "sie", "ein"} for w in words)
    return "de" if de > en else "en"


def sentences(text):
    body = []
    for line in text.split("\n"):
        s = line.strip()
        words = s.split()
        if not s or s.lower().startswith(("betreff:", "subject:", "#")) or GREETING_RE.match(s):
            continue
        # Short lines without punctuation are sign-off, name, heading or button.
        if len(words) <= 6 and not re.search(r"[.!?]$", s):
            continue
        body.append(re.sub(r"^\s*[-*•]\s+", "", s))
    t = " ".join(body)
    for a in ABBREV:
        t = re.sub(r"(?<!\w)" + re.escape(a), a.replace(".", "§"), t)
    t = re.sub(r"(\d)\.(?=\s*(Semester|Klasse|Jänner|Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember|[a-zäöü]))", r"\1§", t)
    t = re.sub(r"(\d)\.(\d)", r"\1§\2", t)
    parts = re.split(r"(?<=[.!?])[\"“”»)]?\s+", t)
    return [p.replace("§", ".").strip() for p in parts if p.split()]


def check(text, typ):
    errors, hints = [], []

    keep = keep_positions(text)
    for i, ch in enumerate(text):
        if ch in INVISIBLE and i not in keep:
            errors.append((line_of(text, i), "invisible character: %s (remove with --clean)" % INVISIBLE[ch]))
        elif ch in SPECIAL_SPACES and i not in keep:
            hints.append((line_of(text, i), SPECIAL_SPACES[ch] + " (--clean turns it into a normal space)"))

    for m in re.finditer(r"oaicite|contentReference|turn\d+(?:search|view|news|file|image)\d+|utm_source=(?:chatgpt|openai|copilot)[\w.]*|\bas an AI(?: language)? model\b|as of my last (?:update|training)|(?:here(?:'s| is)) (?:a|your|the) (?:revised|rewritten|humanized) (?:draft|version|text)", text, re.I):
        errors.append((line_of(text, m.start()), "leftover from a chatbot: '%s'" % m.group()))

    original = text
    text = mask(text)
    lang = language(text)

    for m in re.finditer(r"[^\W\d_]+", text):
        scripts = set()
        for c in m.group():
            name = unicodedata.name(c, "")
            for s in ("LATIN", "CYRILLIC", "GREEK"):
                if name.startswith(s):
                    scripts.add(s)
        if scripts == {"LATIN", "GREEK"} and not any(c in LOOKALIKE_GREEK for c in m.group()):
            continue  # units and symbols such as kΩ, μs, ΔT
        if len(scripts) > 1:
            errors.append((line_of(text, m.start()), "mixed alphabets in the word '%s'" % m.group()))

    for m in re.finditer(r"(?<![\w\]])\[([^\]\n]{1,80})\](?!\()", text):
        in_subject = re.match(r"(?i)\s*(subject|betreff):", text[text.rfind("\n", 0, m.start()) + 1:m.start()])
        caps = (typ in ("email", "letter") and not in_subject and m.group(1) not in MAIL_TAGS
                and re.fullmatch(r"[A-ZÄÖÜ][A-ZÄÖÜ _/\-]+", m.group(1)))
        if caps or PLACEHOLDER_WORDS.search(m.group(1)) or re.search(r"\.\.\.|…|\bX{2,}\b", m.group(1)):
            errors.append((line_of(text, m.start()), "open placeholder: %s" % m.group()))
        else:
            hints.append((line_of(text, m.start()), "square brackets: still a placeholder? %s" % m.group()))
    for m in re.finditer(r"(?im)^(?:dear|hello|hi|sehr geehrte[r]?|hallo|liebe[r]?)\b[^\n]*\[(?:\.\.\.|…)\]", original):
        errors.append((line_of(original, m.start()), "unnamed placeholder in the greeting"))
    for m in re.finditer(r"\bXXX+\b", text):
        errors.append((line_of(text, m.start()), "open placeholder: %s" % m.group()))
    for m in re.finditer(r"\{\{[^}\n]+\}\}|\bTODO\b", text):
        hints.append((line_of(text, m.start()), "still a placeholder? %s" % m.group()))

    for i, line in enumerate(text.split("\n"), 1):
        if line.lower().startswith(("betreff:", "subject:")):
            continue
        if "—" in line:
            hints.append((i, "em dash: use a full stop or comma"))
        if re.search(r"(?<!\d)(?<!\d )[ ]–[ ](?!\d)", line) and not re.search(r"\d{4}|Jänner|March|June|July|März|Juni|Juli|Sept|Okt|Oct", line):
            hints.append((i, "dash inside a sentence: would a full stop or comma do?"))
        if typ in ("email", "letter") and re.search(r"\*\*\S[^*\n]*\*\*|^#{1,6} |(?<!\w)__[^_\n]*\s[^_\n]*__(?!\w)", line):
            errors.append((i, "Markdown characters would reach the recipient as they are"))
        if typ in ("email", "letter") and re.search(r"[\U0001F300-\U0001FAFF]", line):
            hints.append((i, "emoji in formal text"))

    low = text.lower().replace("\u2019", "'")
    for pat, advice in PHRASES:
        for m in re.finditer(pat, low):
            hints.append((line_of(low, m.start()), "'%s': %s" % (m.group()[:60].strip(" ,").replace("\n", " "), advice)))

    for m in re.finditer(r"(Grüßen|Grüße|Gruß|Grüssen|Grüsse)[ \t]*,[ \t]*(?=\n|$)", text):
        errors.append((line_of(text, m.start()), "German sign-off takes no comma"))

    lines = text.split("\n")
    for i, line in enumerate(lines):
        s = line.strip()
        german = re.match(r"^(Sehr geehrte|Liebe|Hallo|Servus|Guten)", s)
        english = re.match(r"^(Dear|Hello|Hi)\b", s)
        if (german or english) and s.endswith(","):
            for j in range(i + 1, len(lines)):
                nxt = lines[j].strip()
                if nxt:
                    first = nxt.split()[0]
                    if german and lang == "de" and first in LOWER_AFTER:
                        errors.append((j + 1, "German: continue in lower case after the salutation: '%s'" % first.lower()))
                    if english and first[:1].islower() and not re.search(r"[A-Z]", first):
                        errors.append((j + 1, "English: capital letter after the salutation: '%s'" % first))
                    break
            break

    if lang == "en":
        if re.search(r"(?im)^yours faithfully", text) and re.search(r"(?m)^Dear (Mr|Ms|Mrs|Dr|Prof)", text):
            hints.append((0, "named salutation goes with 'Yours sincerely' or 'Kind regards'"))
        if re.search(r"(?im)^yours sincerely", text) and re.search(r"(?m)^Dear Sir", text):
            hints.append((0, "'Dear Sir or Madam' goes with 'Yours faithfully'"))
        uk = [u for u, _ in UK_US if re.search(r"\b" + u, low)]
        us = [a for _, a in UK_US if re.search(r"\b" + a, low)]
        if uk and us:
            hints.append((0, "British and American spelling mixed: pick one"))

    sents = sentences(text)
    lengths = [len(s.split()) for s in sents]
    words = len(re.findall(r"\b[^\W_]+(?:[-'’][^\W_]+)*\b", text))
    stats = {"language": lang, "words": words, "sentences": len(sents)}
    if lengths:
        mean = statistics.mean(lengths)
        long_words = sum(1 for w in re.findall(r"[^\W\d_]+", " ".join(sents)) if len(w) > 6)
        stats["mean sentence length"] = round(mean, 1)
        stats["LIX (below 50 reads well)"] = round(mean + 100 * long_words / max(1, sum(lengths)))
        if len(lengths) >= 6:
            cv = statistics.pstdev(lengths) / mean
            stats["sentence length spread"] = round(cv, 2)
            if cv < 0.3:
                hints.append((0, "sentences are all about the same length (spread %.2f)" % cv))
        for s, n in zip(sents, lengths):
            if n > 30:
                hints.append((0, "very long sentence (%d words): '%s...'" % (n, s[:50])))
        if len(sents) >= 5:
            firsts = [s.split()[0].strip(",;:\"„") for s in sents]
            top = max(set(firsts), key=firsts.count)
            if firsts.count(top) / len(firsts) >= 0.45:
                hints.append((0, "%d of %d sentences start with '%s'" % (firsts.count(top), len(firsts), top)))
    triples = re.findall(r"\b\w+, (?:\w+ )?\w+,? (?:und|sowie|and) \w+", text)
    if len(triples) >= 3:
        hints.append((0, "%d groups of three: always three?" % len(triples)))
    # Length limits count the body only: no subject, greeting, sign-off or signature.
    body_words = 0
    for line in original.split("\n"):
        if SIGNOFF_LINE.match(line):
            break
        if line.lower().startswith(("subject:", "betreff:")) or GREETING_RE.match(line.strip()):
            continue
        body_words += len(re.findall(r"\b[^\W_]+(?:[-'’][^\W_]+)*\b", line))
    limit = 400 if lang == "en" else 300
    if typ == "letter" and body_words > limit:
        hints.append((0, "%d words: too long for a cover letter (limit about %d)" % (body_words, limit)))
    if typ == "email" and body_words > 220:
        hints.append((0, "%d words: shorten the email" % body_words))
    if typ == "web":
        for para in re.split(r"\n\s*\n", text):
            if len(para.split()) > 60:
                hints.append((line_of(text, text.find(para)), "paragraph of %d words: split it for the web" % len(para.split())))
    if typ == "email" and not re.search(r"^(betreff|subject):", text, re.I | re.M):
        hints.append((0, "no subject line"))
    return errors, hints, stats


def clean(text):
    keep = keep_positions(text)
    out, removed, replaced = [], 0, 0
    for i, ch in enumerate(text):
        if ch in INVISIBLE and i not in keep:
            removed += 1
            continue
        if ch in SPECIAL_SPACES and i not in keep:
            replaced += 1
            ch = " "
        out.append(ch)
    return "".join(out), removed, replaced


def main():
    ap = argparse.ArgumentParser(description="Checks a text for AI patterns and form errors.")
    ap.add_argument("file", help="UTF-8 text file, or - for standard input")
    ap.add_argument("--type", choices=["email", "letter", "web", "free"], default="free")
    ap.add_argument("--clean", metavar="OUT", help="write a cleaned copy here")
    a = ap.parse_args()
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        if a.file == "-":
            text = sys.stdin.read()
        else:
            with open(a.file, encoding="utf-8") as f:
                text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print("Cannot read file: %s" % e, file=sys.stderr)
        return 2
    text = text.replace("\r\n", "\n")
    if text.startswith("\ufeff"):
        text = text[1:]
    if not text.strip():
        print("The text is empty.", file=sys.stderr)
        return 2
    if a.clean:
        text, removed, replaced = clean(text)
        try:
            with open(a.clean, "w", encoding="utf-8") as f:
                f.write(text)
        except OSError as e:
            print("Cannot write output: %s" % e, file=sys.stderr)
            return 2
        print("Cleaned: removed %d invisible characters, replaced %d special spaces." % (removed, replaced))
    errors, hints, stats = check(text, a.type)
    for label, items in (("ERROR", errors), ("HINT", hints)):
        for ln, msg in sorted(set(items)):
            print("%-6s %s%s" % (label, ("line %d: " % ln) if ln else "", msg))
    print("Stats: " + ", ".join("%s %s" % (k, v) for k, v in stats.items()))
    print("Result: %d errors, %d hints. Says nothing about AI detectors." % (len(set(errors)), len(set(hints))))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
