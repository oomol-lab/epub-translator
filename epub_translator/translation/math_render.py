from __future__ import annotations

import re
from xml.etree.ElementTree import Element, fromstring

from latex2mathml.converter import convert as latex_to_mathml

from ..xml import XMLLikeNode

_MATHML_NS = "http://www.w3.org/1998/Math/MathML"
_SKIP_TAGS = frozenset({"math", "code", "pre", "tt", "script", "style", "head", "title"})
_COLLAPSIBLE_INLINE_TAGS = frozenset(
    {"i", "b", "em", "strong", "sub", "sup", "small", "font", "span", "u", "s", "big", "var"}
)

_CURRENCY_PREFIX_RE = re.compile(
    r"^\s*\d[\d,.\s]*(?:[kKmMbBtT]|тыс\.?|млн\.?|млрд\.?|million|billion|thousand|usd|eur|rub)?(?:\s|$|[,.])",
    re.IGNORECASE,
)
_MATH_SIGNAL_RE = re.compile(r"[\\^_{}=<>+\-*/≤≥≠≈×·±∞∈∉⊂⊆∪∩∅∀∃∂∇∑∏√]")

_LATEX_SYMBOLS: dict[str, str] = {
    # Greek lowercase
    "alpha": "α",
    "beta": "β",
    "gamma": "γ",
    "delta": "δ",
    "epsilon": "ε",
    "varepsilon": "ε",
    "zeta": "ζ",
    "eta": "η",
    "theta": "θ",
    "vartheta": "ϑ",
    "iota": "ι",
    "kappa": "κ",
    "varkappa": "ϰ",
    "lambda": "λ",
    "mu": "μ",
    "nu": "ν",
    "xi": "ξ",
    "pi": "π",
    "varpi": "ϖ",
    "rho": "ρ",
    "varrho": "ϱ",
    "sigma": "σ",
    "varsigma": "ς",
    "tau": "τ",
    "upsilon": "υ",
    "phi": "φ",
    "varphi": "φ",
    "chi": "χ",
    "psi": "ψ",
    "omega": "ω",
    # Greek uppercase
    "Gamma": "Γ",
    "Delta": "Δ",
    "Theta": "Θ",
    "Lambda": "Λ",
    "Xi": "Ξ",
    "Pi": "Π",
    "Sigma": "Σ",
    "Upsilon": "Υ",
    "Phi": "Φ",
    "Psi": "Ψ",
    "Omega": "Ω",
    # Relations & operators
    "leq": "≤",
    "le": "≤",
    "geq": "≥",
    "ge": "≥",
    "neq": "≠",
    "ne": "≠",
    "approx": "≈",
    "equiv": "≡",
    "sim": "∼",
    "simeq": "≃",
    "cong": "≅",
    "propto": "∝",
    "ll": "≪",
    "gg": "≫",
    "times": "×",
    "cdot": "·",
    "div": "÷",
    "pm": "±",
    "mp": "∓",
    "ast": "∗",
    "star": "⋆",
    "circ": "∘",
    "bullet": "•",
    "oplus": "⊕",
    "otimes": "⊗",
    # Calculus & big operators
    "infty": "∞",
    "partial": "∂",
    "nabla": "∇",
    "sum": "∑",
    "prod": "∏",
    "coprod": "∐",
    "int": "∫",
    "iint": "∬",
    "iiint": "∭",
    "oint": "∮",
    # Sets & logic
    "in": "∈",
    "notin": "∉",
    "ni": "∋",
    "subset": "⊂",
    "supset": "⊃",
    "subseteq": "⊆",
    "supseteq": "⊇",
    "cup": "∪",
    "cap": "∩",
    "setminus": "∖",
    "emptyset": "∅",
    "varnothing": "∅",
    "forall": "∀",
    "exists": "∃",
    "nexists": "∄",
    "neg": "¬",
    "lnot": "¬",
    "land": "∧",
    "wedge": "∧",
    "lor": "∨",
    "vee": "∨",
    "implies": "⇒",
    "iff": "⇔",
    "top": "⊤",
    "bot": "⊥",
    "models": "⊨",
    "vdash": "⊢",
    # Arrows
    "to": "→",
    "rightarrow": "→",
    "leftarrow": "←",
    "leftrightarrow": "↔",
    "Rightarrow": "⇒",
    "Leftarrow": "⇐",
    "Leftrightarrow": "⇔",
    "mapsto": "↦",
    "uparrow": "↑",
    "downarrow": "↓",
    # Delimiters, dots & misc
    "ldots": "…",
    "dots": "…",
    "cdots": "⋯",
    "vdots": "⋮",
    "ddots": "⋱",
    "langle": "⟨",
    "rangle": "⟩",
    "lfloor": "⌊",
    "rfloor": "⌋",
    "lceil": "⌈",
    "rceil": "⌉",
    "mid": "|",
    "ell": "ℓ",
    "hbar": "ℏ",
    "prime": "′",
    "angle": "∠",
    "degree": "°",
    "checkmark": "✓",
    "quad": " ",
    "qquad": "  ",
    ",": "\u2009",
    ";": " ",
    ":": " ",
    "!": "",
    " ": " ",
    "{": "{",
    "}": "}",
    "|": "‖",
    "%": "%",
    "&": "&",
    "$": "$",
    "_": "_",
    "#": "#",
}

