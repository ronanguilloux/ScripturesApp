"""Convert The New Oxford Annotated Bible, 6th ed. (NRSV Updated Edition) EPUB.

Reads the unzipped EPUB in epubs/input/NRSV/OEBPS and writes:
  epubs/output/NRSV/1.0/*.tf                          Text-Fabric dataset (word slots)
  epubs/output/NRSV/notes/noab_notes.json             study + textual notes, full records
  epubs/output/NRSV/notes/references_{ot,nt}_noab.json  their cross-references only, src/references_db.py format

Every verse carries an anchor id "ChNN_Coogan_Bible_fn{chapter}_{verse}" and every
cross-reference in the notes is a hyperlink to such an anchor, so nothing here guesses
references from text.
"""
import json
import os
import re
from html.parser import HTMLParser

INPUT_DIR = 'epubs/input/NRSV/OEBPS'
OUTPUT_DIR = 'epubs/output/NRSV/1.0'
NOTES_DIR = 'epubs/output/NRSV/notes'

# One biblical book per file. "INTRODUCTION TO ..." files also hold the first book of
# their section (Ch01 Genesis, Ch06 Joshua, Ch18 Job, ...). Ch47 is the introduction
# to the Additions to Daniel and has no verses of its own.
FILE_TO_CODE = {
    'Ch01': 'GEN', 'Ch02': 'EXO', 'Ch03': 'LEV', 'Ch04': 'NUM', 'Ch05': 'DEU',
    'Ch06': 'JOS', 'Ch07': 'JDG', 'Ch08': 'RUT', 'Ch09': '1SA', 'Ch10': '2SA',
    'Ch11': '1KI', 'Ch12': '2KI', 'Ch13': '1CH', 'Ch14': '2CH', 'Ch15': 'EZR',
    'Ch16': 'NEH', 'Ch17': 'EST', 'Ch18': 'JOB', 'Ch19': 'PSA', 'Ch20': 'PRO',
    'Ch21': 'ECC', 'Ch22': 'SNG', 'Ch23': 'ISA', 'Ch24': 'JER', 'Ch25': 'LAM',
    'Ch26': 'EZE', 'Ch27': 'DAN', 'Ch28': 'HOS', 'Ch29': 'JOE', 'Ch30': 'AMO',
    'Ch31': 'OBA', 'Ch32': 'JON', 'Ch33': 'MIC', 'Ch34': 'NAH', 'Ch35': 'HAB',
    'Ch36': 'ZEP', 'Ch37': 'HAG', 'Ch38': 'ZEC', 'Ch39': 'MAL',
    'Ch40': 'TOB', 'Ch41': 'JDT', 'Ch42': 'ESG', 'Ch43': 'WIS', 'Ch44': 'SIR',
    'Ch45': 'BAR', 'Ch46': 'LJE', 'Ch48': 'S3Y', 'Ch49': 'SUS', 'Ch50': 'BEL',
    'Ch51': '1MA', 'Ch52': '2MA', 'Ch53': '1ES', 'Ch54': 'MAN', 'Ch55': 'PS2',
    'Ch56': '3MA', 'Ch57': '2ES', 'Ch58': '4MA',
    'Ch59': 'MAT', 'Ch60': 'MRK', 'Ch61': 'LUK', 'Ch62': 'JHN', 'Ch63': 'ACT',
    'Ch64': 'ROM', 'Ch65': '1CO', 'Ch66': '2CO', 'Ch67': 'GAL', 'Ch68': 'EPH',
    'Ch69': 'PHP', 'Ch70': 'COL', 'Ch71': '1TH', 'Ch72': '2TH', 'Ch73': '1TI',
    'Ch74': '2TI', 'Ch75': 'TIT', 'Ch76': 'PHM', 'Ch77': 'HEB', 'Ch78': 'JAS',
    'Ch79': '1PE', 'Ch80': '2PE', 'Ch81': '1JN', 'Ch82': '2JN', 'Ch83': '3JN',
    'Ch84': 'JUD', 'Ch85': 'REV',
}
NT_CODES = set(list(FILE_TO_CODE.values())[-27:])

