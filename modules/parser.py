"""Content parser for extracting and cleaning long-form blog text."""

from __future__ import annotations

import re
from html import unescape
from typing import Optional
from urllib.error import URLError
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from pydantic import AnyHttpUrl, BaseModel, Field, ValidationError


class ParsedContent(BaseModel):
    source_url: Optional[str] = None
    title: Optional[str] = None
    cleaned_text: str = Field(min_length=50)
    word_count: int


class URLInput(BaseModel):
    url: AnyHttpUrl


def _clean_text(text: str) -> str:
    text = unescape(text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s([?.!,;:](?:\s|$))", r"\1", text)
    return text.strip()


def _extract_with_newspaper(url: str) -> tuple[Optional[str], str]:
    # Lazy import so app startup still works even if newspaper optional deps are missing.
    from newspaper import Article

    article = Article(url=url)
    article.download()
    article.parse()
    return article.title, article.text


def _extract_with_bs4(url: str) -> tuple[Optional[str], str]:
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=15) as response:
        html = response.read().decode("utf-8", errors="ignore")

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "header", "footer", "nav", "aside", "noscript"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else None
    article_tag = soup.find("article")
    body = article_tag.get_text(separator=" ", strip=True) if article_tag else soup.get_text(
        separator=" ", strip=True
    )
    return title, body


def parse_content(url: str | None = None, raw_text: str | None = None) -> ParsedContent:
    if not url and not raw_text:
        raise ValueError("Provide either a URL or raw text.")

    title = None
    source_url = None
    text = raw_text or ""

    if url:
        try:
            validated = URLInput(url=url)
            source_url = str(validated.url)
        except ValidationError as exc:
            raise ValueError(f"Invalid URL: {url}") from exc

        try:
            title, text = _extract_with_newspaper(source_url)
        except Exception:
            try:
                title, text = _extract_with_bs4(source_url)
            except URLError as exc:
                raise ValueError(f"Unable to fetch URL: {source_url}") from exc

    cleaned = _clean_text(text)
    words = len(cleaned.split())
    if words < 50:
        raise ValueError("Parsed content is too short. Provide a longer article.")

    return ParsedContent(
        source_url=source_url,
        title=title,
        cleaned_text=cleaned,
        word_count=words,
    )