_BLACKBOARD_CHARS: dict[str, str] = {
    "C": "ℂ",
    "E": "𝔼",
    "H": "ℍ",
    "N": "ℕ",
    "P": "ℙ",
    "Q": "ℚ",
    "R": "ℝ",
    "Z": "ℤ",
}

_COMBINING_ACCENTS: dict[str, str] = {
    "hat": "\u0302",
    "widehat": "\u0302",
    "bar": "\u0304",
    "overline": "\u0304",
    "tilde": "\u0303",
    "widetilde": "\u0303",
    "vec": "\u20d7",
    "dot": "\u0307",
    "ddot": "\u0308",
}

_UPRIGHT_FUNCS = frozenset(
    {
        "log",
        "ln",
        "lg",
        "exp",
        "sin",
        "cos",
        "tan",
        "cot",
        "sec",
        "csc",
        "arcsin",
        "arccos",
        "arctan",
        "sinh",
        "cosh",
        "tanh",
        "max",
        "min",
        "sup",
        "inf",
        "lim",
        "limsup",
        "liminf",
        "argmax",
        "argmin",
        "arg",
        "det",
        "dim",
        "ker",
        "deg",
        "gcd",
        "Pr",
        "cov",
        "var",
        "corr",
        "mod",
        "bmod",
        "pmod",
        "diag",
        "tr",
        "rank",
        "sign",
    }
)


def render_latex_in_element(
    element: Element,
    use_mathml: bool,
    xml_node: XMLLikeNode | None = None,
) -> bool:
    """
    Convert LaTeX math expressions ($...$ and $$...$$) inside an HTML/XHTML element tree
    into MathML (<math>) when use_mathml=True or clean inline HTML when use_mathml=False.

    Returns True if any <math> element is present in the element tree after processing.
    """
    tag_name = _local_tag_name(element.tag).lower()
    if tag_name == "math":
        return True
    if tag_name in _SKIP_TAGS:
        return False

    has_mathml = False
    if "$" in "".join(element.itertext()):
        _normalize_spanned_math(element)
        _replace_inline_math_in_node(element, use_mathml=use_mathml, xml_node=xml_node)

    for child in list(element):
        if render_latex_in_element(child, use_mathml=use_mathml, xml_node=xml_node):
            has_mathml = True
            # If a bare <i>/<em> only wraps a single <math>, drop the redundant italic wrapper
            if (
                _local_tag_name(child.tag).lower() in ("i", "em")
                and not child.attrib
                and not (child.text or "").strip()
                and len(child) == 1
                and _local_tag_name(child[0].tag).lower() == "math"
                and not (child[0].tail or "").strip()
            ):
                _unwrap_single_child(element, child)

    return has_mathml


def _unwrap_single_child(parent: Element, wrapper: Element) -> None:
    inner = wrapper[0]
    idx = list(parent).index(wrapper)
    if wrapper.text:
        if idx > 0:
            prev = parent[idx - 1]
            if not (prev.tail and prev.tail[-1].isspace() and not wrapper.text.strip()):
                prev.tail = (prev.tail or "") + wrapper.text
        elif not (parent.text and parent.text[-1].isspace() and not wrapper.text.strip()):
            parent.text = (parent.text or "") + wrapper.text

    if inner.tail and not inner.tail.strip() and wrapper.tail and wrapper.tail[0].isspace():
        inner.tail = wrapper.tail
    else:
        combined_tail = (inner.tail or "") + (wrapper.tail or "")
        inner.tail = combined_tail or None

    parent.remove(wrapper)
    parent.insert(idx, inner)


def _local_tag_name(tag: str) -> str:
    if tag.startswith("{"):
        return tag.split("}", 1)[1]
    return tag


