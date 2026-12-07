<div align=center>
  <h1>EPUB Translator</h1>
  <p>
    <a href="https://github.com/oomol-lab/epub-translator/actions/workflows/merge-build.yml" target="_blank"><img src="https://img.shields.io/github/actions/workflow/status/oomol-lab/epub-translator/merge-build.yml" alt="ci" /></a>
    <a href="https://pypi.org/project/epub-translator/" target="_blank"><img src="https://img.shields.io/badge/pip_install-epub--translator-blue" alt="pip install epub-translator" /></a>
    <a href="https://pypi.org/project/epub-translator/" target="_blank"><img src="https://img.shields.io/pypi/v/epub-translator.svg" alt="pypi epub-translator" /></a>
    <a href="https://pypi.org/project/epub-translator/" target="_blank"><img src="https://img.shields.io/pypi/pyversions/epub-translator.svg" alt="python versions" /></a>
    <a href="https://github.com/oomol-lab/epub-translator/blob/main/LICENSE" target="_blank"><img src="https://img.shields.io/github/license/oomol-lab/epub-translator" alt="license" /></a>
    <a href="https://pdfcraft.ai/connect/?utm_source=epub_translator_readme&amp;utm_medium=referral&amp;utm_campaign=pdfcraft_online&amp;utm_content=readme_en_badge_mcp" target="_blank"><img src="https://img.shields.io/badge/MCP-ready-111827" alt="MCP ready" /></a>
    <a href="https://pdfcraft.ai/docs/api/overview/?utm_source=epub_translator_readme&amp;utm_medium=referral&amp;utm_campaign=pdfcraft_online&amp;utm_content=readme_en_badge_api" target="_blank"><img src="https://img.shields.io/badge/OpenAPI-3.0.3-6BA539" alt="OpenAPI 3.0.3" /></a>
  </p>
  <p>
    <a href="https://pdfcraft.ai/epub-translator/?utm_source=epub_translator_readme&amp;utm_medium=referral&amp;utm_campaign=pdfcraft_online&amp;utm_content=readme_en_top"><strong>Translate EPUB Online</strong></a> |
    <a href="https://pdfcraft.ai/connect/?utm_source=epub_translator_readme&amp;utm_medium=referral&amp;utm_campaign=pdfcraft_online&amp;utm_content=readme_en_top_mcp"><strong>MCP &amp; REST API</strong></a> |
    <a href="https://pdfcraft.ai/recharge/?utm_source=epub_translator_readme&amp;utm_medium=referral&amp;utm_campaign=pdfcraft_online&amp;utm_content=readme_en_top_pricing"><strong>Pricing</strong></a> |
    <a href="#quick-start"><strong>Python Quick Start</strong></a>
  </p>
  <p>English | <a href="./README_zh-CN.md">中文</a></p>
</div>


Want to read a book in a foreign language without losing the original context? EPUB Translator transforms any EPUB into a bilingual or translation-only edition with AI-powered translations, preserving chapters, table of contents, images, and formatting.

