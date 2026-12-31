"""The alternate live source must not provide more evidence than a PMID open."""

import json

import pytest

from evaluation import web_pubmed as source
from evaluation.web import Diagnostic, abstract_text

ITEM = b"""<PubmedArticle><MedlineCitation>
<PMID>123</PMID><Article><ArticleTitle>Other country</ArticleTitle>
<Abstract><AbstractText Label="Methods">A <i>field</i> study</AbstractText>
<AbstractText>in Peru.</AbstractText><CopyrightInformation>Elsewhere</CopyrightInformation>
</Abstract><AuthorList><Author>France</Author></AuthorList>
</Article></MedlineCitation></PubmedArticle>"""


@pytest.mark.parametrize(
    ("markup", "expected"),
    [
        (
            "<h4>Sites</h4>Streams <3 m in Sweden, depth >2 m",
            "Sites Streams <3 m in Sweden, depth >2 m",
        ),
        (
            "Water < 9 C in Iceland.<h4>Results</h4>Clear",
            "Water < 9 C in Iceland. Results Clear",
        ),
        ("We saw &lt;1% in <b>Peru</b> &amp; Chile.", "We saw <1% in Peru & Chile."),
        ("Sites\n\tin Bali", "Sites in Bali"),
        ("", ""),
    ],
)
def test_abstract_markup_preserves_inequalities_and_sites(markup, expected):
    assert abstract_text(markup) == expected


def article(items):
    return b"<PubmedArticleSet>" + items + b"</PubmedArticleSet>"


def test_direct_open_reads_only_the_named_abstract():
    assert (
        source.parse_abstract("123", article(ITEM)) == "Methods A field study in Peru."
    )
    assert (
        source.parse_abstract("123", article(ITEM.replace(b"AbstractText", b"Other")))
        == ""
    )


@pytest.mark.parametrize("content", [b"", ITEM + ITEM, ITEM.replace(b"123", b"456")])
def test_wrong_or_ambiguous_pmids_are_rejected(content):
    with pytest.raises(Diagnostic):
        source.parse_abstract("123", article(content))


def test_transport_error_counts_once_and_cannot_trigger_another_source(
    tmp_path, monkeypatch
):
    attempts = []

    class Offline:
        def open(self, request, timeout):
            attempts.append(request.full_url)
            raise TimeoutError

    monkeypatch.setattr(source, "build_opener", lambda *a: Offline())
    lookup = source.PubMed(tmp_path / "captures")
    first = lookup("123")
    assert first["status"] == "TimeoutError" and not first["text"]
    assert lookup("123") == first
    assert len(attempts) == 1 and "db=pubmed&id=123&" in attempts[0]
    with pytest.raises(Diagnostic):
        lookup("123&id=456")
    path = tmp_path / "captures" / "123.json"
    path.write_text(json.dumps({**first, "text": "altered"}))
    with pytest.raises(Diagnostic):
        lookup("123")