def _split_math_tokens(text: str) -> list[tuple[bool | None, str]]:
    """
    Split text into segments: (None, plain_text), (False, inline_latex), or (True, block_latex).
    Includes currency guards so dollar amounts like $100 ... $200 are not treated as LaTeX.
    """
    tokens: list[tuple[bool | None, str]] = []
    n = len(text)
    pos = 0
    plain_start = 0

    def flush_plain(end_pos: int) -> None:
        if end_pos > plain_start:
            tokens.append((None, text[plain_start:end_pos]))

    while pos < n:
        if text[pos] == "\\" and pos + 1 < n and text[pos + 1] == "$":
            pos += 2
            continue

        if text[pos] != "$":
            pos += 1
            continue

        # Block math $$...$$
        if pos + 1 < n and text[pos + 1] == "$":
            end = _find_closing_double_dollar(text, pos + 2)
            if end != -1:
                content = text[pos + 2 : end].strip()
                if content:
                    flush_plain(pos)
                    tokens.append((True, content))
                    pos = end + 2
                    plain_start = pos
                    continue
            pos += 2
            continue

        # Inline math $...$ or $ ... $
        if pos + 1 >= n:
            pos += 1
            continue

        end = _find_closing_single_dollar(text, pos + 1, allow_trailing_ws=True)
        if end != -1:
            content = text[pos + 1 : end]
            if _is_valid_inline_math(content, text, end):
                flush_plain(pos)
                tokens.append((False, content.strip()))
                pos = end + 1
                plain_start = pos
                continue

        pos += 1

    flush_plain(n)
    return tokens


def _find_closing_double_dollar(text: str, start: int) -> int:
    pos = start
    n = len(text)
    while pos < n - 1:
        if text[pos] == "\\" and pos + 1 < n:
            pos += 2
            continue
        if text[pos : pos + 2] == "$$":
            return pos
        pos += 1
    return -1


def _find_closing_single_dollar(text: str, start: int, allow_trailing_ws: bool = False) -> int:
    pos = start
    n = len(text)
    while pos < n:
        if text[pos] == "\\" and pos + 1 < n:
            pos += 2
            continue
        if text[pos : pos + 2] == "\n\n":
            return -1
        if text[pos] == "$":
            if pos + 1 < n and text[pos + 1] == "$":
                return -1
            if pos > start and (allow_trailing_ws or not text[pos - 1].isspace()):
                if pos + 1 >= n or not text[pos + 1].isdigit():
                    return pos
            return -1
        pos += 1
    return -1


_CURRENCY_FOLLOW_DIGIT_RE = re.compile(r"^\s*\d")


def _is_likely_currency(content: str, full_text: str, closing_pos: int) -> bool:
    if not content.strip():
        return True
    if closing_pos + 1 < len(full_text) and full_text[closing_pos + 1].isdigit():
        return True
    has_math_signal = bool(_MATH_SIGNAL_RE.search(content))
    if _CURRENCY_PREFIX_RE.match(content) and not has_math_signal:
        return True
    if content.count(" ") > 10 and not has_math_signal:
        return True
    return False


def _is_valid_inline_math(content: str, full_text: str, closing_pos: int) -> bool:
    stripped = content.strip()
    if not stripped:
        return False
    if _is_likely_currency(content, full_text, closing_pos):
        return False
    if content[0].isspace() or content[-1].isspace():
        if "\n" in content:
            return False
        has_math_signal = bool(_MATH_SIGNAL_RE.search(content))
        if not has_math_signal and not (len(stripped) == 1 and stripped.isalpha()):
            return False
        if _CURRENCY_PREFIX_RE.match(content) and _CURRENCY_FOLLOW_DIGIT_RE.match(full_text[closing_pos + 1 :]):
            return False
    return True


def _find_unclosed_opening_dollar(text: str) -> tuple[int, bool] | None:
    """
    Scan text after ignoring complete math spans; return (start_index, is_double)
    if there is an unclosed opening $ or $$ delimiter.
    """
    n = len(text)
    pos = 0
    while pos < n:
        if text[pos] == "\\" and pos + 1 < n and text[pos + 1] == "$":
            pos += 2
            continue
        if text[pos] != "$":
            pos += 1
            continue
        if pos + 1 < n and text[pos + 1] == "$":
            end = _find_closing_double_dollar(text, pos + 2)
            if end != -1 and text[pos + 2 : end].strip():
                pos = end + 2
                continue
            return pos, True
        if pos + 1 == n:
            if pos == 0 or not text[pos - 1].isdigit():
                return pos, False
            pos += 1
            continue
        end = _find_closing_single_dollar(text, pos + 1, allow_trailing_ws=True)
        if end != -1 and _is_valid_inline_math(text[pos + 1 : end], text, end):
            pos = end + 1
            continue
        if end == -1:
            return pos, False
        pos += 1
    return None


