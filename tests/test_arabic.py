import json
import pytest
from shamy_arabic import (normalize, strip_diacritics, to_ascii_digits, squeeze_repeats,
                          arabizi_to_arabic, is_arabizi, DialectClassifier, predict_dialect, DIALECTS)
from shamy_arabic._corpus import TRAIN, TEST


def test_strip_diacritics():
    assert strip_diacritics("مُحَمَّدٌ") == "محمد"
    assert strip_diacritics("كـــتاب") == "كتاب"

def test_digits_and_repeats():
    assert to_ascii_digits("٢٠٢٤ و۱۲") == "2024 و12"
    assert squeeze_repeats("جداااا", 1) == "جدا"
    assert squeeze_repeats("هههه", 2) == "هه"

def test_normalize_defaults():
    assert normalize("أَحْمَد  إبراهيم آمن؟") == "احمد ابراهيم امن?"
    assert normalize("مصرررر ٣") == "مصر 3"
    assert normalize("على", ya=True) == "علي"
    assert normalize("مدرسة", ta_marbuta=True) == "مدرسه"
    assert normalize("مدرسة") == "مدرسة"

@pytest.mark.parametrize("options,src,expected", [
    ({"alef": False}, "أحمد", "أحمد"),
    ({"digits": False}, "٣", "٣"),
    ({"punct": False}, "متى؟", "متى؟"),
    ({"repeats": 0}, "جدااااا", "جدااااا"),
    ({"diacritics": False}, "كِــتاب", "كِتاب"),
])
def test_normalize_disabled_steps(options, src, expected):
    assert normalize(src, **options) == expected

@pytest.mark.parametrize("src,exp", [
    ("ana", "انا"),
    ("ezayak ya habibi", "ازيك يا حبيبي"),
    ("3arabi", "عربي"),
    ("7abibi", "حبيبي"),
    ("shukran", "شكرا"),
    ("sa7 w mesh kteer", "صح و مش كتير"),
    ("ma3lesh", "معلش"),
    ("el kitab", "ال كتاب"),
    ("elkitab", "الكتاب"),
    ("2ahwa", "قهوة"),
    ("mohamed 2024", "محمد 2024"),
])
def test_arabizi_cases(src, exp):
    assert arabizi_to_arabic(src) == exp

def test_arabizi_digits_letters_and_digraphs():
    out = arabizi_to_arabic("sh5s")
    assert out.startswith("ش") and "خ" in out
    assert "غ" in arabizi_to_arabic("8ali") and "ق" in arabizi_to_arabic("9alb")
    assert "ط" in arabizi_to_arabic("6ayyib")

@pytest.mark.parametrize("src,exp", [
    ("ana 3ayez a2ol 7aga", "انا عايز اقول حاجة"),
    ("3ayez 7aga", "عايز حاجة"),
    ("a2olak", "اقولك"),
    ("howa 3ayez y2ol 7aga", "هو عايز يقول حاجة"),
    ("e7na 3ayezin n2ol 7aga", "احنا عايزين نقول حاجة"),
    ("ana raye7 el madrasa", "انا رايح ال مدرسة"),
    ("madrasa", "مدرسة"),
    ("el7aga", "الحاجة"),
    ("hona", "هنا"),
    ("3ashan keda", "عشان كده"),
    ("2alb", "قلب"),
])
def test_arabizi_egyptian_words(src, exp):
    """Regression tests for the words the letter rules used to mangle:
    2 as qaf, word-final -a as ta marbuta, and common Egyptian lexicon entries."""
    assert arabizi_to_arabic(src) == exp


def test_arabizi_keeps_punctuation_and_arabic():
    assert arabizi_to_arabic("ahlan, ezayak?") == "اهلا، ازيك؟"
    assert arabizi_to_arabic("مرحبا") == "مرحبا"

def test_is_arabizi():
    assert is_arabizi("ana 3ayez a2ol 7aga")
    assert is_arabizi("ezayak ya habibi")
    assert not is_arabizi("Hello how are you doing today")
    assert not is_arabizi("مرحبا")
    assert not is_arabizi("")

def test_classifier_heldout_accuracy():
    clf = DialectClassifier().fit(TRAIN)
    acc = clf.accuracy(TEST)
    print("held-out accuracy", acc)
    assert acc >= 0.8


def test_classifier_accuracy_handles_empty_data():
    clf = DialectClassifier().fit(TRAIN)
    assert clf.accuracy({}) == 0.0
    assert clf.accuracy([]) == 0.0
    assert clf.accuracy([("ازيك يا باشا", "EGY")]) == 1.0

def test_classifier_known_sentences():
    assert predict_dialect("ازيك يا باشا عامل ايه النهاردة") == "EGY"
    assert predict_dialect("شو بدك تعمل هلق") == "LEV"
    assert predict_dialect("ابغى اروح الحين وش تبي") == "GLF"
    assert predict_dialect("واش نتا غادي تجي دابا بزاف") == "MAG"
    assert predict_dialect("يجب علينا أن نحافظ على البيئة") == "MSA"

