import json
import os
from collections import defaultdict
from typing import List

from src.domain.models import StudyNote
from src.ports.study_notes_provider import StudyNotesProvider

# Copyrighted (New Oxford Annotated Bible): kept next to the NRSV dataset,
# outside this public repository. Written by scripts/converters/convert_nrsv_epub.py.
NOAB_NOTES_PATH = os.path.expanduser("~/text-fabric-data/NRSV/notes/noab_notes.json")


def _cv(ref):
    """'GEN.1.3' -> (1, 3)."""
    _, ch, vs = ref.split(".")
    return int(ch), int(vs)


class NoabNotesAdapter(StudyNotesProvider):
    def __init__(self, path: str = NOAB_NOTES_PATH):
        self.path = path
        self._by_book = None

    def _load(self):
        self._by_book = defaultdict(list)
        if not os.path.exists(self.path):
            return  # No NRSV installed: no notes, not an error.
        with open(self.path, encoding="utf-8") as f:
            records = json.load(f)["notes"]
        for r in records:
            try:
                start, end = _cv(r["start"]), _cv(r["end"])
            except (ValueError, AttributeError):
                continue  # Malformed range in the source edition (e.g. PS2.151.x).
            note = StudyNote(id=r["id"], kind=r["kind"], book_code=r["book"],
                             start=r["start"], end=r["end"], text=r["text"],
                             label=r.get("label"), title=r.get("title"))
            self._by_book[r["book"]].append((start, end, note))

    def get_notes(self, book_code: str, chapter: int, verse: int) -> List[StudyNote]:
        if self._by_book is None:
            self._load()
        cv = (chapter, verse)
        # ponytail: linear scan of the book (~2000 notes at most); bisect on start if a chapter read gets slow.
        hits = [(s, e, n) for s, e, n in self._by_book.get(book_code, []) if s <= cv <= e]
        hits.sort(key=lambda h: (h[2].kind != "study", h[0], (-h[1][0], -h[1][1])))
        return [n for _, _, n in hits]
