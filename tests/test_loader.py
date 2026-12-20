import pytest
from policy_rag.loader import parse_frontmatter, clean_markup


def test_parse_frontmater_read_title():
    meta, body = parse_frontmatter("---\ntitle: Time off\n---\n\nHello")

    assert meta["title"] == "Time off"
    assert body == "Hello"


def test_liquid_page_link_keeps_text():
    assert clean_markup('[here]({% page "/travel/" %})') == "here"


def test_slack_channel_becomes_hashtag():
    assert clean_markup(
        'Ask in {% slack_channel "travel" %}') == "Ask in #travel"


def test_other_liquid_tags_are_removed():
    assert clean_markup("{% alert %}Check.{% endalert %}") == "Check."


@pytest.mark.parametrize("given, expected", [
    ('<PrivateLink url="https://x">this decision</PrivateLink>', "this decision"),
    ('<SmallTeam slug="people">People & Ops team</SmallTeam>', "People & Ops team"),
    ('Ask <TeamMember name="Janani K">Janani</TeamMember>', "Ask Janani"),
    ('Ask <TeamMember name="Marius Andra" photo />', "Ask Marius Andra"),
    ('the <SmallTeam slug="people" /> can help', "the people team can help"),
    ("import SOC2 from './_snippets/soc2.mdx'\nText", "Text"),
    ('<CompensationCalculator initialJob="Product Engineer" />', ""),
])
def test_components_are_cleaned(given, expected):
    assert clean_markup(given) == expected


@pytest.mark.parametrize("given, expected", [
    ('See <a href="https://x">the form</a>.', "See the form."),
    ("<li>Item</li>", "Item"),
    ("Type `ph <tab>` to search", "Type `ph <tab>` to search"),
    ("Read [our values](/handbook/culture) first", "Read our values first"),
    ("![Screenshot](https://x/a.jpg)Text", "Text"),
    ("Visit <https://example.com>", "Visit https://example.com"),
    ("https&#58;//github.com", "https://github.com"),
    ("<!-- note -->Text", "Text"),
    ("A\n\n\n\nB", "A\n\nB"),
])
def test_html_and_links_are_cleaned(given, expected):
    assert clean_markup(given) == expected
