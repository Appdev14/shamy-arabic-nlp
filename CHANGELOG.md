# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Regression coverage for large numbers, decimals, thousands separators, Arabic-Indic digits, and repeat-handling options in `normalize()`.
- `normalize()` folds Persian kaf, Persian yeh and Urdu heh doachashmee to their Arabic counterparts.
- `normalize()` converts the Arabic decimal and thousands separators when digit normalization is enabled; `to_ascii_digits()` remains limited to digit conversion.

### Fixed
- `arabizi_to_arabic()` no longer converts `@mentions` and `#hashtags`; a token starting with `@` or `#` is returned unchanged, so the mention or tag keeps working where the text was typed.

## [0.1.4] - 2026-12-03

### Added
- Tests for preserving alef forms, digits, punctuation, repeated letters and diacritics when their normalization steps are disabled.

### Fixed
- `normalize()` and `squeeze_repeats()` no longer collapse runs of digits: `normalize("1000")` used to return `"10"` and `normalize("2000000")` returned `"20"`. Repeated letters are still collapsed.
- `DialectClassifier.accuracy()` now returns `0.0` for an empty mapping or iterable instead of raising `ZeroDivisionError`.
- `arabizi_to_arabic()` no longer splits an `el`/`al` article off words whose remainder uses English-only spelling (`ph`, `ck`, or a vowel pair other than `ee oo aa ou ei ai ay`), so `elephant`, `alien` and `election` are converted as ordinary words. `el3eb`, `elkheir` and other Arabizi words keep the article. This is a spelling rule, not a word list, so some English words (for example `alert`) are still read as Arabizi.

### Changed
- `squeeze_repeats(text, keep=0)` now raises `ValueError` instead of silently deleting every run of 3 or more identical characters (`squeeze_repeats("aaab", 0)` used to return `"b"`). `normalize(repeats=0)` is unchanged and still leaves repeats alone.

[0.1.4]: https://github.com/omarelshamy25x/shamy-arabic-nlp/releases/tag/v0.1.4

## [0.1.3] - 2026-12-01

Arabizi lexicon release. No API changes.

### Added
- Lexicon entries `awiy` -> اوي and `masaa` -> مساء, contributed by [@elshamyomar11-source](https://github.com/elshamyomar11-source) in #6.

### Fixed
- `arabizi_to_arabic()` keeps `kter`, `gdn` and `masa` alongside the new `awiy` and `masaa` entries, so `masa el5eer` converts to مساء الخير again. Regression tests for all six spellings.

[0.1.3]: https://github.com/omarelshamy25x/shamy-arabic-nlp/releases/tag/v0.1.3

## [0.1.2] - 2026-12-01

Arabizi quality and metadata release. No API changes.

### Fixed
- `arabizi_to_arabic()` no longer mangles common Egyptian words. Added lexicon entries for `3ayez`/`3ayza`/`3awza`, `a2ol`/`a2olak`, `7aga`/`7agat`, `3ashan`, the pronouns `howa`/`heya`/`homa`/`e7na`, the verbs `raye7`/`gay`/`y2ol`/`2olt`, and the qaf words `2alb`/`2ahwa`.
- A word-final `-a` in an unknown word is now written as ta marbuta (`madrasa` -> `مدرسة`) instead of alef, with an exception list for particles such as `hona`, `bara` and `gowa`.
- Regression tests for all of the above, including the sentence from the README.

### Changed
- README: the `predict_proba()` example now shows the real output, and the limits section explains the `2` = hamza/qaf ambiguity and the ta marbuta rule.
- Project URLs point at the current repository.

[0.1.2]: https://github.com/omarelshamy25x/shamy-arabic-nlp/releases/tag/v0.1.2

## [0.1.1] - 2026-12-01

Documentation and packaging release. No API changes.

### Changed
- README rewritten and now used as the PyPI project description: install from PyPI, quick start, a full API table, accuracy notes and the project's honest limits.
- Added `[project.urls]` (homepage, source, PyPI) and trove classifiers.
- Added a GitHub Actions workflow that runs the test suite on Python 3.8 to 3.13.

[0.1.1]: https://github.com/omarelshamy25x/shamy-arabic-nlp/releases/tag/v0.1.1

## [0.1.0] - 2026-12-01

First public release.

### Added
- `normalize()` with opt-in switches for alef forms, ya, ta marbuta, digits, punctuation, repeated characters and diacritics, plus the `strip_diacritics()`, `to_ascii_digits()` and `squeeze_repeats()` helpers.
- `arabizi_to_arabic()` and `is_arabizi()`: rule based Arabizi (Latin chat Arabic) conversion with a lexicon of common Egyptian, Levantine and Gulf words.
- `DialectClassifier`, a multinomial Naive Bayes baseline over word and character n-grams for MSA, Egyptian, Gulf, Levantine and Maghrebi Arabic, trainable on your own data and serializable to JSON.
- A small original seed corpus (`shamy_arabic/_corpus.py`) and tests for every public function.

[0.1.0]: https://github.com/omarelshamy25x/shamy-arabic-nlp/releases/tag/v0.1.0
