import pytest
import sys
import os

# Ensure src is in path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from book_normalizer import BookNormalizer

@pytest.fixture
def data_dir():
    # Use the real data directory for now to verify integration with the real JSON
    # In a pure unit test, we would mock the file read.
    return os.path.join(os.path.dirname(__file__), '..', 'data')

@pytest.fixture
def normalizer(data_dir):
    return BookNormalizer(data_dir)

def test_normalization_valid(normalizer):
    # Test French input
    res = normalizer.normalize_reference("Mc 1:1")
    assert res is not None
    assert res[3] == "MRK.1.1"

    # Test English input
    res = normalizer.normalize_reference("Mark 1:1")
    assert res is not None
    assert res[3] == "MRK.1.1"

    res = normalizer.normalize_reference("John 1:1")
    assert res is not None
    assert res[3] == "JHN.1.1"

def test_normalization_with_full_name(normalizer):
    res = normalizer.normalize_reference("Jean 3:16")
    assert res is not None
    assert res[3] == "JHN.3.16"

def test_normalization_invalid(normalizer):
    res = normalizer.normalize_reference("InvalidBook 1:1")
    assert res is None

def test_abbreviations_loaded(normalizer):
    assert "Mc" in normalizer.abbreviations
    assert "Jn" in normalizer.abbreviations
    assert "Gn" in normalizer.abbreviations
    assert "Mt" in normalizer.abbreviations

def test_lxx_abbreviations_lookup(normalizer):
    # Verify that LXX-specific abbreviations are resolved
    lxx_cases = {
        "2Kgs": "2KI",
        "1Kgs": "1KI",
        "Exod": "EXO",
        "Qoh": "ECC",
        "Cant": "SNG"
    }
    
    for abbr, expected_code in lxx_cases.items():
        res = normalizer.normalize_reference(f"{abbr} 1:1")
        assert res is not None, f"Failed to normalize {abbr}"
        assert res[0] == expected_code, f"Expected {expected_code} for {abbr}, got {res[0]}"

def test_comprehensive_aliases(normalizer):
    cases = [
        ("Gn 1:1", "GEN"),
        ("Gen 1:1", "GEN"),
        ("Genèse 1:1", "GEN"),
        ("Genesis 1:1", "GEN"),
        ("Ex 1:1", "EXO"),
        ("Exode 1:1", "EXO"),
        ("Exodus 1:1", "EXO"),
        ("Mc 1:1", "MRK"),
        ("Marc 1:1", "MRK"),
        ("Mark 1:1", "MRK"),
        ("1 S 1:1", "1SA"),
        ("1 Samuel 1:1", "1SA"),
        ("2 R 1:1", "2KI"),
        ("2 Kings 1:1", "2KI"),
    ]
    for ref, expected_code in cases:
        res = normalizer.normalize_reference(ref)
        assert res is not None, f"Failed to normalize {ref}"
        assert res[0] == expected_code, f"Expected {expected_code} for {ref}, got {res[0]}"

def test_normalization_spaces_in_book_names(normalizer):
    # Test books with spaces in names (Commit c7ebbb8 verification)
    
    # "1 John" -> "1JN"
    res = normalizer.normalize_reference("1 John 1:1")
    assert res is not None
    assert res[0] == "1JN"

    # "Song of Songs" -> "SNG" (Assuming SNG is the code, or Cant)
    # Let's check a known one with spaces if available in aliases, e.g. "1 Samuel"
    res = normalizer.normalize_reference("1 Samuel 1:1")
    assert res is not None
    assert res[0] == "1SA"
    
    # "1_Samuel" (underscore input)
    res = normalizer.normalize_reference("1_Samuel 1:1")
    assert res is not None
    assert res[0] == "1SA"


def test_apocrypha_references(normalizer):
    # Books of the NRSV Apocrypha that are not in TOB/BJ, English and French forms
    cases = {
        "Add Esth 11:2": "ESG.11.2", "Est gr 3:13": "ESG.3.13",
        "Let Jer 1:3": "LJE.1.3", "Pr Azar 1:1": "S3Y.1.1", "Sus 1:2": "SUS.1.2",
        "Bel 1:1": "BEL.1.1", "1 Esd 1:1": "1ES.1.1", "3 Esd 1:1": "1ES.1.1",
        "Pr Man 1:5": "MAN.1.5", "3 Macc 2:1": "3MA.2.1", "2 Esd 3:1": "2ES.3.1",
        "4 Esd 3:1": "2ES.3.1", "4 Macc 1:1": "4MA.1.1",
        "Ps 151:1": "PS2.1.1", "Ps 151": "PS2.1",
        "Esd 1:1": "EZR.1.1", "Est 1:1": "EST.1.1", "Ps 150:6": "PSA.150.6",
    }
    for ref, expected in cases.items():
        res = normalizer.normalize_reference(ref)
        assert res is not None and res[3] == expected, (ref, res)


def test_tob_2010_names(normalizer):
    # TOB 2010 spellings and sigles (Es, Nahoum, Qohélet, Tobit, Siracide, Pr Man),
    # alongside the older names still in use
    cases = {
        "Es 53:4": "ISA.53.4", "Is 53:4": "ISA.53.4", "Nahoum 1:1": "NAH.1.1",
        "Habaquq 2:4": "HAB.2.4", "Qohélet 1:2": "ECC.1.2",
        "Tobit 1:1": "TOB.1.1", "Tobie 1:1": "TOB.1.1",
        "Siracide 1:1": "SIR.1.1", "Ecclésiastique 1:1": "SIR.1.1", "Si 1:1": "SIR.1.1",
        "Pr Man 1:1": "MAN.1.1", "Ne 2:1": "NEH.2.1", "Né 2:1": "NEH.2.1",
    }
    for ref, expected in cases.items():
        res = normalizer.normalize_reference(ref)
        assert res is not None and res[3] == expected, (ref, res)


def test_every_name_of_the_reference_table_resolves(normalizer):
    """docs/reference/book_names_editions.json lists, for each book, its BJ, TOB and
    NRSVue names and its BJ/TOB/OSIS/USFM codes. Each must lead to that book."""
    import json
    import re
    path = os.path.join(os.path.dirname(__file__), '..', 'docs', 'reference', 'book_names_editions.json')
    with open(path, encoding='utf-8') as f:
        books = json.load(f)["books"]
    # ponytail: our codes still differ from USFM for these three (TODO 4.4).
    ours = {"EZK": "EZE", "JOL": "JOE", "NAM": "NAH"}
    core = lambda s: re.sub(r"\s*\(.*\)", "", s).strip() if s else s
    failures = []
    for b in books:
        usfm = b["codes"]["usfm"]
        if usfm == "DAG":  # stored split, as S3Y / SUS / BEL
            continue
        code = ours.get(usfm, usfm)
        forms = [b["codes"]["bj"], b["codes"]["tob"], b["codes"]["osis"], usfm,
                 core(b["name_fr_bj"]), core(b["name_fr_tob"]), b["name_en_nrsvue"]]
        for form in filter(None, forms):
            ref = f"{form}:1" if form == "Ps 151" else f"{form} 1:1"
            res = normalizer.normalize_reference(ref)
            if not res or res[0] != code:
                failures.append((ref, code, res))
    assert not failures, failures
