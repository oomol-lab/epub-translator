from collections.abc import Generator
from dataclasses import dataclass
from enum import Enum, auto
from xml.etree.ElementTree import Element

from ..segment import TextSegment, combine_text_segments
from ..xml import index_of_parent, is_inline_element, iter_with_stack, plain_text
from .stream_mapper import InlineSegmentMapping

DEFAULT_TRANSLATION_COLOR = "#3B526B"
DEFAULT_TRANSLATION_BG_COLOR = "#F3F6FA"
DEFAULT_TRANSLATION_BORDER_COLOR = "#B6C7DA"
_MEDIA_TAGS = frozenset(("img", "svg"))


@dataclass(frozen=True)
class TranslationStyle:
    """Visual styling options for appended translations (APPEND_BLOCK and APPEND_TEXT modes)."""

    color: str = DEFAULT_TRANSLATION_COLOR
    background_color: str | None = DEFAULT_TRANSLATION_BG_COLOR
    border_color: str | None = DEFAULT_TRANSLATION_BORDER_COLOR


def resolve_translation_style(style: TranslationStyle | bool | None) -> TranslationStyle | None:
    if style is None or style is False:
        return None
    if style is True:
        return TranslationStyle()
    return style


class SubmitKind(Enum):
    REPLACE = auto()
    APPEND_TEXT = auto()
    APPEND_BLOCK = auto()


def submit(
    element: Element,
    action: SubmitKind,
    mappings: list[InlineSegmentMapping],
    translation_style: TranslationStyle | bool | None = None,
) -> Element:
    submitter = _Submitter(
        element=element,
        action=action,
        mappings=mappings,
        translation_style=translation_style,
    )
    replaced_root = submitter.do()
    if replaced_root is not None:
        return replaced_root

    return element


@dataclass
class _Node:
    raw_element: Element
    items: list[tuple[list[TextSegment], "_Node"]]  # empty for peak, non-empty for platform
    tail_text_segments: list[TextSegment]


