from collections.abc import Generator, Iterable
from dataclasses import dataclass
from enum import Enum, auto
from typing import Self
from xml.etree.ElementTree import Element

from ..xml import (
    expand_left_element_texts,
    expand_right_element_texts,
    is_inline_element,
    normalize_text_in_element,
)


class TextPosition(Enum):
    TEXT = auto()
    TAIL = auto()


@dataclass
class TextSegment:
    text: str
    parent_stack: list[Element]
    left_common_depth: int
    right_common_depth: int
    block_depth: int
    position: TextPosition

    @property
    def root(self) -> Element:
        return self.parent_stack[0]

    @property
    def depth(self) -> int:
        return len(self.parent_stack) - self.block_depth

    @property
    def block_parent(self) -> Element:
        return self.parent_stack[self.block_depth - 1]

    def strip_block_parents(self) -> Self:
        self.parent_stack = self.parent_stack[self.block_depth - 1 :]
        self.block_depth = 1
        return self

    def clone(self) -> "TextSegment":
        return TextSegment(
            text=self.text,
            parent_stack=list(self.parent_stack),
            left_common_depth=self.left_common_depth,
            right_common_depth=self.right_common_depth,
            block_depth=self.block_depth,
            position=self.position,
        )


def _expand_xml_texts(segment: TextSegment):
    for i in range(segment.left_common_depth, len(segment.parent_stack)):
        yield from expand_left_element_texts(segment.parent_stack[i])
    yield segment.text
    for i in range(len(segment.parent_stack) - 1, segment.right_common_depth - 1, -1):
        yield from expand_right_element_texts(segment.parent_stack[i])


def incision_between(segment1: TextSegment, segment2: TextSegment) -> tuple[int, int]:
    return (
        _incision_of(segment1, segment1.right_common_depth),
        _incision_of(segment2, segment2.left_common_depth),
    )


def _incision_of(segment: TextSegment, common_depth: int) -> int:
    block_diff: int = 0
    inline_diff: int = 0
    if common_depth >= segment.block_depth:
        inline_diff = len(segment.parent_stack) - common_depth
    else:
        block_diff = segment.block_depth - common_depth
        inline_diff = len(segment.parent_stack) - segment.block_depth
    return block_diff * 3 + inline_diff  # 数字越大越容易被拆分


def search_text_segments(root: Element) -> Generator[TextSegment, None, None]:
    generator = _search_text_segments([], root)
    text_segment = next(generator, None)
    if text_segment is None:
        return

    while True:
        next_text_segment = next(generator, None)
        if next_text_segment is None:
            break
        common_depth = _common_depth(
            stack1=text_segment.parent_stack,
            stack2=next_text_segment.parent_stack,
        )
        text_segment.right_common_depth = common_depth
        yield text_segment
        text_segment = next_text_segment
        text_segment.left_common_depth = common_depth

    yield text_segment


_NO_SPACE_BEFORE_TAGS = frozenset(("sub", "sup"))
_NO_SPACE_AFTER_CHARS = frozenset("([{«‘“")
_AMBIGUOUS_QUOTES = frozenset("\"'")
_NO_SPACE_BEFORE_CHARS = frozenset(",.;:!?)]}’”»'*")


def _text_ends_with_no_space_after(text: str | None) -> bool:
    if not text:
        return False
    stripped = text.rstrip()
    if not stripped:
        return False
    last_char = stripped[-1]
    if last_char in _NO_SPACE_AFTER_CHARS:
        return True
    if last_char in _AMBIGUOUS_QUOTES:
        if len(stripped) == 1:
            return True
        prev_char = stripped[-2]
        return prev_char.isspace() or prev_char in _NO_SPACE_AFTER_CHARS
    return False


def _last_non_ws_text_in_elem(element: Element) -> str | None:
    for child in reversed(list(element)):
        if child.tail and child.tail.strip():
            return child.tail
        inner = _last_non_ws_text_in_elem(child)
        if inner is not None:
            return inner
    if element.text and element.text.strip():
        return element.text
    return None


def _local_tag(tag: str) -> str:
    return tag.split("}", 1)[1].lower() if tag.startswith("{") else tag.lower()


def _peek_next_inline_info(element: Element, start_index: int) -> tuple[str | None, str | None]:
    """Return (first_non_ws_char, tag_name) of the next inline content inside element, if any."""
    for idx in range(start_index, len(element)):
        sibling = element[idx]
        if not is_inline_element(sibling):
            return None, None
        tag = _local_tag(sibling.tag)
        if tag == "br":
            continue
        inner_text = _first_non_ws_char_in_elem(sibling)
        if inner_text is not None:
            return inner_text, tag
        if sibling.tail and sibling.tail.strip():
            return sibling.tail.lstrip()[0], tag
    return None, None