def _wrap_sub_sup(tag: str, joined: str) -> str:
    if tag == "sub":
        return f"_{{{joined}}}"
    if tag == "sup":
        return f"^{{{joined}}}"
    return joined


def _find_closing_delim(text: str, is_double: bool) -> int:
    return _find_closing_double_dollar(text, 0) if is_double else _find_closing_single_dollar_in_tail(text)


def _scan_inline_for_closing_delimiter(elem: Element, is_double: bool) -> tuple[bool, str, str, int] | None:
    tag = _local_tag_name(elem.tag).lower()
    if tag not in _COLLAPSIBLE_INLINE_TAGS:
        return None
    parts: list[str] = []
    if elem.text:
        c_idx = _find_closing_delim(elem.text, is_double=is_double)
        if c_idx != -1:
            return True, _wrap_sub_sup(tag, elem.text[:c_idx]), elem.text, c_idx
        parts.append(elem.text)

    for child in elem:
        sub = _scan_inline_for_closing_delimiter(child, is_double=is_double)
        if sub is None:
            return None
        found, child_frag, tail_ctx, tail_c_idx = sub
        parts.append(child_frag)
        if found:
            return True, _wrap_sub_sup(tag, "".join(parts)), tail_ctx, tail_c_idx
        if child.tail:
            c_idx = _find_closing_delim(child.tail, is_double=is_double)
            if c_idx != -1:
                parts.append(child.tail[:c_idx])
                return True, _wrap_sub_sup(tag, "".join(parts)), child.tail, c_idx
            parts.append(child.tail)

    return False, _wrap_sub_sup(tag, "".join(parts)), "", -1


def _consume_inline_to_closing_delimiter(elem: Element, is_double: bool) -> tuple[bool, str | None]:
    dlen = 2 if is_double else 1
    if elem.text:
        c_idx = _find_closing_delim(elem.text, is_double=is_double)
        if c_idx != -1:
            rest = elem.text[c_idx + dlen :]
            elem.text = rest or None
            if elem.text is None and len(elem) == 0:
                return False, elem.tail
            return True, None

    elem.text = None
    for idx, child in enumerate(list(elem)):
        scan = _scan_inline_for_closing_delimiter(child, is_double=is_double)
        if scan is not None and scan[0]:
            for rem in list(elem[:idx]):
                elem.remove(rem)
            keep_child, child_extra_tail = _consume_inline_to_closing_delimiter(child, is_double=is_double)
            if not keep_child:
                if child_extra_tail:
                    elem.text = child_extra_tail
                elem.remove(child)
            if elem.text is None and len(elem) == 0:
                return False, elem.tail
            return True, None

        if child.tail:
            c_idx = _find_closing_delim(child.tail, is_double=is_double)
            if c_idx != -1:
                rest = child.tail[c_idx + dlen :]
                for rem in list(elem[: idx + 1]):
                    elem.remove(rem)
                elem.text = rest or None
                if elem.text is None and len(elem) == 0:
                    return False, elem.tail
                return True, None

    return False, elem.tail


def _collect_element_ids(elem: Element) -> list[tuple[str, str]]:
    xml_id_key = "{http://www.w3.org/XML/1998/namespace}id"
    ids: list[tuple[str, str]] = []
    for node in elem.iter():
        for key in ("id", xml_id_key):
            val = node.get(key)
            if val and (key, val) not in ids:
                ids.append((key, val))
    return ids


