from collections.abc import Generator
from xml.etree.ElementTree import Element

from ..utils import normalize_whitespace
from .const import ID_KEY


def normalize_text_in_element(
    text: str | None,
    *,
    keep_leading_newline_ws: bool = False,
    keep_trailing_newline_ws: bool = False,
) -> str | None:
    if text is None:
        return None
    if not text.strip():
        return None

    # Strip indentation whitespace (containing newlines) adjacent to opening/closing tags
    if not keep_leading_newline_ws:
        stripped_left = text.lstrip()
        leading_ws = text[: len(text) - len(stripped_left)]
        if "\n" in leading_ws or "\r" in leading_ws:
            text = stripped_left

    if not keep_trailing_newline_ws:
        stripped_right = text.rstrip()
        trailing_ws = text[len(stripped_right) :]
        if "\n" in trailing_ws or "\r" in trailing_ws:
            text = stripped_right

    text = normalize_whitespace(text)
    if not text.strip():
        return None
    return text


def append_text_in_element(origin_text: str | None, append_text: str) -> str:
    if origin_text is None:
        return append_text
    else:
        return origin_text + append_text


def index_of_parent(parent: Element, checked_element: Element) -> int:
    for i, child in enumerate(parent):
        if child == checked_element:
            return i
    raise ValueError("Element not found in parent.")


def expand_left_element_texts(element: Element) -> Generator[str, None, None]:
    yield "<"
    yield element.tag
    yield " "
    yield ID_KEY
    yield '="99">'


def expand_right_element_texts(element: Element) -> Generator[str, None, None]:
    yield "</"
    yield element.tag
    yield ">"