def test_proba_and_save_load(tmp_path):
    clf = DialectClassifier().fit(TRAIN)
    p = clf.predict_proba("انا مش عارف ايه ده")
    assert abs(sum(p.values()) - 1) < 1e-9 and set(p) == set(DIALECTS)
    f = tmp_path / "m.json"; clf.save(f)
    clf2 = DialectClassifier.load(f)
    assert clf2.predict("ايه الحلاوة دي") == clf.predict("ايه الحلاوة دي")

def test_pipeline_arabizi_then_dialect():
    assert predict_dialect(arabizi_to_arabic("ezayak ya basha eh el a5bar")) == "EGY"


@pytest.mark.parametrize("src,exp", [
    ("kter", "كتير"),
    ("awiy", "اوي"),
    ("gdn", "جدا"),
    ("masa", "مساء"),
    ("masaa", "مساء"),
    ("masa el5eer", "مساء الخير"),
])
def test_arabizi_variants_kept(src, exp):
    """Spellings that must keep working alongside each other.

    awiy and masaa were added by a contributor; kter, gdn and masa were
    accidentally dropped in the same change and are restored here, so the
    greeting "masa el5eer" converts to مساء الخير again.
    """
    assert arabizi_to_arabic(src) == exp


def test_estethmar_word():
    """Word contributed in PR #16."""
    assert arabizi_to_arabic("estethmar") == "استثمار"


def test_names_saad_soad():
    from shamy_arabic import arabizi_to_arabic
    assert arabizi_to_arabic("saad") == "سعد"
    assert arabizi_to_arabic("Saad") == "سعد"
    assert arabizi_to_arabic("soad") == "سعاد"


def test_ta5asous():
    from shamy_arabic import arabizi_to_arabic
    assert arabizi_to_arabic("ta5asous") == "تخصص"


@pytest.mark.parametrize("word,expected", [
    ("elephant", "البهنت"),   # "ph" is not Arabizi: the el- is part of the word, not the article
    ("alien", "الين"),        # "ie" is not an Arabizi vowel pair
    ("election", "الكتيون"),  # "io" is not an Arabizi vowel pair
    ("eloua", "الوة"),        # "ua" follows the allowed "ou" and overlaps with it
])
def test_el_al_prefix_not_taken_for_english_spellings(word, expected):
    assert arabizi_to_arabic(word) == expected
    # the old behaviour split off the article and converted the rest on its own
    assert arabizi_to_arabic(word) != "ال" + arabizi_to_arabic(word[2:])


@pytest.mark.parametrize("word,expected", [("el3eb", "العب"), ("elkheir", "الخير")])
def test_el_prefix_kept_for_arabizi_words(word, expected):
    assert arabizi_to_arabic(word) == expected
    assert arabizi_to_arabic(word.replace("el", "al", 1)) == expected


@pytest.mark.parametrize("keep", [0, -1])
def test_squeeze_repeats_rejects_keep_below_one(keep):
    with pytest.raises(ValueError):
        squeeze_repeats("aaab", keep)


def test_normalize_repeats_zero_leaves_repeats_alone():
    assert normalize("مصرررر", repeats=0) == "مصرررر"
    assert squeeze_repeats("aaab", 1) == "ab"


def test_version_matches_pyproject():
    import pathlib
    import re
    import shamy_arabic

    pyproject = pathlib.Path(__file__).resolve().parents[1] / "pyproject.toml"
    match = re.search(r'^version\s*=\s*"([^"]+)"', pyproject.read_text(encoding="utf-8"), re.MULTILINE)
    assert match is not None
    assert shamy_arabic.__version__ == match.group(1)

@pytest.mark.parametrize("missing_key", ["alpha", "counts", "priors"])
def test_classifier_load_rejects_missing_model_keys(tmp_path, missing_key):
    model = {"alpha": 0.3, "counts": {}, "priors": {}}
    del model[missing_key]
    path = tmp_path / "invalid-model.json"
    path.write_text(json.dumps(model), encoding="utf-8")

    with pytest.raises(ValueError, match=str(path)) as exc_info:
        DialectClassifier.load(path)

    assert "not a valid saved DialectClassifier model" in str(exc_info.value)


@pytest.mark.parametrize("contents", ["", "not valid JSON", "{"])
def test_classifier_load_rejects_invalid_json(tmp_path, contents):
    path = tmp_path / "invalid-model.json"
    path.write_text(contents, encoding="utf-8")

    with pytest.raises(ValueError, match=str(path)) as exc_info:
        DialectClassifier.load(path)

    assert "not a valid saved DialectClassifier model" in str(exc_info.value)