def _normalize_spanned_math(element: Element) -> None:
    """
    Merge LaTeX expressions accidentally split by inline formatting tags such as
    $<i>n</i>$, $x<i>+y$</i>, or $S<sub><small><font>1</font></small></sub>$.
    Preserves any id anchors removed from merged inline elements.
    """
    changed = True
    while changed:
        changed = False
        slots: list[tuple[str, Element | None, str]] = []
        if element.text:
            slots.append(("text", None, element.text))
        for child in element:
            slots.append(("elem", child, ""))
            if child.tail:
                slots.append(("tail", child, child.tail))

        for i, (kind, owner, s_text) in enumerate(slots):
            if kind not in ("text", "tail"):
                continue
            unclosed = _find_unclosed_opening_dollar(s_text)
            if unclosed is None:
                continue
            open_idx, is_double = unclosed
            delim = "$$" if is_double else "$"
            collected = [s_text[open_idx + len(delim) :]]
            closing_slot_idx = -1
            closing_char_idx = -1
            closing_tail_ctx = ""
            closing_mode = ""
            aborted = False

            for j in range(i + 1, len(slots)):
                j_kind, j_owner, j_text = slots[j]
                if j_kind == "elem":
                    assert j_owner is not None
                    scan = _scan_inline_for_closing_delimiter(j_owner, is_double=is_double)
                    if scan is None:
                        aborted = True
                        break
                    found, latex_frag, inline_ctx, inline_c_idx = scan
                    collected.append(latex_frag)
                    if found:
                        closing_slot_idx = j
                        closing_mode = "inline_elem"
                        closing_tail_ctx = inline_ctx
                        closing_char_idx = inline_c_idx
                        break
                else:
                    c_idx = _find_closing_delim(j_text, is_double=is_double)
                    if c_idx != -1:
                        collected.append(j_text[:c_idx])
                        closing_slot_idx = j
                        closing_mode = "tail_slot"
                        closing_tail_ctx = j_text
                        closing_char_idx = c_idx
                        break
                    collected.append(j_text)

            if aborted or closing_slot_idx == -1:
                continue

            merged_inner = "".join(collected)
            if not merged_inner.strip():
                continue
            if not is_double and not _is_valid_inline_math(merged_inner, closing_tail_ctx, closing_char_idx):
                continue

            prefix = s_text[:open_idx]
            consumed_ids: list[tuple[str, str]] = []
            for k in range(i + 1, closing_slot_idx + 1):
                slot_kind, slot_owner, _ = slots[k]
                if slot_kind == "elem" and slot_owner is not None:
                    for item in _collect_element_ids(slot_owner):
                        if item not in consumed_ids:
                            consumed_ids.append(item)

            elems_to_remove: list[Element] = []
            if closing_mode == "inline_elem":
                for k in range(i + 1, closing_slot_idx):
                    slot_kind, slot_owner, _ = slots[k]
                    if slot_kind == "elem" and slot_owner is not None:
                        elems_to_remove.append(slot_owner)
                closing_elem = slots[closing_slot_idx][1]
                assert closing_elem is not None
                keep_closing, extra_tail = _consume_inline_to_closing_delimiter(closing_elem, is_double=is_double)
                if keep_closing:
                    kept_ids = set(_collect_element_ids(closing_elem))
                    consumed_ids = [item for item in consumed_ids if item not in kept_ids]
                    suffix = ""
                else:
                    elems_to_remove.append(closing_elem)
                    suffix = extra_tail or ""
            else:
                suffix = closing_tail_ctx[closing_char_idx + len(delim) :]
                for k in range(i + 1, closing_slot_idx + 1):
                    slot_kind, slot_owner, _ = slots[k]
                    if slot_kind == "elem" and slot_owner is not None:
                        elems_to_remove.append(slot_owner)

            if consumed_ids:
                if kind == "text":
                    element.text = prefix or None
                    insert_idx = 0
                else:
                    assert owner is not None
                    owner.tail = prefix or None
                    insert_idx = list(element).index(owner) + 1

                for attr_key, attr_val in consumed_ids[:-1]:
                    extra_anchor = Element("span", {attr_key: attr_val})
                    element.insert(insert_idx, extra_anchor)
                    insert_idx += 1

                primary_key, primary_val = consumed_ids[-1]
                wrapper = Element("span", {primary_key: primary_val})
                wrapper.text = f"{delim}{merged_inner}{delim}"
                wrapper.tail = suffix or None
                element.insert(insert_idx, wrapper)
            else:
                merged_text = f"{prefix}{delim}{merged_inner}{delim}{suffix}"
                if kind == "text":
                    element.text = merged_text
                else:
                    assert owner is not None
                    owner.tail = merged_text

            for rem in elems_to_remove:
                element.remove(rem)

            if closing_mode == "tail_slot":
                closing_kind, closing_owner, _ = slots[closing_slot_idx]
                if closing_kind == "tail" and closing_owner is not None and closing_owner not in elems_to_remove:
                    closing_owner.tail = None

            changed = True
            break


def _find_closing_single_dollar_in_tail(text: str) -> int:
    pos = 0
    n = len(text)
    while pos < n:
        if text[pos] == "\\" and pos + 1 < n:
            pos += 2
            continue
        if text[pos : pos + 2] == "\n\n":
            return -1
        if text[pos] == "$":
            if pos + 1 < n and text[pos + 1] == "$":
                return -1
            if pos + 1 >= n or not text[pos + 1].isdigit():
                return pos
            return -1
        pos += 1
    return -1


