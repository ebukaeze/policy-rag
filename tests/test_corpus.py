import pytest

from policy_rag.loader import load_documents


@pytest.fixture(scope="module")
def documents():
    return load_documents()


def test_corpus_has_37_documents(documents):
    assert len(documents) == 37


def test_every_document_has_title_and_known_org(documents):
    for doc in documents:
        assert doc.title, doc.doc_id
        assert doc.org in {"PostHog", "TTS"}, doc.doc_id


@pytest.mark.parametrize(
    "leftover", ["{%", "%}", "<PrivateLink", "<SmallTeam",
                 "<TeamMember", "&#58;", "](", "\n\n\n"]
)
def test_no_markup_left(documents, leftover):
    for doc in documents:
        assert leftover not in doc.text, f"{leftover!r} found in {doc.doc_id}"
