import re
import html
from dataclasses import dataclass
from pathlib import Path

# Only these real HTML tags are stripped. A whitelist keeps placeholders
# written in backticks, like `ph <tab>` and `<software> wants to make changes`.
HTML_TAGS = r"</?(?:a|p|li|ul|ol|br|img|details|summary|strong|em|span|div)\b[^>]*>"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ORG_NAMES = {"posthog": "PostHog", "tts": "TTS"}


@dataclass
class Document:
    doc_id: str    # e.g "posthog/people_time_off"
    org: str
    title: str
    source_path: str
    text: str


def parse_frontmatter(raw: str) -> tuple[dict, str]:
    if not raw.startswith("---"):
        return {}, raw
    end = raw.find("\n---", 3)

    if end == -1:
        return {}, raw
    header = raw[3:end]
    body = raw[end + 4:]
    meta = {}

    for line in header.splitlines():
        if line.startswith('title:'):
            meta["title"] = line.removeprefix('title:').strip().strip("\"'")
    return meta, body.lstrip("\n")


def clean_markup(body: str) -> str:
    text = body
    # 1. Liquid page links: [here]({% page "/travel/" %}) -> here
    text = re.sub(r'\[([^\]]*)\]\(\{%\s*page\s+"[^"]*"\s*%\}\)', r"\1", text)
    # 2. Slack channels: {% slack_channel "travel" %} -> #travel
    text = re.sub(r'\{%\s*slack_channel\s+"([^"]+)"[^%]*%\}', r"#\1", text)
    # 3. Any other Liquid tag ({% alert %}, {% include ... %}) -> removed
    text = re.sub(r"\{%.*?%\}", "", text, flags=re.DOTALL)
    # 4. Paired components keep their inner text:
    #    <PrivateLink url="...">this decision</PrivateLink> -> this decision
    text = re.sub(r"<([A-Z]\w*)\b[^>]*>(.*?)</\1>",
                  r"\2", text, flags=re.DOTALL)
    # 5. Self-closing TeamMember keeps the name:
    #    <TeamMember name="Marius Andra" photo /> -> Marius Andra
    text = re.sub(r'<TeamMember\s+name="([^"]+)"[^>]*/>', r"\1", text)
    # 6. Self-closing SmallTeam becomes "<slug> team":
    #    <SmallTeam slug="people" /> -> people team
    text = re.sub(r'<SmallTeam\s+slug="([^"]+)"[^>]*/>', r"\1 team", text)
    # 7. MDX import lines: import SOC2 from './_snippets/soc2.mdx' -> removed
    text = re.sub(r"^import\s.*$", "", text, flags=re.MULTILINE)
    # 8. Any leftover component: <SOC2 />, <CompensationCalculator ... /> -> removed
    text = re.sub(r"</?[A-Z]\w*\b[^>]*>", "", text)
    # 9. HTML comments: <!-- note --> -> removed
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    # 10. Markdown images: ![Screenshot](https://...jpg) -> removed
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    # 11. Markdown links: [our values](/handbook/culture) -> our values
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    # 12. Autolinks: <https://example.com> -> https://example.com
    text = re.sub(r"<(https?://[^>]+)>", r"\1", text)
    # 13. Known HTML tags: <a href="...">the form</a> -> the form
    text = re.sub(HTML_TAGS, "", text)
    # 14. HTML entities: https&#58;// -> https://
    text = html.unescape(text)
    # 15. Three or more newlines -> one blank line
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# load document or organizations' corpus
def load_documents(raw_dir: Path = PROJECT_ROOT / "data" / "raw") -> list[Document]:
    documents = []

    for path in sorted(raw_dir.glob("*/*.md*")):
        if path.name.startswith("LICENSE"):
            continue
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        folder = path.parent.name
        documents.append(
            Document(
                doc_id=f"{folder}/{path.stem}",
                org=ORG_NAMES[folder],
                title=meta.get("title", path.stem),
                source_path=path.relative_to(PROJECT_ROOT).as_posix(),
                text=clean_markup(body),
            )
        )
    return documents