class _Submitter:
    def __init__(
        self,
        element: Element,
        action: SubmitKind,
        mappings: list[InlineSegmentMapping],
        translation_style: TranslationStyle | bool | None = None,
    ) -> None:
        self._action: SubmitKind = action
        self._translation_style: TranslationStyle | None = resolve_translation_style(translation_style)
        self._nodes: list[_Node] = list(_nest_nodes(mappings))
        self._parents: dict[int, Element] = self._collect_parents(element, mappings)

    def _collect_parents(self, element: Element, mappings: list[InlineSegmentMapping]):
        ids: set[int] = set(id(e) for e, _ in mappings)
        parents_dict: dict[int, Element] = {}
        for parents, child in iter_with_stack(element):
            if parents and id(child) in ids:
                parents_dict[id(child)] = parents[-1]
        return parents_dict

    def do(self):
        replaced_root: Element | None = None

        for node in self._nodes:
            submitted = self._submit_node(node)
            if replaced_root is None:
                replaced_root = submitted

        return replaced_root

    # @return replaced root element, or None if appended to parent
    def _submit_node(self, node: _Node) -> Element | None:
        if node.items or self._action == SubmitKind.APPEND_TEXT:
            return self._submit_by_text(node)
        else:
            return self._submit_by_block(node)

    def _submit_by_block(self, node: _Node) -> Element | None:
        parent = self._parents.get(id(node.raw_element), None)
        if parent is None:
            return node.raw_element

        preserved_elements: list[Element] = []
        preserved_media: list[Element] = []
        if self._action == SubmitKind.REPLACE:
            for child in list(node.raw_element):
                if not is_inline_element(child):
                    child.tail = None
                    preserved_elements.append(child)
                else:
                    preserved_media.extend(_collect_preserved_media(child))

        index = index_of_parent(parent, node.raw_element)
        combined = self._combine_text_segments(node.tail_text_segments)

        if combined is not None:
            # 在 APPEND_BLOCK 模式下，如果是 inline tag，则在文本前面加空格
            if self._action == SubmitKind.APPEND_BLOCK and is_inline_element(combined) and combined.text:
                combined.text = " " + combined.text
            if self._action == SubmitKind.APPEND_BLOCK and self._translation_style is not None:
                if is_inline_element(combined):
                    _apply_inline_style(combined, self._translation_style)
                else:
                    _apply_block_style(combined, self._translation_style)
            if preserved_media:
                _append_preserved_media(combined, preserved_media)
                preserved_media.clear()
            parent.insert(index + 1, combined)
            index += 1
        elif preserved_media:
            media_holder = Element(node.raw_element.tag, node.raw_element.attrib)
            _append_preserved_media(media_holder, preserved_media)
            parent.insert(index + 1, media_holder)
            combined = media_holder
            index += 1

        for elem in preserved_elements:
            parent.insert(index + 1, elem)
            index += 1

        if combined is not None or preserved_elements:
            if preserved_elements:
                preserved_elements[-1].tail = node.raw_element.tail
            elif combined is not None:
                combined.tail = node.raw_element.tail
            node.raw_element.tail = None

            if self._action == SubmitKind.REPLACE:
                parent.remove(node.raw_element)

        return None

    def _submit_by_text(self, node: _Node) -> Element | None:
        replaced_root: Element | None = None
        anchors: list[Element | None] = [
            _find_anchor_in_parent(node.raw_element, child_node.raw_element)
            for _, child_node in node.items
        ]
        prev_anchor: Element | None = None

        for (text_segments, _), anchor_element in zip(node.items, anchors):
            if anchor_element is None:
                # 防御性编程：理论上 anchor_element 不应该为 None，
                #           因为 _nest_nodes 已经通过 _check_includes 验证了包含关系。
                continue

            tail_element = prev_anchor
            same_anchor_as_prev = anchor_element is prev_anchor
            items_preserved_elements: list[Element] = []

            if self._action == SubmitKind.REPLACE and not same_anchor_as_prev:
                end_index = index_of_parent(node.raw_element, anchor_element)
                items_preserved_elements = self._remove_elements_after_tail(
                    node_element=node.raw_element,
                    tail_element=tail_element,
                    end_index=end_index,
                )

            self._append_combined_after_tail(
                node_element=node.raw_element,
                text_segments=text_segments,
                tail_element=tail_element,
                anchor_element=anchor_element,
                append_to_end=False,
            )
            if items_preserved_elements:
                insert_position = index_of_parent(node.raw_element, anchor_element)
                for i, elem in enumerate(items_preserved_elements):
                    node.raw_element.insert(insert_position + i, elem)

            prev_anchor = anchor_element

        if self._action == SubmitKind.REPLACE:
            # Handle trailing text/removal while prev_anchor is still attached to node.raw_element
            tail_preserved_elements = self._remove_elements_after_tail(
                node_element=node.raw_element,
                tail_element=prev_anchor,
                end_index=None,
            )
            self._append_combined_after_tail(
                node_element=node.raw_element,
                text_segments=node.tail_text_segments,
                tail_element=prev_anchor,
                anchor_element=None,
                append_to_end=True,
            )
            if tail_preserved_elements:
                for elem in tail_preserved_elements:
                    node.raw_element.append(elem)

            for _, child_node in node.items:
                submitted = self._submit_node(child_node)
                if replaced_root is None:
                    replaced_root = submitted
        else:
            for _, child_node in node.items:
                submitted = self._submit_node(child_node)
                if replaced_root is None:
                    replaced_root = submitted

            last_tail_element = node.raw_element[-1] if len(node.raw_element) > 0 else None
            self._append_combined_after_tail(
                node_element=node.raw_element,
                text_segments=node.tail_text_segments,
                tail_element=last_tail_element,
                anchor_element=None,
                append_to_end=True,
            )

        return replaced_root

    def _remove_elements_after_tail(
        self,
        node_element: Element,
        tail_element: Element | None,
        end_index: int | None = None,
    ) -> list[Element]:
        if tail_element is None:
            start_index = 0
            node_element.text = None
        else:
            start_index = index_of_parent(node_element, tail_element) + 1
            tail_element.tail = None

        if end_index is None:
            end_index = len(node_element)

        preserved_elements: list[Element] = []
        for i in range(start_index, end_index):
            elem = node_element[i]
            if not is_inline_element(elem):
                elem.tail = None
                preserved_elements.append(elem)
            else:
                preserved_elements.extend(_collect_preserved_media(elem))

        for i in range(end_index - 1, start_index - 1, -1):
            node_element.remove(node_element[i])

        return preserved_elements

    def _append_combined_after_tail(
        self,
        node_element: Element,
        text_segments: list[TextSegment],
        tail_element: Element | None,
        anchor_element: Element | None,
        append_to_end: bool,
    ) -> None:
        combined = self._combine_text_segments(text_segments)
        if combined is None:
            return

        will_inject_space = self._action == SubmitKind.APPEND_TEXT or (
            is_inline_element(combined) and self._action == SubmitKind.APPEND_BLOCK
        )

        if tail_element is not None:
            insert_position = index_of_parent(node_element, tail_element) + 1
        elif append_to_end:
            insert_position = len(node_element)
        elif anchor_element is not None:
            ref_index = index_of_parent(node_element, anchor_element)
            insert_position = ref_index if ref_index > 0 else 0
        else:
            insert_position = 0

        if self._action != SubmitKind.REPLACE and self._translation_style is not None:
            wrapper = Element("span")
            _apply_inline_style(wrapper, self._translation_style)
            wrapper.text = combined.text
            for child in list(combined):
                wrapper.append(child)
            if not wrapper.text and len(wrapper) == 0:
                return
            if self._action == SubmitKind.APPEND_TEXT or is_inline_element(combined):
                self._inject_space_before_inline(
                    node_element=node_element,
                    tail_element=tail_element,
                    anchor_element=anchor_element,
                )
            node_element.insert(insert_position, wrapper)
            return

        if combined.text:
            if tail_element is not None:
                tail_element.tail = self._append_text_in_element(
                    origin_text=tail_element.tail,
                    append_text=combined.text,
                    will_inject_space=will_inject_space,
                )
            elif anchor_element is None:
                node_element.text = self._append_text_in_element(
                    origin_text=node_element.text,
                    append_text=combined.text,
                    will_inject_space=will_inject_space,
                )
            else:
                ref_index = index_of_parent(node_element, anchor_element)
                if ref_index > 0:
                    prev_element = node_element[ref_index - 1]
                    prev_element.tail = self._append_text_in_element(
                        origin_text=prev_element.tail,
                        append_text=combined.text,
                        will_inject_space=will_inject_space,
                    )
                else:
                    node_element.text = self._append_text_in_element(
                        origin_text=node_element.text,
                        append_text=combined.text,
                        will_inject_space=will_inject_space,
                    )

        for i, child in enumerate(combined):
            node_element.insert(insert_position + i, child)

    def _inject_space_before_inline(
        self,
        node_element: Element,
        tail_element: Element | None,
        anchor_element: Element | None,
    ) -> None:
        if tail_element is not None:
            if tail_element.tail and tail_element.tail.strip():
                tail_element.tail = tail_element.tail.rstrip() + " "
            elif not tail_element.tail:
                tail_element.tail = " "
        elif anchor_element is None:
            if node_element.text and node_element.text.strip():
                node_element.text = node_element.text.rstrip() + " "
        else:
            ref_index = index_of_parent(node_element, anchor_element)
            if ref_index > 0:
                prev_element = node_element[ref_index - 1]
                if prev_element.tail and prev_element.tail.strip():
                    prev_element.tail = prev_element.tail.rstrip() + " "
                elif not prev_element.tail:
                    prev_element.tail = " "
            elif node_element.text and node_element.text.strip():
                node_element.text = node_element.text.rstrip() + " "

    def _combine_text_segments(self, text_segments: list[TextSegment]) -> Element | None:
        segments = (t.strip_block_parents() for t in text_segments)
        combined = next(combine_text_segments(segments), None)
        if combined is None:
            return None
        else:
            return combined[0]

    def _append_text_in_element(
        self,
        origin_text: str | None,
        append_text: str,
        will_inject_space: bool,
    ) -> str:
        if origin_text is None:
            return append_text
        elif will_inject_space:
            return origin_text.rstrip() + " " + append_text.lstrip()
        else:
            return origin_text + append_text