<table>
  <tr>
    <td width="33.33%" align="center"><img src="https://raw.githubusercontent.com/oomol-lab/epub-translator/main/docs/images/deployment-options/pdfcraft-cloud.svg" alt="PDF Craft Cloud" width="140"></td>
    <td width="33.33%" align="center"><img src="https://raw.githubusercontent.com/oomol-lab/epub-translator/main/docs/images/deployment-options/self-hosted.svg" alt="Self-hosted" width="140"></td>
    <td width="33.33%" align="center"><img src="https://raw.githubusercontent.com/oomol-lab/epub-translator/main/docs/images/deployment-options/api-mcp.svg" alt="API &amp; MCP" width="140"></td>
  </tr>
  <tr>
    <td width="33.33%" valign="top">No Python or LLM API key setup needed. Upload an EPUB in your browser to export a bilingual or translation-only edition, with pay-as-you-go credits and no subscription.</td>
    <td width="33.33%" valign="top">Run locally with <code>pip install epub-translator</code> and your own LLM endpoint. Full control over prompts, models, and files.</td>
    <td width="33.33%" valign="top">Connect whole-book EPUB and PDF translation to Claude, Cursor, Codex, or your own apps via 1-click remote MCP and hosted REST API.</td>
  </tr>
  <tr>
    <td width="33.33%" align="center">🚀 <a href="https://pdfcraft.ai/epub-translator/?utm_source=epub_translator_readme&amp;utm_medium=referral&amp;utm_campaign=pdfcraft_online&amp;utm_content=readme_en_table_cloud"><strong>Translate EPUB Online</strong></a></td>
    <td width="33.33%" align="center"><a href="#quick-start"><strong>Self-host</strong></a></td>
    <td width="33.33%" align="center"><a href="https://pdfcraft.ai/connect/?utm_source=epub_translator_readme&amp;utm_medium=referral&amp;utm_campaign=pdfcraft_online&amp;utm_content=readme_en_table_mcp"><strong>Connect MCP &amp; API</strong></a></td>
  </tr>
</table>

