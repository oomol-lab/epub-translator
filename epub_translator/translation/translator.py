from collections.abc import Callable, Generator
from dataclasses import dataclass
from enum import Enum, auto
from importlib.metadata import version as get_package_version
from os import PathLike
from pathlib import Path

from ..epub import (
    MetadataContext,
    TocContext,
    Zip,
    mark_mathml_manifest_items,
    read_metadata,
    read_toc,
    search_spine_paths,
    write_metadata,
    write_toc,
)
from ..llm import LLM
from ..xml import XMLLikeNode, deduplicate_ids_in_element, find_first
from ..xml_translator import FillFailedEvent, SubmitKind, TranslationStyle, TranslationTask, XMLTranslator
from .epub_transcode import decode_metadata, decode_toc_list, encode_metadata, encode_toc_list
from .math_render import render_latex_in_element
from .punctuation import unwrap_french_quotes
from .xml_interrupter import XMLInterrupter


class _ElementType(Enum):
    TOC = auto()
    METADATA = auto()
    CHAPTER = auto()


@dataclass
class _ElementContext:
    element_type: _ElementType
    chapter_data: tuple[Path, XMLLikeNode] | None = None
    toc_context: TocContext | None = None
    metadata_context: MetadataContext | None = None


def translate(
    source_path: PathLike | str,
    target_path: PathLike | str,
    target_language: str,
    submit: SubmitKind,
    user_prompt: str | None = None,
    max_retries: int = 5,
    max_group_tokens: int = 2600,
    concurrency: int = 1,
    llm: LLM | None = None,
    translation_llm: LLM | None = None,
    fill_llm: LLM | None = None,
    on_progress: Callable[[float], None] | None = None,
    on_fill_failed: Callable[[FillFailedEvent], None] | None = None,
    translation_style: TranslationStyle | bool | None = None,
) -> None:
    translation_llm = translation_llm or llm
    fill_llm = fill_llm or llm
    if translation_llm is None:
        raise ValueError("Either translation_llm or llm must be provided")
    if fill_llm is None:
        raise ValueError("Either fill_llm or llm must be provided")

    translator = XMLTranslator(
        translation_llm=translation_llm,
        fill_llm=fill_llm,
        target_language=target_language,
        user_prompt=user_prompt,
        ignore_translated_error=False,
        max_retries=max_retries,
        max_fill_displaying_errors=10,
        max_group_score=max_group_tokens,
        cache_seed_content=f"{_get_version()}:{target_language}",
    )
    with Zip(
        source_path=Path(source_path).resolve(),
        target_path=Path(target_path).resolve(),
    ) as zip:
        # mimetype should be the first file in the EPUB ZIP
        zip.migrate(Path("mimetype"))

        total_chapters = sum(1 for _, _ in search_spine_paths(zip))
        toc_list, toc_context = read_toc(zip)
        metadata_fields, metadata_context = read_metadata(zip)
        epub_version = toc_context.version

        # Calculate weights: TOC (5%), Metadata (5%), Chapters (90%)
        toc_has_items = len(toc_list) > 0
        metadata_has_items = len(metadata_fields) > 0
        total_items = (1 if toc_has_items else 0) + (1 if metadata_has_items else 0) + total_chapters

        if total_items == 0:
            return

        interrupter = XMLInterrupter()
        toc_weight = 0.05 if toc_has_items else 0
        metadata_weight = 0.05 if metadata_has_items else 0
        chapters_weight = 1.0 - toc_weight - metadata_weight
        progress_per_chapter = chapters_weight / total_chapters if total_chapters > 0 else 0
        current_progress = 0.0
        pending_metadata = None
        mathml_chapter_paths: set[Path] = set()

        for translated_elem, context in translator.translate_elements(
            concurrency=concurrency,
            interrupt_source_text_segments=interrupter.interrupt_source_text_segments,
            interrupt_translated_text_segments=interrupter.interrupt_translated_text_segments,
            interrupt_block_element=interrupter.interrupt_block_element,
            on_fill_failed=on_fill_failed,
            tasks=_generate_tasks_from_book(
                zip=zip,
                toc_list=toc_list,
                toc_context=toc_context,
                metadata_fields=metadata_fields,
                metadata_context=metadata_context,
                submit=submit,
                translation_style=translation_style,
            ),
        ):
            if context.element_type == _ElementType.TOC:
                translated_elem = unwrap_french_quotes(translated_elem)
                decoded_toc = decode_toc_list(translated_elem)
                if context.toc_context is not None:
                    write_toc(zip, decoded_toc, context.toc_context)

                current_progress += toc_weight
                if on_progress:
                    on_progress(current_progress)

            elif context.element_type == _ElementType.METADATA:
                translated_elem = unwrap_french_quotes(translated_elem)
                pending_metadata = decode_metadata(translated_elem)

                current_progress += metadata_weight
                if on_progress:
                    on_progress(current_progress)

            elif context.element_type == _ElementType.CHAPTER:
                if context.chapter_data is not None:
                    chapter_path, xml = context.chapter_data
                    deduplicate_ids_in_element(xml.element)
                    has_mathml = render_latex_in_element(
                        element=xml.element,
                        use_mathml=(epub_version == 3),
                        xml_node=xml,
                    )
                    if epub_version == 3 and has_mathml:
                        mathml_chapter_paths.add(chapter_path)
                    with zip.replace(chapter_path) as target_file:
                        xml.save(target_file)

                current_progress += progress_per_chapter
                if on_progress:
                    on_progress(current_progress)

        opf_changed = epub_version == 3 and mark_mathml_manifest_items(metadata_context, mathml_chapter_paths)
        if pending_metadata is not None:
            write_metadata(zip, pending_metadata, metadata_context)
        elif opf_changed:
            write_metadata(zip, [], metadata_context)


def _generate_tasks_from_book(
    zip: Zip,
    toc_list: list,
    toc_context: TocContext,
    metadata_fields: list,
    metadata_context: MetadataContext,
    submit: SubmitKind,
    translation_style: TranslationStyle | bool | None = None,
) -> Generator[TranslationTask[_ElementContext], None, None]:
    head_submit = submit
    if head_submit == SubmitKind.APPEND_BLOCK:
        head_submit = SubmitKind.APPEND_TEXT

    if toc_list:
        yield TranslationTask(
            element=encode_toc_list(toc_list),
            action=head_submit,
            payload=_ElementContext(element_type=_ElementType.TOC, toc_context=toc_context),
        )

    if metadata_fields:
        yield TranslationTask(
            element=encode_metadata(metadata_fields),
            action=head_submit,
            payload=_ElementContext(element_type=_ElementType.METADATA, metadata_context=metadata_context),
        )

    for chapter_path, media_type in search_spine_paths(zip):
        with zip.read(chapter_path) as chapter_file:
            xml = XMLLikeNode(
                file=chapter_file,
                is_html_like=(media_type == "text/html"),
            )
        body_element = find_first(xml.element, "body")
        if body_element is not None:
            yield TranslationTask(
                element=body_element,
                action=submit,
                payload=_ElementContext(
                    element_type=_ElementType.CHAPTER,
                    chapter_data=(chapter_path, xml),
                ),
                translation_style=translation_style,
            )


def _get_version() -> str:
    try:
        return get_package_version("epub-translator")
    except Exception:
        return "development"