def _nest_nodes(mappings: list[InlineSegmentMapping]) -> Generator[_Node, None, None]:
    # 需要翻译的文字会被嵌套到两种不同的结构中。
    # 最常见的的是 peak 结构，例如如下结构，没有任何子结构（inline 标签不是视为子结构）。
    # 可直接文本替换或追加。
    # <div>Some text <b>bold text</b> more text.</div>
    #
    # 但是还有一种少见的 platform 结构，它内部被其他 peak/platform 切割。
    #   <div>
    #     Some text before.
    #     <!-- 如下 peak 将它的阅读流切段 -->
    #     <div>Paragraph 1.</div>
    #     Some text in between.
    #   </div>
    # 如果直接对它进行替换或追加，读者阅读流会被破坏，从而读起来怪异。
    # 正是因为这种结构的存在，必须还原成树型结构，然后用特殊的方式来处理 platform 结构。
    #
    # 总之，我们假设 95% 的阅读体验由 peak 提供，但为兼顾剩下的 platform 结构，故加此步骤。
    stack: list[_Node] = []

    for block_element, text_segments in mappings:
        keep_depth: int = 0
        upwards: bool = False
        for i in range(len(stack) - 1, -1, -1):
            if stack[i].raw_element is block_element:
                keep_depth = i + 1
                upwards = True
                break

        if not upwards:
            for i in range(len(stack) - 1, -1, -1):
                if _check_includes(stack[i].raw_element, block_element):
                    keep_depth = i + 1
                    break

        while len(stack) > keep_depth:
            child_node = _fold_top_of_stack(stack)
            if not upwards and child_node is not None:
                yield child_node

        if upwards:
            stack[keep_depth - 1].tail_text_segments.extend(text_segments)
        else:
            stack.append(
                _Node(
                    raw_element=block_element,
                    items=[],
                    tail_text_segments=list(text_segments),
                )
            )
    while stack:
        child_node = _fold_top_of_stack(stack)
        if child_node is not None:
            yield child_node