VERSE_ID = re.compile(r'^(Ch\d+a?)_Coogan_Bible_fn(\d+)_(\d+)$')
VERSE_HREF = re.compile(r'^(Ch\d+a?)_Coogan_Bible\.xhtml#\1_Coogan_Bible_fn(\d+)_(\d+)$')

# Never verse text: study notes, textual notes and their calls, boxed essays, figures,
# headings, Psalm superscriptions and book introductions (sparafl/spara).
TEXT_SKIP = {'div2-commentary', 'notegroup', 'xrefgrp', 'hr', 'boxi', 'figuregroup',
             'subtitle', 'chaptertitle', 'h1ib', 'sparafl', 'spara', 'editorial'}
BOXES = {'hr', 'boxi', 'figuregroup'}   # essays and figures: neither verse text nor notes
# The EPUB puts the chapter dropcap in front of a verse that straddles the chapter break
# and has no anchor where the new chapter starts: split those verses on these words.
STRADDLE = {('JHN', 7, 53): 'while Jesus went', ('REV', 12, 18): 'And I saw a beast'}
VOID = {'br', 'img', 'hr', 'meta', 'link', 'col', 'input', 'wbr', 'area', 'base'}


def link_target(href):
    """'Ch06_Coogan_Bible.xhtml#Ch06_Coogan_Bible_fn24_29' -> ('JOS', 24, 29)."""
    m = VERSE_HREF.match(href or '')
    if m and m.group(1) in FILE_TO_CODE:
        return (FILE_TO_CODE[m.group(1)], int(m.group(2)), int(m.group(3)))
    return None


class NoabParser(HTMLParser):
    """One book file -> verse texts + raw note event streams."""

    def __init__(self, code):
        super().__init__(convert_charrefs=True)
        self.code = code
        self.stack = []          # (tag, classes, is_verse_anchor)
        self.verses = {}         # (chapter, verse) -> [text chunks], document order
        self.cur = None
        self.paragraphs = []     # study-note paragraphs: lists of events
        self.textual = []        # textual notes: lists of events
        self.events = None       # event list being filled
        self.in_comm = False     # past <!--startfn/-->: study notes, no more verse text

    def _in(self, cls):
        return any(cls in c for _, c, _ in self.stack)

    def _open(self, tag, attrs, push):
        a = dict(attrs)
        classes = set((a.get('class') or '').split())
        if tag == 'div' and 'chaptertitle' in classes:
            classes = {'chapter'}   # Ch42 wraps its whole body in div.chaptertitle
        if tag == 'p' and (not classes or 'text-align:center' in (a.get('style') or '')):
            # centred labels ("Addition B", "Heb adds:") and the classless Ps 90 superscription
            classes = classes | {'editorial'}
        m = VERSE_ID.match(a.get('id') or '')
        if m:
            self.cur = (int(m.group(2)), int(m.group(3)))
            self.verses.setdefault(self.cur, [])
        if self.events is not None:
            if tag == 'b':
                self.events.append(('b', True))
            elif tag == 'a' and a.get('href'):
                ref = link_target(a['href'])
                if ref:
                    self.events.append(('link', ref))
                    classes = classes | {'_link'}
        if push:
            self.stack.append((tag, classes, bool(m)))
            if tag == 'p' and self.in_comm and self.events is None and not self._in('notegroup') \
                    and not any(c & BOXES for _, c, _ in self.stack):
                self.events = []
            elif tag == 'div' and 'note' in classes and self._in('notegroup'):
                self.events = []

    def handle_starttag(self, tag, attrs):
        self._open(tag, attrs, push=tag not in VOID)

    def handle_startendtag(self, tag, attrs):
        self._open(tag, attrs, push=False)

    def handle_endtag(self, tag):
        if tag in VOID or not any(t == tag for t, _, _ in self.stack):
            return
        while self.stack:
            t, classes, _ = self.stack.pop()
            if self.events is not None and t == 'b':
                self.events.append(('b', False))
            if self.events is not None and '_link' in classes:
                self.events.append(('/link',))
            if t == tag:
                break
        if self.events is not None:
            if tag == 'p' and self.in_comm and not self._in('notegroup'):
                self.paragraphs.append(self.events)
                self.events = None
            elif tag == 'div' and 'note' in classes:
                self.textual.append(self.events)
                self.events = None

    def handle_comment(self, data):
        # One per book file, right after the last verse. The study notes that follow are
        # not always wrapped in div.div2-commentary (1 Samuel, Nehemiah).
        if data.strip().startswith('startfn'):
            self.in_comm = True
            self.cur = None

    def handle_data(self, data):
        upper = self._in('sc')
        if self.events is not None:
            if self._in('enumer'):
                self.events.append(('label', data.strip()))
            elif not self._in('xrefgrp'):
                self.events.append(('t', data.upper() if upper else data))
            return
        if self.cur is None or any(anchor for _, _, anchor in self.stack):
            return
        if any(c & TEXT_SKIP for _, c, _ in self.stack):
            return
        self.verses[self.cur].append(data.upper() if upper else data)