def _first_non_ws_char_in_elem(element: Element) -> str | None:
    if element.text and element.text.strip():
        return element.text.lstrip()[0]
    for child in element:
        ch = _first_non_ws_char_in_elem(child)
        if ch is not None:
            return ch
        if child.tail and child.tail.strip():
            return child.tail.lstrip()[0]
    return None


def _ends_with_whitespace(element: Element) -> bool:
    for child in reversed(list(element)):
        if child.tail:
            return child.tail[-1].isspace()
        return _ends_with_whitespace(child)
    return bool(element.text and element.text[-1].isspace())


def _has_inline_predecessor_without_space(stack: list[Element], element: Element) -> bool:
    if not stack or not is_inline_element(element):
        return False
    if _local_tag(element.tag) in _NO_SPACE_BEFORE_TAGS:
        return False
    if not element.text or not element.text.strip():
        return False
    if element.text.lstrip()[0] in _NO_SPACE_BEFORE_CHARS:
        return False

    child = element
    for parent in reversed(stack):
        if _local_tag(parent.tag) in _NO_SPACE_BEFORE_TAGS:
            return False
        siblings = list(parent)
        try:
            idx = siblings.index(child)
        except ValueError:
            return False
        if idx > 0:
            prev = siblings[idx - 1]
            if prev.tail:
                return not prev.tail[-1].isspace() and not _text_ends_with_no_space_after(prev.tail)
            if is_inline_element(prev) and _local_tag(prev.tag) != "br":
                prev_text = _last_non_ws_text_in_elem(prev)
                return (
                    prev_text is not None
                    and not _text_ends_with_no_space_after(prev_text)
                    and not _ends_with_whitespace(prev)
                )
            return False
        if parent.text:
            return not parent.text[-1].isspace() and not _text_ends_with_no_space_after(parent.text)
        if not is_inline_element(parent):
            return False
        child = parent
    return False


def _has_inline_successor_after_element(stack: list[Element], element: Element) -> bool:
    if not stack or not is_inline_element(element):
        return False
    if not element.text or not element.text.strip():
        return False
    if _text_ends_with_no_space_after(element.text):
        return False

    child = element
    for parent in reversed(stack):
        if child.tail:
            return False
        siblings = list(parent)
        try:
            idx = siblings.index(child)
        except ValueError:
            return False
        if idx + 1 < len(siblings):
            if not is_inline_element(siblings[idx + 1]):
                return False
            next_char, next_tag = _peek_next_inline_info(parent, idx + 1)
            return (
                next_char is not None
                and next_tag not in _NO_SPACE_BEFORE_TAGS
                and next_char not in _NO_SPACE_BEFORE_CHARS
            )
        if not is_inline_element(parent):
            return False
        child = parent
    return False