def _find_anchor_in_parent(parent: Element, descendant: Element) -> Element | None:
    for child in parent:
        if child is descendant:
            return descendant

    for child in parent:
        if _check_includes(child, descendant):
            return child

    return None


def _fold_top_of_stack(stack: list[_Node]):
    child_node = stack.pop()
    if not stack:
        return child_node
    parent_node = stack[-1]
    parent_node.items.append((parent_node.tail_text_segments, child_node))
    parent_node.tail_text_segments = []
    return None


def _check_includes(parent: Element, child: Element) -> bool:
    for _, checked in iter_with_stack(parent):
        if child is checked:
            return True
    return False


def _merge_style(element: Element, style_rules: str) -> None:
    existing = element.get("style", "").strip()
    if existing:
        if not existing.endswith(";"):
            existing += ";"
        element.set("style", f"{existing} {style_rules}")
    else:
        element.set("style", style_rules)


def _apply_block_style(element: Element, style: TranslationStyle) -> None:
    rules = [f"color: {style.color};"]
    if style.background_color:
        rules.append(f"background-color: {style.background_color};")
    if style.background_color or style.border_color:
        rules.append("padding: 0.45em 0.7em;")
    if style.border_color:
        rules.append(f"border-left: 3px solid {style.border_color};")
    if style.background_color:
        rules.append("border-radius: 4px;")
    _merge_style(element, " ".join(rules))


def _apply_inline_style(element: Element, style: TranslationStyle) -> None:
    rules = [f"color: {style.color};"]
    if style.background_color:
        rules.append(f"background-color: {style.background_color};")
        rules.append("padding: 0.05em 0.25em;")
        rules.append("border-radius: 3px;")
    _merge_style(element, " ".join(rules))


def _contains_media(element: Element) -> bool:
    for _, child in iter_with_stack(element):
        if child.tag.lower() in _MEDIA_TAGS:
            return True
    return False


def _collect_preserved_media(element: Element) -> list[Element]:
    tag = element.tag.lower()
    if tag in _MEDIA_TAGS:
        element.tail = None
        return [element]
    if not is_inline_element(element):
        return []
    if tag == "a" and not plain_text(element).strip() and _contains_media(element):
        element.tail = None
        return [element]
    collected: list[Element] = []
    for child in list(element):
        collected.extend(_collect_preserved_media(child))
    return collected


def _append_preserved_media(target: Element, media_elements: list[Element]) -> None:
    for media in media_elements:
        media.tail = None
        if len(target) == 0:
            if target.text and not target.text.endswith((" ", "\n", "\t")):
                target.text += " "
        else:
            last_tail = target[-1].tail
            if last_tail and not last_tail.endswith((" ", "\n", "\t")):
                target[-1].tail = last_tail + " "
        target.append(media)