def _replace_inline_math_in_node(
    element: Element,
    use_mathml: bool,
    xml_node: XMLLikeNode | None,
) -> None:
    if element.text and "$" in element.text:
        tokens = _split_math_tokens(element.text)
        if any(is_math is not None for is_math, _ in tokens):
            leading_text, new_nodes = _compile_tokens(tokens, use_mathml=use_mathml, xml_node=xml_node)
            element.text = leading_text
            for idx, node in enumerate(new_nodes):
                element.insert(idx, node)

    idx = 0
    while idx < len(element):
        child = element[idx]
        if child.tail and "$" in child.tail:
            tokens = _split_math_tokens(child.tail)
            if any(is_math is not None for is_math, _ in tokens):
                leading_text, new_nodes = _compile_tokens(tokens, use_mathml=use_mathml, xml_node=xml_node)
                child.tail = leading_text
                for offset, node in enumerate(new_nodes, start=1):
                    element.insert(idx + offset, node)
                idx += len(new_nodes)
        idx += 1


def _compile_tokens(
    tokens: list[tuple[bool | None, str]],
    use_mathml: bool,
    xml_node: XMLLikeNode | None,
) -> tuple[str | None, list[Element]]:
    leading_text: str | None = None
    nodes: list[Element] = []

    def append_text(txt: str) -> None:
        nonlocal leading_text
        if not txt:
            return
        if not nodes:
            leading_text = (leading_text or "") + txt
        else:
            nodes[-1].tail = (nodes[-1].tail or "") + txt

    for is_block, content in tokens:
        if is_block is None:
            append_text(content)
            continue

        frag_text, compiled_nodes = _compile_latex_fragment(
            latex=content,
            is_block=is_block,
            use_mathml=use_mathml,
            xml_node=xml_node,
        )
        if frag_text:
            append_text(frag_text)
        for node in compiled_nodes:
            nodes.append(node)

    return leading_text, nodes


def _compile_latex_fragment(
    latex: str,
    is_block: bool,
    use_mathml: bool,
    xml_node: XMLLikeNode | None,
) -> tuple[str | None, list[Element]]:
    if use_mathml:
        math_elem = _try_compile_to_mathml(latex, is_block=is_block, xml_node=xml_node)
        if math_elem is not None:
            return None, [math_elem]
    return _latex_to_html_elements(latex, is_block=is_block)


def _try_compile_to_mathml(
    latex: str,
    is_block: bool,
    xml_node: XMLLikeNode | None,
) -> Element | None:
    try:
        mathml_str = latex_to_mathml(latex, display="block" if is_block else "inline")
        math_elem = fromstring(mathml_str)
    except Exception:
        return None

    has_existing_mathml_ns = xml_node is not None and xml_node.has_namespace(_MATHML_NS)
    for elem in math_elem.iter():
        elem.tag = _local_tag_name(elem.tag)
        if has_existing_mathml_ns and xml_node is not None:
            xml_node.register_tag_namespace(elem.tag, _MATHML_NS)

    if not has_existing_mathml_ns:
        math_elem.set("xmlns", _MATHML_NS)
    return math_elem


def _latex_to_html_elements(latex: str, is_block: bool) -> tuple[str | None, list[Element]]:
    """
    Lightweight recursive LaTeX -> XHTML converter for EPUB 2 compatibility and MathML fallback.
    """
    container = Element("span")
    _render_latex_slice(latex.strip(), container, upright=False)

    if is_block:
        wrapper = Element("span", {"style": "display: block; text-align: center; margin: 0.5em 0;"})
        wrapper.text = container.text
        for child in list(container):
            wrapper.append(child)
        return None, [wrapper]

    return container.text, list(container)


def _append_child_or_text(parent: Element, text: str | None = None, elem: Element | None = None) -> None:
    if elem is not None:
        parent.append(elem)
        return
    if not text:
        return
    if len(parent) == 0:
        if text.startswith(" ") and parent.text and parent.text.endswith(" "):
            text = text.lstrip(" ")
        if text:
            parent.text = (parent.text or "") + text
    else:
        tail = parent[-1].tail
        if text.startswith(" ") and tail and tail.endswith(" "):
            text = text.lstrip(" ")
        if text:
            parent[-1].tail = (tail or "") + text