# ---------------------------------------------------------------- notes

def ref_key(ref):
    return f"{ref[0]}.{ref[1]}.{ref[2]}"


def range_key(a, b):
    if a == b:
        return ref_key(a)
    if a[0] == b[0] and a[1] == b[1]:
        return f"{ref_key(a)}-{b[2]}"
    return f"{ref_key(a)}-{ref_key(b)}"


def plain(events):
    return ' '.join(''.join(e[1] for e in events if e[0] == 't').split())


VERSE_REL = re.compile(r'^vv?\.\s*(\d+)')
BOOK_NAME = re.compile(r'^(?:[1-4]\s?)?(?:[A-Z][A-Za-z]*\.?\s+)+(?=\d)')   # "Isa ", "1 Kings ", "Add Esth "
CHAP_VERSE = re.compile(r'^(\d+)[.:](\d+)')
NUMBER = re.compile(r'^(\d+)')


def links_in(events):
    """-> [(href ref, link text, index of the link event, index after its text)]"""
    out = []
    for i, e in enumerate(events):
        if e[0] == 'link':
            j = i + 1
            while j < len(events) and events[j][0] != '/link':
                j += 1
            out.append((e[1], plain(events[i + 1:j]), i, j + 1))
    return out


def read_ref(text, href, ctx, own):
    """Link text -> ((book, chapter, verse), new context).

    The EPUB's hrefs come from a generator that tracks a "current chapter" and often
    loses it: "v. 4" becomes chapter 4 (sometimes of another book), sub-lemma "24:" in
    Prov 6 becomes 24.1, a run of 1 Samuel 11 sub-lemmas points into chapter 10. The link
    text is always right, so it is read the way a reader would: ctx = (book, chapter)
    carried from the previous reference, own = the note's (book, chapter), for "v. 4".
    The href is trusted for the book of a text that names one ("Isa 40.11"), and for an
    explicit "C.V" whose chapter and verse it agrees with (the book name is often
    outside the link: "Gen <a>1.22</a>").
    """
    m = VERSE_REL.match(text)
    if m:
        return (own[0], own[1], int(m.group(1))), own
    m = BOOK_NAME.match(text)
    if m:
        rest = text[m.end():]
        cv = CHAP_VERSE.match(rest)
        ref = (href[0], int(cv.group(1)), int(cv.group(2))) if cv \
            else (href[0], int(NUMBER.match(rest).group(1)), 1)
        return ref, ref[:2]
    cv = CHAP_VERSE.match(text)
    if cv:
        c, v = int(cv.group(1)), int(cv.group(2))
        ref = href if href[1:] == (c, v) else (ctx[0], c, v)
        return ref, ref[:2]
    n = NUMBER.match(text)
    if n:
        return (ctx[0], ctx[1], int(n.group(1))), ctx
    return href, href[:2]   # "ch. 5" and other forms: nothing better than the href


