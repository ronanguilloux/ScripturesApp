"""Oxford study notes: range coverage, nesting order, one display per passage.

Uses a small JSON written to tmp_path, never ~/text-fabric-data.
"""
import json
import os
import sys

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.adapters.noab_notes_adapter import NoabNotesAdapter
from src.application.use_cases.search import SearchBibleUseCase
from src.book_normalizer import BookNormalizer
from src.domain.models import Language, Verse


def _note(id, start, end, kind="study", label=None):
    return {"id": id, "kind": kind, "book": "ACT", "start": start, "end": end,
            "title": None, "label": label, "text": f"text {id}", "refs": []}


@pytest.fixture
def adapter(tmp_path):
    path = tmp_path / "noab_notes.json"
    notes = [
        _note("tn", "ACT.1.3", "ACT.1.3", kind="textual", label="a"),
        _note("verse", "ACT.1.3", "ACT.1.3"),
        _note("section", "ACT.1.1", "ACT.2.3"),
        _note("book", "ACT.1.1", "ACT.28.31"),
        _note("bad", "PS2.151.1", "PS2.151.x"),
    ]
    path.write_text(json.dumps({"notes": notes}), encoding="utf-8")
    return NoabNotesAdapter(str(path))


def ids(notes):
    return [n.id for n in notes]


def test_range_covers_every_verse_it_spans(adapter):
    assert "section" in ids(adapter.get_notes("ACT", 1, 3))
    assert "section" in ids(adapter.get_notes("ACT", 2, 3))
    assert "section" not in ids(adapter.get_notes("ACT", 2, 4))


def test_widest_first_textual_last(adapter):
    assert ids(adapter.get_notes("ACT", 1, 3)) == ["book", "section", "verse", "tn"]


def test_missing_file_means_no_notes(tmp_path):
    assert NoabNotesAdapter(str(tmp_path / "absent.json")).get_notes("ACT", 1, 1) == []


class _Provider:
    def normalize_reference(self, ref):
        chap, _, verse = ref.removeprefix("Ac ").partition(":")
        return ("ACT", int(chap), int(verse or 0))

    def get_verse(self, book, chapter, verse, version="N1904"):
        return Verse(book_code=book, chapter=chapter, verse=verse, text="t",
                     language=Language.ENGLISH, version=version)


@pytest.fixture
def use_case(adapter):
    normalizer = BookNormalizer("data")
    return SearchBibleUseCase(_Provider(), None, normalizer, study_notes=adapter)


def test_a_note_shows_once_per_passage(use_case):
    resp = use_case.execute("Ac 1:1-3", translations=["nrsv"], show_study=True)
    assert [ids(v.study_notes) for v in resp.verses] == [
        ["book", "section"], [], ["verse", "tn"]]


def test_no_notes_unless_asked(use_case):
    resp = use_case.execute("Ac 1:3", translations=["nrsv"])
    assert all(v.study_notes == [] for v in resp.verses)
