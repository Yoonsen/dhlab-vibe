from mcp.server.fastmcp import FastMCP
from dhlab_api import document_corpus, word_concordance, get_word_frequencies

mcp = FastMCP("NB-DHlab")

@mcp.tool()
def build_corpus(
    doctype: str = "digibok",
    author: str | None = None,
    title: str | None = None,
    from_year: int | None = None,
    to_year: int | None = None,
    limit: int = 100,
):
    """Build a corpus and return URNs."""
    corpus = document_corpus(
        doctype=doctype,
        author=author,
        title=title,
        from_year=from_year,
        to_year=to_year,
        limit=limit,
    )
    return corpus["urn"].tolist()

@mcp.tool()
def freqs(
    urns: list[str],
    words: list[str],
    cutoff: int = 0,
):
    """Word frequencies in given URNs."""
    return get_word_frequencies(urns=urns, words=words, cutoff=cutoff).to_dict()

@mcp.tool()
def concordance(
    urns: list[str],
    words: list[str],
    before: int = 8,
    after: int = 8,
    limit: int = 50,
):
    """Token-based concordance."""
    return word_concordance(
        urns=urns, words=words, before=before, after=after, limit=limit
    ).to_dict()

if __name__ == "__main__":
    mcp.run()   # stdio-transport default (bra for Claude Desktop)