def collect_refs(events, own):
    """Verse references of a note body, in reading order; 'A–B' is one range."""
    refs, ctx, links, k = [], own, links_in(events), 0
    while k < len(links):
        href, text, _, after = links[k]
        if re.fullmatch(r'\d+[a-d]?', text) and plain(events[after:after + 1]).startswith(':'):
            ctx = own   # unbolded sub-lemma ("2:" in Ps 23): back to the note's chapter
        a, ctx = read_ref(text, href, ctx, own)
        if k + 1 < len(links) and plain(events[after:links[k + 1][2]]) in ('–', '-'):
            b, ctx = read_ref(links[k + 1][1], links[k + 1][0], ctx, own)
            refs.append(range_key(a, b))
            k += 2
            continue
        refs.append(ref_key(a))
        k += 1
    return list(dict.fromkeys(refs))


def split_bold(events):
    """Split a paragraph into ('b', events) and ('t', events) segments."""
    segs, cur, in_b = [], [], False
    for e in events:
        if e[0] == 'b':
            if cur:
                segs.append(('b' if in_b else 't', cur))
            cur, in_b = [], e[1]
        else:
            cur.append(e)
    if cur:
        segs.append(('b' if in_b else 't', cur))
    return segs


def lemma_scope(code, head, last, valid, stats):
    """Head events of a note -> (start, end) refs, or None if unresolvable.

    last = start (book, chapter, verse) of the previous lemma, the context of bare
    sub-lemmas ("8:"); valid = the book's (chapter, verse) anchors. Notes run in verse
    order, so a bare verse lower than the previous one has usually rolled over into the
    next chapter ("10.27b–11.15:" then "2–3:" is 11.2-3). Candidate chapters are tried in
    that order (next, same, the href's) and the first whose start and end exist wins:
    a typo such as "21:" for "7–21:" (Gen 15) then cannot drag what follows into Gen 16.
    """
    links = links_in(head)
    before = plain(head).split(':')[0]
    bare = re.search(r'(?:^|\s)(\d+)[a-d]?(?:\s*[–-]\s*\d+[a-d]?)?\s*$', before)
    rolled = bool(last and bare and int(bare.group(1)) < last[2] and not CHAP_VERSE.search(before))
    if links:
        base = last[1] if last else links[0][0][1]
        found = []
        for chapter in ([base + 1] if rolled else []) + [base, links[0][0][1]]:
            ctx = (code, chapter)
            start, ctx = read_ref(links[0][1], links[0][0], ctx, ctx)
            end = start
            if len(links) > 1 and '–' in plain(head[links[0][3]:links[1][2]]):
                end, _ = read_ref(links[1][1], links[1][0], ctx, ctx)
            found.append((start, end))
            if start[0] == code and start[1:] in valid and end[1:] in valid:
                break
        else:
            start, end = found[1 if rolled else 0]   # nothing exists: same chapter as before
        if start != links[0][0]:
            stats['retargeted_lemmas'] += 1
        if start[0] == code:
            return start, end
    # lemma without links: read its text ("Chs 21–24", "1.11–30", "43,44", "Superscription")
    m = re.search(r'Chs?\.?\s*(\d+)\s*[–-]\s*(\d+)', before)
    if m:
        return (code, int(m.group(1)), 1), (code, int(m.group(2)), 0)
    cv = CHAP_VERSE.match(before)
    if cv:
        start = (code, int(cv.group(1)), int(cv.group(2)))
        e = re.search(r'[–-]\s*(?:(\d+)[.:])?(\d+)', before)
        end = (code, int(e.group(1) or start[1]), int(e.group(2))) if e else start
        return start, end
    if last is None:
        return None
    chapter = last[1] + rolled
    if 'Superscription' in before:
        return (code, chapter, 1), (code, chapter, 1)
    n = bare or re.match(r'(\d+)', before)
    if n:
        return (code, chapter, int(n.group(1))), (code, chapter, int(n.group(1)))
    return None