Want to check output quality or cost before uploading? Download [bilingual vs. translation-only sample EPUBs](https://pdfcraft.ai/blog/epub-translation-output-modes/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_samples), read the [EPUB translator benchmark](https://pdfcraft.ai/blog/epub-translation-benchmark-pdf-craft-vs-otranslator-booktranslator/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_benchmark), or check [pay-as-you-go pricing](https://pdfcraft.ai/recharge/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_pricing). Working with a scanned PDF instead? Try [PDF to EPUB](https://pdfcraft.ai/pdf-craft/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_pdf_craft) or [PDF Translator](https://pdfcraft.ai/pdf-translator/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_pdf_translator).

![Translation Effect](https://raw.githubusercontent.com/oomol-lab/epub-translator/main/docs/images/translation.png)

## Translate Online (No Setup Required)

Don't want to install Python, configure token encodings, or manage LLM API keys? **[PDF Craft EPUB Translator](https://pdfcraft.ai/epub-translator/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_online_intro)** is the official online app built on the same bilingual EPUB translation engine. Upload an `.epub` in your browser, choose bilingual or translation-only output, see the word count and credit estimate before submitting, and download the finished EPUB.

**[Upload your EPUB and translate it online →](https://pdfcraft.ai/epub-translator/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_online_cta)**

[![EPUB Translator Online Version](https://raw.githubusercontent.com/oomol-lab/epub-translator/main/docs/images/online-en.png)](https://pdfcraft.ai/epub-translator/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_online_screenshot)

Looking for a desktop or mobile reader to read and compare translated EPUBs side-by-side? Download [PDF Craft Desktop and iOS](https://pdfcraft.ai/download/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_download).

## Installation

```bash
pip install epub-translator
```

**Requirements**: Python 3.11, 3.12, or 3.13

> Just want to translate a book without setting up Python or an LLM API key? [Translate your EPUB online with PDF Craft →](https://pdfcraft.ai/epub-translator/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_quickstart_callout) or [connect via MCP and REST API →](https://pdfcraft.ai/connect/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_quickstart_mcp).

## Quick Start

### Using Python API

```python
from epub_translator import LLM, translate, language, SubmitKind

# Initialize LLM with your API credentials
llm = LLM(
    key="your-api-key",
    url="https://api.openai.com/v1",
    model="gpt-4",
    token_encoding="o200k_base",
)

# Translate EPUB file using language constants
translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
)
```

### With Progress Tracking

```python
from tqdm import tqdm

with tqdm(total=100, desc="Translating", unit="%") as pbar:
    last_progress = 0.0

    def on_progress(progress: float):
        nonlocal last_progress
        increment = (progress - last_progress) * 100
        pbar.update(increment)
        last_progress = progress

    translate(
        source_path="source.epub",
        target_path="translated.epub",
        target_language="English",
        submit=SubmitKind.APPEND_BLOCK,
        llm=llm,
        on_progress=on_progress,
    )
```

### Visual Workflow (OOMOL Studio)

You can also run the open-source workflow locally in [OOMOL Studio](https://hub.oomol.com/package/books-translator?open=true):

[![Watch the Tutorial](https://raw.githubusercontent.com/oomol-lab/epub-translator/main/docs/images/link2youtube.png)](https://www.youtube.com/watch?v=QsAdiskxfXI)

## API Reference

### `LLM` Class

Initialize the LLM client for translation:

```python
LLM(
    key: str,                          # API key
    url: str,                          # API endpoint URL
    model: str,                        # Model name (e.g., "gpt-4")
    token_encoding: str,               # Token encoding (e.g., "o200k_base")
    cache_path: PathLike | None = None,           # Cache directory path
    timeout: float | None = None,                  # Request timeout in seconds
    top_p: float | tuple[float, float] | None = None,
    temperature: float | tuple[float, float] | None = None,
    retry_times: int = 5,                         # Number of retries on failure
    retry_interval_seconds: float = 6.0,          # Interval between retries
    log_dir_path: PathLike | None = None,         # Log directory path
)
```

### `translate` Function

Translate an EPUB file:

```python
translate(
    source_path: PathLike | str,       # Source EPUB file path
    target_path: PathLike | str,       # Output EPUB file path
    target_language: str,              # Target language (e.g., "English", "Chinese")
    submit: SubmitKind,                # How to insert translations (REPLACE, APPEND_TEXT, or APPEND_BLOCK)
    user_prompt: str | None = None,    # Custom translation instructions
    max_retries: int = 5,              # Maximum retries for failed translations
    max_group_tokens: int = 2600,      # Maximum tokens per translation group
    concurrency: int = 1,              # Number of concurrent translation tasks (default: 1)
    llm: LLM | None = None,            # Single LLM instance for both translation and filling
    translation_llm: LLM | None = None,  # LLM instance for translation (overrides llm)
    fill_llm: LLM | None = None,       # LLM instance for XML filling (overrides llm)
    on_progress: Callable[[float], None] | None = None,  # Progress callback (0.0-1.0)
    on_fill_failed: Callable[[FillFailedEvent], None] | None = None,  # Error callback
    translation_style: TranslationStyle | bool | None = None,  # Optional styling for bilingual output
)
```

**Note**: Either `llm` or both `translation_llm` and `fill_llm` must be provided. Using separate LLMs allows for task-specific optimization.

#### Submit Modes

The `submit` parameter controls how translated content is inserted into the document. Use `SubmitKind` enum to specify the insertion mode:

```python
from epub_translator import SubmitKind

# Three available modes:
# - SubmitKind.REPLACE: Replace original content with translation (single-language output)
# - SubmitKind.APPEND_TEXT: Append translation as inline text (bilingual output)
# - SubmitKind.APPEND_BLOCK: Append translation as block elements (bilingual output, recommended)
```

**Mode Comparison:**

- **`SubmitKind.REPLACE`**: Creates a single-language translation by replacing original text with translated content. Useful for creating books in the target language only.

- **`SubmitKind.APPEND_TEXT`**: Appends translations as inline text immediately after the original content. Both languages appear in the same paragraph, creating a continuous reading flow.

- **`SubmitKind.APPEND_BLOCK`** (Recommended): Appends translations as separate block elements (paragraphs) after the original. This creates clear visual separation between languages, making it ideal for side-by-side bilingual reading.

**Example:**

```python
# For bilingual books (recommended)
translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
)

# For single-language translation
translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.REPLACE,
    llm=llm,
)
```

#### Language Constants

EPUB Translator provides predefined language constants for convenience. You can use these constants instead of writing language names as strings:

```python
from epub_translator import language

# Usage example:
translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
)

# You can also use custom language strings:
translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language="Icelandic",  # For languages not in the constants
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
)
```

### Error Handling with `on_fill_failed`

Monitor translation errors using the `on_fill_failed` callback. The system automatically retries failed translations up to `max_retries` times (default: 5). Most errors are recovered during retries and don't affect the final output.

```python
from epub_translator import FillFailedEvent

def handle_fill_error(event: FillFailedEvent):
    # Only log critical errors that will affect the final EPUB
    if event.over_maximum_retries:
        print(f"Critical error after {event.retried_count} attempts:")
        print(f"  {event.error_message}")
        print("  This error will be present in the final EPUB file!")

translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
    on_fill_failed=handle_fill_error,
)
```

**Understanding Error Severity:**

The `FillFailedEvent` contains:
- `error_message: str` - Description of the error
- `retried_count: int` - Current retry attempt number (1 to max_retries)
- `over_maximum_retries: bool` - Whether the error is critical

**Error Categories:**

- **Recoverable errors** (`over_maximum_retries=False`): Errors during retry attempts. The system will continue retrying and may resolve these automatically. Safe to ignore in most cases.

- **Critical errors** (`over_maximum_retries=True`): Errors that persist after all retry attempts. These will appear in the final EPUB file and should be investigated.

**Advanced Usage:**

For verbose logging during translation debugging:

```python
def handle_fill_error(event: FillFailedEvent):
    if event.over_maximum_retries:
        # Critical: affects final output
        print(f"❌ CRITICAL: {event.error_message}")
    else:
        # Informational: system is retrying
        print(f"⚠️  Retry {event.retried_count}: {event.error_message}")
```

### Dual-LLM Architecture

Use separate LLM instances for translation and XML structure filling with different optimization parameters:

```python
# Create two LLM instances with different temperatures
translation_llm = LLM(
    key="your-api-key",
    url="https://api.openai.com/v1",
    model="gpt-4",
    token_encoding="o200k_base",
    temperature=0.8,  # Higher temperature for creative translation
)

fill_llm = LLM(
    key="your-api-key",
    url="https://api.openai.com/v1",
    model="gpt-4",
    token_encoding="o200k_base",
    temperature=0.3,  # Lower temperature for structure preservation
)

translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    translation_llm=translation_llm,
    fill_llm=fill_llm,
)
```

## Configuration Examples

### OpenAI

```python
llm = LLM(
    key="sk-...",
    url="https://api.openai.com/v1",
    model="gpt-4",
    token_encoding="o200k_base",
)
```

### Azure OpenAI

```python
llm = LLM(
    key="your-azure-key",
    url="https://your-resource.openai.azure.com/openai/deployments/your-deployment",
    model="gpt-4",
    token_encoding="o200k_base",
)
```

### Other OpenAI-Compatible Services

Any service with an OpenAI-compatible API can be used:

```python
llm = LLM(
    key="your-api-key",
    url="https://your-service.com/v1",
    model="your-model",
    token_encoding="o200k_base",  # Match your model's encoding
)
```

## Advanced Features

### Custom Translation Prompts

Provide specific translation instructions:

```python
translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language="English",
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
    user_prompt="Use formal language and preserve technical terminology",
)
```

### Caching for Progress Recovery

Enable caching to resume translation progress after failures:

```python
llm = LLM(
    key="your-api-key",
    url="https://api.openai.com/v1",
    model="gpt-4",
    token_encoding="o200k_base",
    cache_path="./translation_cache",  # Translations are cached here
)
```

### Concurrent Translation

Speed up translation by processing multiple text segments concurrently. Use the `concurrency` parameter to control how many translation tasks run in parallel:

```python
translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language="English",
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
    concurrency=4,  # Process 4 segments concurrently
)
```

**Performance Tips:**

- Start with `concurrency=4` and adjust based on your API rate limits and system resources
- Higher concurrency values can significantly reduce translation time for large books
- The translation order is preserved regardless of concurrency settings
- Monitor your API provider's rate limits to avoid throttling

**Thread Safety:**

When using `concurrency > 1`, ensure that any custom callback functions (`on_progress`, `on_fill_failed`) are thread-safe. Built-in callbacks are thread-safe by default.

### Token Usage Monitoring

Track token consumption during translation to monitor API costs and usage:

```python
from epub_translator import LLM, translate, language, SubmitKind

llm = LLM(
    key="your-api-key",
    url="https://api.openai.com/v1",
    model="gpt-4",
    token_encoding="o200k_base",
)

translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
)

# Access token statistics after translation
print(f"Total tokens: {llm.total_tokens}")
print(f"Input tokens: {llm.input_tokens}")
print(f"Input cache tokens: {llm.input_cache_tokens}")
print(f"Output tokens: {llm.output_tokens}")
```

**Available Statistics:**

- `total_tokens` - Total number of tokens used (input + output)
- `input_tokens` - Number of prompt/input tokens
- `input_cache_tokens` - Number of cached input tokens (when using prompt caching)
- `output_tokens` - Number of generated/completion tokens

**Real-time Monitoring:**

You can also monitor token usage in real-time during translation:

```python
from tqdm import tqdm
import time

with tqdm(total=100, desc="Translating", unit="%") as pbar:
    last_progress = 0.0
    start_time = time.time()

    def on_progress(progress: float):
        nonlocal last_progress
        increment = (progress - last_progress) * 100
        pbar.update(increment)
        last_progress = progress

        # Update token stats in progress bar
        pbar.set_postfix({
            'tokens': llm.total_tokens,
            'cost_est': f'${llm.total_tokens * 0.00001:.4f}'  # Estimate based on your pricing
        })

    translate(
        source_path="source.epub",
        target_path="translated.epub",
        target_language=language.ENGLISH,
        submit=SubmitKind.APPEND_BLOCK,
        llm=llm,
        on_progress=on_progress,
    )

    elapsed = time.time() - start_time
    print(f"\nTranslation completed in {elapsed:.1f}s")
    print(f"Total tokens used: {llm.total_tokens:,}")
    print(f"Average tokens/second: {llm.total_tokens/elapsed:.1f}")
```

**Dual-LLM Token Tracking:**

When using separate LLMs for translation and filling, each LLM tracks its own statistics:

```python
translation_llm = LLM(key="...", url="...", model="gpt-4", token_encoding="o200k_base")
fill_llm = LLM(key="...", url="...", model="gpt-4", token_encoding="o200k_base")

translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    translation_llm=translation_llm,
    fill_llm=fill_llm,
)

print(f"Translation tokens: {translation_llm.total_tokens}")
print(f"Fill tokens: {fill_llm.total_tokens}")
print(f"Combined total: {translation_llm.total_tokens + fill_llm.total_tokens}")
```

**Note:** Token statistics are cumulative across all API calls made by the LLM instance. The counts only increase and are thread-safe when using concurrent translation.

### Visual Styling for Bilingual Editions

By default, `translate()` leaves appended translations unstyled (`translation_style=None`) to preserve the book's native typography. To visually distinguish translations in `SubmitKind.APPEND_BLOCK` and `SubmitKind.APPEND_TEXT` modes, pass `translation_style=True` for the built-in muted slate card preset, or customize it with `TranslationStyle`:

```python
from epub_translator import SubmitKind, TranslationStyle, language, translate

# Enable the built-in muted dark-blue text + soft card background preset
translate(
    source_path="source.epub",
    target_path="translated.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
    translation_style=True,
)

# Or customize colors / disable card background or accent border
translate(
    source_path="source.epub",
    target_path="translated-custom.epub",
    target_language=language.ENGLISH,
    submit=SubmitKind.APPEND_BLOCK,
    llm=llm,
    translation_style=TranslationStyle(
        color="#3B526B",
        background_color="#F3F6FA",  # Set to None to disable card background
        border_color="#B6C7DA",      # Set to None to omit left accent border
    ),
)
```

In `SubmitKind.APPEND_BLOCK`, translations are styled as card blocks (or inline pills when the target node itself is inline); in `SubmitKind.APPEND_TEXT`, translations are wrapped in an inline pill `<span>`.

### Mathematical Formulas (LaTeX & MathML)

EPUB Translator preserves and renders mathematical notation automatically—even when `user_prompt` is omitted or empty:

- **Built-in LaTeX instructions**: Translation prompts instruct the LLM to preserve existing LaTeX expressions (`$...$` inline and `$$...$$` display/block), and when `user_prompt` is omitted or empty, forbid adding formatting syntax beyond mathematical notation already present in the source. You can also pass a custom `user_prompt` (for example, to request converting plain formulas into LaTeX).
- **EPUB 3 native MathML**: When targeting EPUB 3 books, `$ ... $` and `$$ ... $$` expressions are compiled to `<math xmlns="http://www.w3.org/1998/Math/MathML">` via `latex2mathml`, and chapters containing formulas are tagged with `properties="mathml"` in the OPF `<manifest>`.
- **EPUB 2 fallback & safety**: EPUB 2 books (and any expression that fails MathML conversion) are rendered to clean XHTML with Unicode math symbols, `<sub>`/`<sup>`, and upright function names; LaTeX split across inline formatting tags (such as `$<i>n</i>$` or `$S<sub>1</sub>$`) is recombined before rendering, while currency amounts (such as `$100` to `$200`) are left untouched.

### Inline Spacing & Inline Media Preservation

- **Whitespace preservation across inline tags**: Inline segmentation and text combination preserve boundary whitespace across adjacent inline elements (`<b>foo</b> <i>bar</i>`), nested wrappers (`<span><b>foo</b></span> <i>bar</i>`), and `<br/>` line breaks so translated words do not concatenate unintentionally.
- **Legacy inline tag support**: Legacy HTML inline formatting tags (`<tt>`, `<font>`, `<big>`, `<strike>`) are handled uniformly alongside modern inline tags.
- **Inline media preservation in `REPLACE` mode**: Inline `<img>`, `<svg>`, and media-only `<a>` elements nested inside translated blocks are preserved and re-attached in `SubmitKind.REPLACE` mode instead of being dropped.

## Related Projects

- [PDF Craft](https://github.com/oomol-lab/pdf-craft) ([Online App](https://pdfcraft.ai/pdf-craft/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_related_pdfcraft)): If your source book is a scanned or image-based PDF, PDF Craft can convert it to EPUB first so it is ready for translation, or translate scanned PDFs directly online. See this [demo video](https://www.bilibili.com/video/BV1tMQZY5EYY/) for the full scanned PDF to bilingual EPUB workflow.
- [Wiki Graph](https://github.com/oomol-lab/wiki-graph): If you want more than translation and need a structural digest of the book, Wiki Graph turns an EPUB into summaries, chapter topology, and a knowledge graph.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Online EPUB Translator**: [PDF Craft EPUB Translator](https://pdfcraft.ai/epub-translator/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_footer)
- **MCP & REST API**: [Connect Claude, Cursor, and Agents](https://pdfcraft.ai/connect/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_footer_mcp) | [REST API Docs](https://pdfcraft.ai/docs/api/overview/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_footer_api)
- **Desktop & iOS Reader**: [Download PDF Craft](https://pdfcraft.ai/download/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_footer_download)
- **Pricing**: [Pay-as-you-go Credits](https://pdfcraft.ai/recharge/?utm_source=epub_translator_readme&utm_medium=referral&utm_campaign=pdfcraft_online&utm_content=readme_en_footer_pricing)
- **Issues**: [GitHub Issues](https://github.com/oomol-lab/epub-translator/issues)