def _search_text_segments(stack: list[Element], element: Element) -> Generator[TextSegment, None, None]:
    next_stack = stack + [element]
    next_block_depth = find_block_depth(next_stack)

    keep_leading_ws_in_text = _has_inline_predecessor_without_space(stack, element)

    # Check if element.text ends right before an inline sibling (not sub/sup), e.g. <p>hello\n <i>world</i></p>
    # or <p><b>hello\n</b><i>world</i></p>.
    keep_trailing_ws_in_text = False
    if len(element) > 0 and element.text and element.text.strip():
        first_child = element[0]
        if is_inline_element(first_child) and _local_tag(first_child.tag) not in _NO_SPACE_BEFORE_TAGS:
            next_char, _ = _peek_next_inline_info(element, 0)
            if next_char is not None and next_char not in _NO_SPACE_BEFORE_CHARS:
                if not _text_ends_with_no_space_after(element.text):
                    keep_trailing_ws_in_text = True
    elif len(element) == 0:
        keep_trailing_ws_in_text = _has_inline_successor_after_element(stack, element)

    text = normalize_text_in_element(
        element.text,
        keep_leading_newline_ws=keep_leading_ws_in_text,
        keep_trailing_newline_ws=keep_trailing_ws_in_text,
    )

    last_inline_text: str | None = None
    last_inline_tag: str | None = None
    if text is not None:
        yield TextSegment(
            text=text,
            parent_stack=next_stack,
            left_common_depth=0,
            right_common_depth=0,
            block_depth=next_block_depth,
            position=TextPosition.TEXT,
        )
        if text.strip():
            last_inline_text = text

    for idx, child_element in enumerate(element):
        child_tag = _local_tag(child_element.tag)
        yield from _search_text_segments(next_stack, child_element)

        child_last_text = _last_non_ws_text_in_elem(child_element)
        if child_last_text is not None:
            last_inline_text = child_last_text
            last_inline_tag = child_tag

        raw_tail = child_element.tail
        has_following_inline = (
            idx + 1 < len(element)
            and is_inline_element(child_element)
            and is_inline_element(element[idx + 1])
        )
        keep_trailing_ws_in_tail = False
        if has_following_inline and raw_tail and raw_tail.strip():
            next_char, next_tag = _peek_next_inline_info(element, idx + 1)
            if (
                next_char is not None
                and next_tag not in _NO_SPACE_BEFORE_TAGS
                and next_char not in _NO_SPACE_BEFORE_CHARS
                and not _text_ends_with_no_space_after(raw_tail)
            ):
                keep_trailing_ws_in_tail = True

        keep_leading_ws_in_tail = (
            is_inline_element(child_element)
            and child_last_text is not None
            and not _text_ends_with_no_space_after(child_last_text)
            and raw_tail is not None
            and bool(raw_tail.strip())
            and raw_tail.lstrip()[0] not in _NO_SPACE_BEFORE_CHARS
        )
        child_tail = normalize_text_in_element(
            raw_tail,
            keep_leading_newline_ws=keep_leading_ws_in_tail,
            keep_trailing_newline_ws=keep_trailing_ws_in_tail,
        )
        if child_tail is not None:
            yield TextSegment(
                text=child_tail,
                parent_stack=next_stack,
                left_common_depth=0,
                right_common_depth=0,
                block_depth=next_block_depth,
                position=TextPosition.TAIL,
            )
            if child_tail.strip():
                last_inline_text = child_tail
                last_inline_tag = child_tag
        elif has_following_inline and last_inline_text is not None:
            # Preserve space separator for whitespace-only tails or <br/> between inline text runs
            is_ws_tail = raw_tail is not None and raw_tail != "" and not raw_tail.strip()
            is_br = child_tag == "br"
            if is_ws_tail or is_br:
                next_char, next_tag = _peek_next_inline_info(element, idx + 1)
                if next_char is not None and next_tag is not None:
                    sub_sup_pair = {last_inline_tag, next_tag} == {"sub", "sup"}
                    skip_space = (
                        sub_sup_pair
                        or (not is_br and next_tag in _NO_SPACE_BEFORE_TAGS)
                        or (not is_br and _text_ends_with_no_space_after(last_inline_text))
                        or (not is_br and next_char in _NO_SPACE_BEFORE_CHARS)
                    )
                    if not skip_space:
                        yield TextSegment(
                            text=" ",
                            parent_stack=next_stack,
                            left_common_depth=0,
                            right_common_depth=0,
                            block_depth=next_block_depth,
                            position=TextPosition.TAIL,
                        )
                        last_inline_text = None


def find_block_depth(parent_stack: list[Element]) -> int:
    index: int = 0
    for i in range(len(parent_stack)):
        if not is_inline_element(parent_stack[i]):
            index = i
    return index + 1  # depth is a count not index


def combine_text_segments(segments: Iterable[TextSegment]) -> Generator[tuple[Element, dict[int, Element]], None, None]:
    stack: list[tuple[Element, Element]] = []  # (raw, generated)
    raw2generated: dict[int, Element] = {}
    last_popped: Element | None = None

    for segment in segments:
        common_depth = _common_depth(
            stack1=(raw for raw, _ in stack),
            stack2=segment.parent_stack,
        )
        if stack and common_depth == 0:
            yield stack[0][1], raw2generated
            stack = []
            raw2generated = {}
            last_popped = None

        while len(stack) > common_depth:
            last_popped = stack.pop()[1]
        while len(stack) < len(segment.parent_stack):
            last_popped = None
            index = len(stack)
            raw = segment.parent_stack[index]
            generated = Element(raw.tag, raw.attrib)
            if stack:
                _, generated_parent = stack[-1]
                generated_parent.append(generated)
            stack.append((raw, generated))
            raw2generated[id(raw)] = generated

        if last_popped is None:
            if stack:
                stack[-1][1].text = _append_element_text(
                    text=stack[-1][1].text,
                    appended=segment.text,
                )
        else:
            last_popped.tail = _append_element_text(
                text=last_popped.tail,
                appended=segment.text,
            )
    if stack:
        yield stack[0][1], raw2generated


def _common_depth(stack1: Iterable[Element], stack2: Iterable[Element]) -> int:
    common_depth: int = 0
    for parent1, parent2 in zip(stack1, stack2):
        if id(parent1) != id(parent2):
            break
        common_depth += 1
    return common_depth


def _append_element_text(text: str | None, appended: str) -> str:
    if text is None:
        return appended
    else:
        return text + appended