def build_study_notes(code, paragraphs, valid, stats):
    notes, note, last = [], None, None
    for events in paragraphs:
        for kind, seg in split_bold(events):
            head = kind == 'b' and ':' in plain(seg)
            scope = lemma_scope(code, seg, last, valid, stats) if head else None
            if head:
                stats['heads'] += 1
            if scope:
                start, end = scope
                last = start
                title = plain(seg).split(':', 1)[1].strip() or None
                note = {'id': f"{code}.sn.{len(notes) + 1:04d}", 'kind': 'study', 'book': code,
                        '_here': (code, start[1]),
                        'start': ref_key(start),
                        'end': ref_key(end) if end[2] else f"{end[0]}.{end[1]}",
                        'title': title, 'label': None, '_head': seg, '_body': []}
                notes.append(note)
            elif note is not None:
                if head:
                    stats['unresolved'].append(f"{code}: {plain(seg)[:60]}")
                note['_body'].extend(seg)
            # text before the first lemma of a book (none observed) is dropped
    for n in notes:
        body_refs = collect_refs(n['_body'], n.pop('_here'))   # lemma links are in _head
        n['text'] = plain(n.pop('_head') + n['_body'])
        n['refs'] = [r for r in body_refs if r != n['start']]
        n.pop('_body')
    return notes


def build_textual_notes(code, raw_notes, valid, stats):
    notes = []
    for events in raw_notes:
        label = next((e[1] for e in events if e[0] == 'label'), None)
        segs = split_bold(events)
        head = next((s for k, s in segs if k == 'b'), [])
        scope = lemma_scope(code, head, None, valid, stats) if links_in(head) else None
        if not scope:
            stats['textual_unanchored'] += 1
            continue
        start, end = scope
        body = [e for k, s in segs if k != 'b' for e in s]
        notes.append({'id': f"{code}.tn.{len(notes) + 1:04d}", 'kind': 'textual', 'book': code,
                      'start': ref_key(start), 'end': ref_key(end), 'title': None,
                      'label': label, 'text': plain([e for e in events if e[0] != 'label']),
                      'refs': collect_refs(body, start[:2])})
    return notes


def write_notes(notes):
    os.makedirs(NOTES_DIR, exist_ok=True)
    with open(os.path.join(NOTES_DIR, 'noab_notes.json'), 'w', encoding='utf-8') as f:
        json.dump({'version': '1.0',
                   'description': 'New Oxford Annotated Bible, 6th ed. (NRSVue): study and textual notes',
                   'notes': notes}, f, ensure_ascii=False)

    # Cross-references only: the note text itself is read from noab_notes.json
    # by `biblecli --study`, so repeating it here would show it twice with -c.
    buckets = {'ot': [], 'nt': []}
    for n in notes:
        if not n['refs']:
            continue
        buckets['nt' if n['book'] in NT_CODES else 'ot'].append({
            'source': n['start'],
            'relations': [{'target': r, 'type': 'parallel', 'note': ''} for r in n['refs']]})
    for scope, entries in buckets.items():
        with open(os.path.join(NOTES_DIR, f'references_{scope}_noab.json'), 'w', encoding='utf-8') as f:
            json.dump({'version': '1.0',
                       'description': f'New Oxford Annotated Bible notes ({scope.upper()}), '
                                      f'generated by scripts/converters/convert_nrsv_epub.py',
                       'cross_references': entries}, f, ensure_ascii=False)
    print(f"Notes written in {NOTES_DIR}")


# ---------------------------------------------------------------- Text-Fabric

