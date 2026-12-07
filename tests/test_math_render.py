import unittest
from io import BytesIO
from pathlib import Path
from xml.etree.ElementTree import fromstring, tostring

from jinja2 import Environment, FileSystemLoader

from epub_translator.epub import MetadataContext, mark_mathml_manifest_items
from epub_translator.translation.math_render import render_latex_in_element
from epub_translator.xml import XMLLikeNode


class TestMathRenderEpub3(unittest.TestCase):
    """Tests for LaTeX -> MathML rendering in EPUB 3 mode."""

    def test_inline_and_block_math_to_mathml(self):
        root = fromstring("<p>Energy $E = mc^2$ and identity $$\\frac{a}{b} = 1$$ end.</p>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertTrue(has_mathml)
        math_elems = [elem for elem in root if elem.tag.endswith("math")]
        self.assertEqual(len(math_elems), 2)
        self.assertEqual(math_elems[0].get("display"), "inline")
        self.assertEqual(math_elems[0].get("xmlns"), "http://www.w3.org/1998/Math/MathML")
        self.assertEqual(math_elems[1].get("display"), "block")

        serialized = tostring(root, encoding="unicode")
        self.assertIn("Energy ", serialized)
        self.assertIn(" and identity ", serialized)
        self.assertIn(" end.", serialized)
        self.assertNotIn("$E = mc^2$", serialized)

    def test_spanned_math_across_inline_tags_unwrapped(self):
        root = fromstring("<p>Variable <i>$<i>n</i>$</i> and $S<sub><small><font>1</font></small></sub>$ done.</p>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertTrue(has_mathml)
        math_elems = [elem for elem in root if elem.tag.endswith("math")]
        self.assertEqual(len(math_elems), 2)
        self.assertEqual(root.findall("i"), [])

    def test_existing_mathml_namespace_preserved_on_xml_node(self):
        xhtml = (
            b'<?xml version="1.0" encoding="utf-8"?>'
            b'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:m="http://www.w3.org/1998/Math/MathML">'
            b"<body><p>Existing <m:math><m:mi>a</m:mi></m:math> and $x^2 + y^2$</p></body>"
            b"</html>"
        )
        xml_node = XMLLikeNode(BytesIO(xhtml), is_html_like=False)
        body = xml_node.element.find("body")
        assert body is not None

        has_mathml = render_latex_in_element(body, use_mathml=True, xml_node=xml_node)
        self.assertTrue(has_mathml)
        self.assertTrue(xml_node.has_namespace("http://www.w3.org/1998/Math/MathML"))

        output = BytesIO()
        xml_node.save(output)
        saved = output.getvalue().decode("utf-8")
        self.assertIn("<m:math", saved)

    def test_code_and_pre_tags_skipped(self):
        root = fromstring("<div><code>$x + y$</code><pre>$$a/b$$</pre></div>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertFalse(has_mathml)
        serialized = tostring(root, encoding="unicode")
        self.assertIn("<code>$x + y$</code>", serialized)
        self.assertIn("<pre>$$a/b$$</pre>", serialized)


class TestMathRenderEpub2Fallback(unittest.TestCase):
    """Tests for lightweight LaTeX -> XHTML conversion in EPUB 2 mode."""

    def test_inline_subscripts_superscripts_and_greek(self):
        root = fromstring("<p>Compute $\\alpha + x_{i}^{2} - \\sqrt{a + b}$ here.</p>")
        has_mathml = render_latex_in_element(root, use_mathml=False)

        self.assertFalse(has_mathml)
        serialized = tostring(root, encoding="unicode")
        self.assertIn("α", serialized)
        self.assertIn("<sub>", serialized)
        self.assertIn("<sup>", serialized)
        self.assertIn("√(<i>a</i> + <i>b</i>)", serialized)
        self.assertIn("−", serialized)

    def test_block_formula_wrapper_blackboard_and_cases(self):
        root = fromstring(
            "<p>$$f(x) = \\begin{cases} x, &amp; x \\in \\mathbb{R} \\\\"
            " 0, &amp; x &lt; 0 \\end{cases} + \\operatorname{Re}(z)$$</p>"
        )
        has_mathml = render_latex_in_element(root, use_mathml=False)

        self.assertFalse(has_mathml)
        block_spans = root.findall("span")
        self.assertEqual(len(block_spans), 1)
        self.assertIn("display: block", block_spans[0].get("style", ""))
        serialized = tostring(root, encoding="unicode")
        self.assertIn("ℝ", serialized)
        self.assertIn("∈", serialized)
        self.assertIn("Re", serialized)


class TestCurrencyAndManifestAndPrompts(unittest.TestCase):
    """Tests for currency false-positive guards, OPF manifest tagging, and translation prompts."""

    def test_currency_amounts_not_treated_as_latex(self):
        root = fromstring("<p>Prices range from $100 to $200 or $50 million to $100 million.</p>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertFalse(has_mathml)
        self.assertEqual(len(list(root)), 0)
        self.assertEqual(root.text, "Prices range from $100 to $200 or $50 million to $100 million.")

    def test_escaped_dollar_signs_left_untouched(self):
        root = fromstring("<p>Cost is \\$50 and profit is \\$80.</p>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertFalse(has_mathml)
        self.assertEqual(len(list(root)), 0)

    def test_mark_mathml_manifest_items_updates_matching_chapters(self):
        opf = (
            b'<?xml version="1.0" encoding="utf-8"?>'
            b'<package xmlns="http://www.idpf.org/2007/opf" version="3.0">'
            b"<manifest>"
            b'<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
            b'<item id="ch1" href="text/ch1.xhtml" media-type="application/xhtml+xml"/>'
            b'<item id="ch2" href="text/ch2.xhtml" media-type="application/xhtml+xml"/>'
            b"</manifest>"
            b"</package>"
        )
        xml_node = XMLLikeNode(BytesIO(opf), is_html_like=False)
        context = MetadataContext(opf_path=Path("OEBPS/content.opf"), xml_node=xml_node)

        changed = mark_mathml_manifest_items(
            context,
            {Path("OEBPS/nav.xhtml"), Path("OEBPS/text/ch2.xhtml")},
        )
        self.assertTrue(changed)
        # Re-running with the same paths should be idempotent
        self.assertFalse(mark_mathml_manifest_items(context, {Path("OEBPS/text/ch2.xhtml")}))

        items = {elem.get("id"): elem.get("properties") for elem in xml_node.element.findall(".//item")}
        self.assertEqual(items["nav"], "nav mathml")
        self.assertIsNone(items["ch1"])
        self.assertEqual(items["ch2"], "mathml")

    def test_translate_template_includes_latex_instructions_without_user_prompt(self):
        data_dir = Path(__file__).resolve().parent.parent / "epub_translator" / "data"
        env = Environment(loader=FileSystemLoader(str(data_dir)))
        template = env.get_template("translate.jinja")

        rendered_default = template.render(target_language="Russian", user_prompt=None)
        self.assertIn("$...$", rendered_default)
        self.assertIn("$$...$$", rendered_default)
        self.assertNotIn("<rules>", rendered_default)

        rendered_custom = template.render(target_language="Russian", user_prompt="Keep formal tone")
        self.assertIn("$...$", rendered_custom)
        self.assertIn("<rules>", rendered_custom)
        self.assertIn("Keep formal tone", rendered_custom)

    def test_head_and_title_skipped(self):
        root = fromstring("<html><head><title>Energy $E = mc^2$</title></head><body><p>Body $x^2$</p></body></html>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertTrue(has_mathml)
        title = root.find(".//title")
        assert title is not None
        self.assertEqual(title.text, "Energy $E = mc^2$")
        self.assertEqual(len(list(title)), 0)
        body_math = root.findall(".//body//math")
        self.assertEqual(len(body_math), 1)

    def test_unwrap_italic_wrapper_preserves_surrounding_whitespace(self):
        root = fromstring("<p>before<i> $x$ </i>after</p>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertTrue(has_mathml)
        self.assertEqual(root.findall("i"), [])
        self.assertEqual(root.text, "before ")
        math_elem = root[0]
        self.assertEqual(math_elem.tail, " after")

    def test_closing_dollar_inside_inline_child_and_trailing_text(self):
        root1 = fromstring("<p>$x<i>+y$</i></p>")
        self.assertTrue(render_latex_in_element(root1, use_mathml=True))
        self.assertEqual(len(root1.findall("math")), 1)
        self.assertNotIn("$", tostring(root1, encoding="unicode"))

        root2 = fromstring("<p>$x<i>+y$ after</i> tail</p>")
        self.assertTrue(render_latex_in_element(root2, use_mathml=True))
        self.assertEqual(len(root2.findall("math")), 1)
        italic = root2.find("i")
        assert italic is not None
        self.assertEqual(italic.text, " after")
        self.assertEqual(italic.tail, " tail")

    def test_spanned_math_preserves_id_anchors(self):
        root = fromstring('<p>See $x<sub id="eq-index">1</sub>$ link.</p>')
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertTrue(has_mathml)
        anchored = root.find('.//span[@id="eq-index"]')
        self.assertIsNotNone(anchored)
        assert anchored is not None
        self.assertEqual(len(anchored.findall("math")), 1)
        self.assertEqual(anchored.tail, " link.")

    def test_epub2_fraction_with_exponent_grouped(self):
        root = fromstring("<p>$\\frac{2}{3}^2$</p>")
        has_mathml = render_latex_in_element(root, use_mathml=False)

        self.assertFalse(has_mathml)
        serialized = tostring(root, encoding="unicode")
        self.assertIn("<span>(2/3)</span><sup>2</sup>", serialized)

    def test_spaced_inline_math_supported_and_currency_rejected(self):
        root = fromstring("<p>Value $ x^2 $ and costs $ 100 or $ 200.</p>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertTrue(has_mathml)
        self.assertEqual(len(root.findall("math")), 1)
        serialized = tostring(root, encoding="unicode")
        self.assertIn(" and costs $ 100 or $ 200.", serialized)

    def test_spaced_spanned_math_and_numeric_arithmetic(self):
        root = fromstring("<p>$ x<sup>2</sup> $ and $ 2 + 2 $ vs costs $ 100 - $ 200.</p>")
        has_mathml = render_latex_in_element(root, use_mathml=True)

        self.assertTrue(has_mathml)
        self.assertEqual(len(root.findall("math")), 2)
        serialized = tostring(root, encoding="unicode")
        self.assertIn("costs $ 100 - $ 200.", serialized)


if __name__ == "__main__":
    unittest.main()
