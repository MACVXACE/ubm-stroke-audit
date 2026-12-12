"""Release checks on paper/main.tex: no result number typed by hand, the pre-registration hash and commit quoted
correctly, and the exploratory attentive-probe macros confined to the badged exploratory paragraph."""

import hashlib
import re
import subprocess
from pathlib import Path

import pytest

from ubm_audit import report

from test_report import numeric_cells

REPO = Path(__file__).resolve().parents[1]
PAPER = REPO / "paper" / "main.tex"
PREREG = REPO / "PREREGISTRATION.md"
DEVIATIONS = REPO / "DEVIATIONS.md"
NUMBER = re.compile(r"\d+(?:\.\d+)*")

# Bare numbers in the paper that are neither results nor in PREREGISTRATION.md / DEVIATIONS.md, with the reason.
ALLOWED_EXTRA = {
    "38516078": "name of the cached Liu 2024 file ndownloader/files/38516078.tsv (0 bytes, checked locally)",
    "53": "equivalence bound 0.53 of PREREGISTRATION.md section 5, written in percent as [47, 53]",
}


def paper_body() -> str:
    tex = PAPER.read_text()
    body = tex.split("\\begin{document}", 1)[1]
    body = re.sub(r"\\author\{.*?\\maketitle", "", body, flags=re.S)  # name, affiliation, ORCID
    return re.sub(r"(?<!\\)%.*", "", body)  # comments


def bare_text(body: str) -> str:
    """The paper body with macros, cross-references, file names and the two verified hashes removed."""
    body = re.sub(r"\\(cite|ref|label|input|bibliography|bibliographystyle|url)\{[^}]*\}", " ", body)
    body = re.sub(r"\\includegraphics(\[[^]]*\])?\{[^}]*\}", " ", body)
    body = re.sub(r"\\seqsplit\{[0-9a-f]{64}\}", " ", body)
    body = re.sub(r"\\code\{[0-9a-f]{7}\}", " ", body)
    body = re.sub(r"\\[A-Za-z]+", " ", body)  # macro and command names (letters only: digits never hide in them)
    body = re.sub(r"\bsub-\d\d\b", " ", body)  # patient identifiers
    body = re.sub(r"MNI305|CC~BY(-NC)?~4\.0", " ", body)  # coordinate frame and licence names
    return body


def test_paper_quotes_the_frozen_preregistration():
    body = paper_body()
    sha = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    assert re.findall(r"\\seqsplit\{([0-9a-f]{64})\}", body) == [sha]
    commit = subprocess.run(["git", "rev-parse", "prereg-v1^{commit}"], cwd=REPO, capture_output=True, text=True,
                            check=True).stdout.strip()  # fmt: skip
    quoted = re.findall(r"commit \\code\{([0-9a-f]{7})\}", body)
    assert quoted == [commit[:7]]
    frozen = subprocess.run(["git", "show", "prereg-v1:PREREGISTRATION.md"], cwd=REPO, capture_output=True,
                            check=True).stdout  # fmt: skip
    assert hashlib.sha256(frozen).hexdigest() == sha


def test_paper_has_no_hand_typed_result_numbers():
    protocol = set(NUMBER.findall(PREREG.read_text() + DEVIATIONS.read_text()))
    tokens = NUMBER.findall(bare_text(paper_body()))
    assert tokens, "no bare numbers found: the stripping is broken"
    unknown = sorted({t for t in tokens if t not in protocol and t not in ALLOWED_EXTRA})
    assert not unknown, f"numbers in main.tex outside macros and outside the pre-registration: {unknown}"
    printed = {f(v).lstrip("+") for v in set(numeric_cells()) for f in report.FORMATTERS}
    printed = {p for p in printed if len(p.lstrip("-")) >= 4}
    typed = sorted({t for t in tokens if t in printed})
    assert not typed, f"result values typed into main.tex instead of a macro: {typed}"


def test_paper_uses_only_defined_result_macros():
    defined = set(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", (REPO / "results" / "macros.tex").read_text()))
    prefixes = ("Htwo", "Hthree", "Comp", "Gzero", "Clip", "Leak", "Within", "Exploratory", "NPatients",
                "NTrials", "NPerm", "NBoot", "Params", "Embed", "Sweep")  # fmt: skip
    used = {m for m in re.findall(r"\\([A-Za-z]+)", paper_body()) if m.startswith(prefixes)}
    assert used and used <= defined, sorted(used - defined)


def test_exploratory_macros_stay_in_the_badged_paragraph():
    body = paper_body()
    paragraphs = re.split(r"\n\s*\n", body)
    with_exploratory = [p for p in paragraphs if "\\ExploratoryAttentive" in p]
    assert len(with_exploratory) == 1, "ExploratoryAttentive macros appear in more than one paragraph"
    assert "\\expl" in with_exploratory[0] and "not comparable with H2" in with_exploratory[0]


@pytest.mark.parametrize("name", ["main.tex", "references.bib", "main.pdf"])
def test_paper_files_exist(name):
    assert (REPO / "paper" / name).stat().st_size > 0