def _read_braced_or_atom(s: str, pos: int) -> tuple[str, int]:
    n = len(s)
    while pos < n and s[pos].isspace():
        pos += 1
    if pos >= n:
        return "", pos
    if s[pos] == "{":
        depth = 0
        start = pos + 1
        i = pos
        while i < n:
            if s[i] == "\\" and i + 1 < n:
                i += 2
                continue
            if s[i] == "{":
                depth += 1
            elif s[i] == "}":
                depth -= 1
                if depth == 0:
                    return s[start:i], i + 1
            i += 1
        return s[start:], n
    if s[pos] == "\\":
        end = pos + 1
        if end < n and s[end].isalpha():
            while end < n and s[end].isalpha():
                end += 1
        elif end < n:
            end += 1
        return s[pos:end], end
    return s[pos], pos + 1


def _read_optional_bracket(s: str, pos: int) -> tuple[str | None, int]:
    n = len(s)
    while pos < n and s[pos].isspace():
        pos += 1
    if pos < n and s[pos] == "[":
        depth = 0
        start = pos + 1
        i = pos
        while i < n:
            if s[i] == "[":
                depth += 1
            elif s[i] == "]":
                depth -= 1
                if depth == 0:
                    return s[start:i], i + 1
            i += 1
    return None, pos


def _render_latex_slice(s: str, target: Element, upright: bool) -> None:
    pos = 0
    n = len(s)

    while pos < n:
        ch = s[pos]
        if ch.isspace():
            if len(target) == 0:
                if target.text and not target.text.endswith(" "):
                    target.text += " "
            elif target[-1].tail and not target[-1].tail.endswith(" "):
                target[-1].tail += " "
            while pos < n and s[pos].isspace():
                pos += 1
            continue

        # Handle _{...} or ^{...}
        if ch in ("_", "^"):
            is_sub = ch == "_"
            arg, pos = _read_braced_or_atom(s, pos + 1)
            sub_or_sup = Element("sub" if is_sub else "sup")
            _render_latex_slice(arg, sub_or_sup, upright=upright)
            _append_child_or_text(target, elem=sub_or_sup)
            continue

        if ch == "{":
            group, pos = _read_braced_or_atom(s, pos)
            _render_latex_slice(group, target, upright=upright)
            continue

        if ch == "}":
            pos += 1
            continue

        if ch == "\\":
            # Line break \\
            if pos + 1 < n and s[pos + 1] == "\\":
                _append_child_or_text(target, text="; ")
                pos += 2
                continue

            # Single-char command
            if pos + 1 < n and not s[pos + 1].isalpha():
                cmd = s[pos + 1]
                pos += 2
                _append_child_or_text(target, text=_LATEX_SYMBOLS.get(cmd, cmd))
                continue

            end = pos + 1
            while end < n and s[end].isalpha():
                end += 1
            cmd = s[pos + 1 : end]
            pos = end

            if cmd in ("left", "right", "big", "Big", "bigg", "Bigg"):
                while pos < n and s[pos].isspace():
                    pos += 1
                if pos < n and s[pos] == ".":
                    pos += 1
                continue

            if cmd == "begin":
                env_name, pos = _read_braced_or_atom(s, pos)
                end_marker = f"\\end{{{env_name}}}"
                end_idx = s.find(end_marker, pos)
                if end_idx != -1:
                    env_body = s[pos:end_idx]
                    pos = end_idx + len(end_marker)
                    _render_environment(env_name, env_body, target, upright=upright)
                    continue
                continue

            if cmd in ("frac", "dfrac", "tfrac"):
                num, pos = _read_braced_or_atom(s, pos)
                den, pos = _read_braced_or_atom(s, pos)
                peek_pos = pos
                while peek_pos < n and s[peek_pos].isspace():
                    peek_pos += 1
                has_script = peek_pos < n and s[peek_pos] in ("^", "_")
                frac_span = Element("span")
                if has_script:
                    _append_child_or_text(frac_span, text="(")
                _render_fraction(num, den, frac_span, upright=upright)
                if has_script:
                    _append_child_or_text(frac_span, text=")")
                _append_child_or_text(target, elem=frac_span)
                continue

            if cmd == "sqrt":
                root_idx, pos = _read_optional_bracket(s, pos)
                radicand, pos = _read_braced_or_atom(s, pos)
                if root_idx:
                    sup = Element("sup")
                    _render_latex_slice(root_idx, sup, upright=upright)
                    _append_child_or_text(target, elem=sup)
                _append_child_or_text(target, text="√")
                simple = len(radicand.strip()) <= 2 and "\\" not in radicand and " " not in radicand.strip()
                if simple:
                    _render_latex_slice(radicand, target, upright=upright)
                else:
                    _append_child_or_text(target, text="(")
                    _render_latex_slice(radicand, target, upright=upright)
                    _append_child_or_text(target, text=")")
                continue

            if cmd in ("text", "textrm", "mathrm", "operatorname", "mbox"):
                arg, pos = _read_braced_or_atom(s, pos)
                _render_latex_slice(arg, target, upright=True)
                continue

            if cmd in ("mathbf", "boldsymbol", "bf"):
                arg, pos = _read_braced_or_atom(s, pos)
                b = Element("b")
                _render_latex_slice(arg, b, upright=True)
                _append_child_or_text(target, elem=b)
                continue

            if cmd in ("mathit", "it"):
                arg, pos = _read_braced_or_atom(s, pos)
                it = Element("i")
                _render_latex_slice(arg, it, upright=False)
                _append_child_or_text(target, elem=it)
                continue

            if cmd == "mathbb":
                arg, pos = _read_braced_or_atom(s, pos)
                mapped = "".join(_BLACKBOARD_CHARS.get(c, c) for c in arg.strip())
                _append_child_or_text(target, text=mapped)
                continue

            if cmd in _COMBINING_ACCENTS:
                arg, pos = _read_braced_or_atom(s, pos)
                comb = _COMBINING_ACCENTS[cmd]
                stripped = arg.strip()
                if len(stripped) == 1 and stripped.isalpha() and not upright:
                    it = Element("i")
                    it.text = stripped + comb
                    _append_child_or_text(target, elem=it)
                else:
                    _render_latex_slice(stripped, target, upright=upright)
                    _append_child_or_text(target, text=comb)
                continue

            if cmd in ("underset", "overset"):
                script_arg, pos = _read_braced_or_atom(s, pos)
                base_arg, pos = _read_braced_or_atom(s, pos)
                _render_latex_slice(base_arg, target, upright=upright)
                tag_el = Element("sub" if cmd == "underset" else "sup")
                _render_latex_slice(script_arg, tag_el, upright=upright)
                _append_child_or_text(target, elem=tag_el)
                continue

            if cmd in _UPRIGHT_FUNCS:
                _append_child_or_text(target, text=cmd)
                continue

            if cmd in _LATEX_SYMBOLS:
                _append_child_or_text(target, text=_LATEX_SYMBOLS[cmd])
                continue

            # Unknown LaTeX command: keep name as readable text
            _append_child_or_text(target, text=cmd)
            continue

        # Minus sign normalization & operators
        if ch == "-":
            _append_child_or_text(target, text="−")
            pos += 1
            continue

        if ch in ("=", "+", "<", ">"):
            _append_child_or_text(target, text=f" {ch} ")
            pos += 1
            continue

        if not upright and (("a" <= ch <= "z") or ("A" <= ch <= "Z")):
            it = Element("i")
            it.text = ch
            _append_child_or_text(target, elem=it)
            pos += 1
            continue

        _append_child_or_text(target, text=ch)
        pos += 1