def write_tf_files(words):
    """Same layout as convert_tob_epub.py: word slots, book/chapter/verse nodes."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    word_count = len(words)
    books, chapters, verses = {}, {}, {}
    for i, (_, b, c, v) in enumerate(words, start=1):
        for d, k in ((books, b), (chapters, (b, c)), (verses, (b, c, v))):
            d.setdefault(k, [i, i])[1] = i

    nodes, curr = [], word_count + 1
    starts = {}
    for otype, d in (('book', books), ('chapter', chapters), ('verse', verses)):
        starts[otype] = curr
        for k, (lo, hi) in d.items():
            key = k if isinstance(k, tuple) else (k,)
            nodes.append((curr, otype, key, lo, hi))
            curr += 1
    max_node = curr - 1

    header = "@node\n@valueType={}\n@writtenBy=convert_nrsv_epub.py\n\n"
    with open(os.path.join(OUTPUT_DIR, 'otype.tf'), 'w', encoding='utf-8') as f:
        f.write("@node\n@valueType=str\n@writtenBy=convert_nrsv_epub.py\n@date=2026\n"
                "@name=NRSV Updated Edition (New Oxford Annotated Bible)\n\n")
        f.write(f"1-{word_count}\tword\n")
        f.write(f"{starts['book']}-{starts['chapter'] - 1}\tbook\n")
        f.write(f"{starts['chapter']}-{starts['verse'] - 1}\tchapter\n")
        f.write(f"{starts['verse']}-{max_node}\tverse\n")
    with open(os.path.join(OUTPUT_DIR, 'oslots.tf'), 'w', encoding='utf-8') as f:
        f.write("@edge\n@valueType=str\n@edgeValues=false\n@writtenBy=convert_nrsv_epub.py\n\n")
        for n, _, _, lo, hi in nodes:
            f.write(f"{n}\t{lo}-{hi}\n")
    with open(os.path.join(OUTPUT_DIR, 'text.tf'), 'w', encoding='utf-8') as f:
        f.write("@node\n@valueType=str\n@writtenBy=convert_nrsv_epub.py\n@language=en\n\n")
        for w in words:
            f.write(f"{w[0]}\n")
    with open(os.path.join(OUTPUT_DIR, 'book.tf'), 'w', encoding='utf-8') as f:
        f.write(header.format('str'))
        for n, _, key, _, _ in nodes:
            f.write(f"{n}\t{key[0]}\n")
    with open(os.path.join(OUTPUT_DIR, 'chapter.tf'), 'w', encoding='utf-8') as f:
        f.write(header.format('int'))
        for n, otype, key, _, _ in nodes:
            if otype != 'book':
                f.write(f"{n}\t{key[1]}\n")
    with open(os.path.join(OUTPUT_DIR, 'verse.tf'), 'w', encoding='utf-8') as f:
        f.write(header.format('int'))
        for n, otype, key, _, _ in nodes:
            if otype == 'verse':
                f.write(f"{n}\t{key[2]}\n")
    with open(os.path.join(OUTPUT_DIR, 'otext.tf'), 'w', encoding='utf-8') as f:
        f.write("@config\n@fmt:text-orig-full={text} \n@sectionTypes=book,chapter,verse\n"
                "@sectionFeatures=book,chapter,verse\n\n")
    print(f"TF files generated in {OUTPUT_DIR}")


# ---------------------------------------------------------------- main

def convert():
    texts = {}   # (book, chapter, verse) -> text, document order
    notes = []
    stats = {'heads': 0, 'unresolved': [], 'textual_unanchored': 0, 'empty': [], 'reordered': [],
             'retargeted_lemmas': 0}
    for prefix, code in FILE_TO_CODE.items():
        path = os.path.join(INPUT_DIR, f'{prefix}_Coogan_Bible.xhtml')
        p = NoabParser(code)
        with open(path, encoding='utf-8') as f:
            p.feed(f.read())
        book = {k: ' '.join(''.join(chunks).split()) for k, chunks in p.verses.items()}
        for (b, c, v), marker in STRADDLE.items():
            if b == code:
                # dropcap text ("[[" in John) goes back in front of the straddling verse
                head, _, tail = book[(c, v)].partition(marker)
                book[(c, v)] = ' '.join(filter(None, (book[(c + 1, 1)], head.strip())))
                book[(c + 1, 1)] = marker + tail
        order = list(book)
        runs = [c for i, (c, _) in enumerate(order) if i == 0 or order[i - 1][0] != c]
        if len(runs) != len(set(runs)):
            # TF chapter nodes must be contiguous: fall back to numeric (Vulgate/KJV) order.
            # Greek Esther interleaves its Additions (chs 11-16) inside chs 1-10; John and
            # Revelation only have the STRADDLE dropcap out of place.
            order.sort()
            stats['reordered'].append(code)
        for (c, v) in order:
            if book[(c, v)]:
                texts[(code, c, v)] = book[(c, v)]
            else:   # anchor with no text: verse omitted by NRSVue (Sir 11.15, Gk Esth 5.1)
                stats['empty'].append(f"{code} {c}:{v}")
        notes += build_study_notes(code, p.paragraphs, set(p.verses), stats)
        notes += build_textual_notes(code, p.textual, set(p.verses), stats)

    words = [(w, b, c, v) for (b, c, v), t in texts.items() for w in t.split()]

    # --- self-check: fails loudly if the EPUB layout is not the one this was written for
    assert len({b for b, _, _ in texts}) == 84, "expected 84 books"
    assert len(stats['empty']) <= 5, stats['empty']
    seen, last = set(), None
    for b, c, _ in texts:   # chapters must be contiguous or TF chapter nodes overlap
        if (b, c) != last:
            assert (b, c) not in seen, f"chapter {b} {c} is split in the EPUB"
            seen.add((b, c))
            last = (b, c)
    assert texts[('GEN', 1, 1)].startswith('When God began to create'), texts[('GEN', 1, 1)]
    assert texts[('PSA', 3, 1)].startswith('O LORD, how many'), texts[('PSA', 3, 1)]
    assert texts[('JHN', 8, 1)] == 'while Jesus went to the Mount of Olives.', texts[('JHN', 8, 1)]
    assert texts[('REV', 13, 1)].startswith('And I saw a beast rising'), texts[('REV', 13, 1)]
    assert texts[('GEN', 50, 26)].endswith('placed in a coffin in Egypt.'), texts[('GEN', 50, 26)]
    study = [n for n in notes if n['kind'] == 'study']
    textual = [n for n in notes if n['kind'] == 'textual']
    assert len(study) >= 12000 and len(textual) >= 6000, (len(study), len(textual))
    assert len(stats['unresolved']) <= stats['heads'] * 0.01, stats['unresolved'][:20]
    assert any(n['start'] == 'GEN.1.1' and n['text'].endswith('Or In the beginning God created')
               for n in textual)
    gen = [n for n in study if n['start'] == 'GEN.1.1' and n['end'] == 'GEN.2.3']
    assert gen and gen[0]['title'].startswith('Creation culminating in Sabbath'), gen
    assert any('JOS.24.29' in n['refs'] for n in study if n['book'] == 'GEN')
    assert any(n['start'] == 'PRO.6.24' and n['end'] == 'PRO.6.26' for n in study)   # href says 24.1
    assert any(n['start'] == '1SA.11.10' and 'give ourselves up' in n['text'] for n in study)
    assert any({'JER.12.7-9', 'JER.12.14-15'} <= set(n['refs'])    # "vv. 7–9 and 14–15"
               for n in study if n['start'] == 'JER.12.14')
    ps23 = next(n for n in study if n['start'] == 'PSA.23.1')   # "vv. 4a" link re-targeted
    assert 'PSA.23.4' in ps23['refs'] and not {'PSA.4.1', 'PSA.4.5', 'PSA.2.1'} & set(ps23['refs']), ps23['refs']

    def exists(key):
        b, c, v = key.split('-')[0].split('.')[:3]
        return (b, int(c), int(v)) in texts
    dangling = [n['start'] for n in notes if not exists(n['start'])] + \
               [r for n in notes for r in n['refs'] if not exists(r)]
    assert len(dangling) <= 0.01 * len(notes), dangling[:20]

    print(f"Books: 84, verses: {len(texts)}, words: {len(words)}, empty anchors skipped: {stats['empty']}, reordered: {stats['reordered']}")
    print(f"Study notes: {len(study)}, textual notes: {len(textual)}, "
          f"unresolved lemmas: {len(stats['unresolved'])}, "
          f"unanchored textual notes: {stats['textual_unanchored']}, "
          f"lemmas re-targeted from their text: {stats['retargeted_lemmas']}, "
          f"cross-references: {sum(len(n['refs']) for n in notes)}, "
          f"pointing at a verse NRSVue does not have: {len(dangling)}")
    for u in stats['unresolved']:
        print(f"  unresolved lemma (kept in previous note): {u}")
    print("Longest verses (check for leaked annotation text):")
    for k, t in sorted(texts.items(), key=lambda kv: -len(kv[1]))[:5]:
        print(f"  {k}: {len(t)} chars: {t[:90]}...")

    write_tf_files(words)
    write_notes(notes)


if __name__ == '__main__':
    convert()