def _render_fraction(num: str, den: str, target: Element, upright: bool) -> None:
    num_s = num.strip()
    den_s = den.strip()
    num_complex = any(op in num_s for op in ("+", "-", " ")) or len(num_s) > 4
    den_complex = any(op in den_s for op in ("+", "-", " ", "*", "/")) or len(den_s) > 4
    if num_complex:
        _append_child_or_text(target, text="(")
        _render_latex_slice(num_s, target, upright=upright)
        _append_child_or_text(target, text=")")
    else:
        _render_latex_slice(num_s, target, upright=upright)
    _append_child_or_text(target, text="/")
    if den_complex:
        _append_child_or_text(target, text="(")
        _render_latex_slice(den_s, target, upright=upright)
        _append_child_or_text(target, text=")")
    else:
        _render_latex_slice(den_s, target, upright=upright)


def _render_environment(env_name: str, body: str, target: Element, upright: bool) -> None:
    rows = [r.strip() for r in body.split(r"\\") if r.strip()]
    if env_name == "cases":
        _append_child_or_text(target, text="{ ")
        for idx, row in enumerate(rows):
            if idx > 0:
                _append_child_or_text(target, text="; ")
            row_clean = row.rstrip(",;")
            cells = [c.strip() for c in row_clean.split("&")]
            for c_idx, cell in enumerate(cells):
                if c_idx > 0:
                    _append_child_or_text(target, text=" ")
                _render_latex_slice(cell, target, upright=upright)
        _append_child_or_text(target, text=" }")
    else:
        for idx, row in enumerate(rows):
            if idx > 0:
                _append_child_or_text(target, text="; ")
            cells = [c.strip() for c in row.split("&")]
            for c_idx, cell in enumerate(cells):
                if c_idx > 0:
                    _append_child_or_text(target, text=", ")
                _render_latex_slice(cell, target, upright=upright)
