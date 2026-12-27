import io
import unittest
from typing import cast
from xml.etree.ElementTree import Element, fromstring

from epub_translator.xml.deduplication import deduplicate_ids_in_element
from epub_translator.xml.xml_like import XMLLikeNode


class TestXMLLikeNode(unittest.TestCase):
    """测试 XMLLikeNode 类的功能"""

    def test_preserve_encoding_utf8(self):
        """测试保留 UTF-8 编码"""
        original_content = b"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head><title>Test</title></head>
<body><p>Hello World</p></body>
</html>"""

        # 读取并修改
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 修改元素
        cast(Element, node.element.find(".//p")).text = "Modified Text"

        # 保存
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        # 验证头部保留
        self.assertIn('<?xml version="1.0" encoding="UTF-8"?>', result)
        self.assertIn("<!DOCTYPE html>", result)
        self.assertIn("Modified Text", result)

    def test_preserve_encoding_utf16(self):
        """测试保留 UTF-16 编码"""
        original_content = '<?xml version="1.0" encoding="UTF-16"?><root><item>测试</item></root>'.encode("utf-16")

        # 读取
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 验证编码检测正确
        self.assertIn("utf-16", node.encoding.lower())

    def test_clean_namespaces(self):
        """测试清理命名空间"""
        original_content = b"""<?xml version="1.0"?>
<html xmlns="http://www.w3.org/1999/xhtml">
<body>
<div xmlns:epub="http://www.idpf.org/2007/ops" epub:type="chapter">
<p>Content with namespace</p>
</div>
</body>
</html>"""

        # 读取
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 验证命名空间被提取
        self.assertTrue(len(node.namespaces) > 0)

        # 验证元素标签已清理（不再包含 {namespace}）
        for elem in node.element.iter():
            self.assertNotIn("{", elem.tag)

        # 保存
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        # 验证命名空间声明在根元素
        self.assertIn('xmlns="http://www.w3.org/1999/xhtml"', result)

    def test_preserve_header_without_xml_declaration(self):
        """测试没有 XML 声明的情况"""
        original_content = b"""<html>
<head><title>Simple</title></head>
<body><p>No declaration</p></body>
</html>"""

        # 读取并保存
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue()

        # 不应该添加 XML 声明
        self.assertNotIn(b"<?xml", result)

    def test_opf_file_with_multiple_namespaces(self):
        """测试 OPF 文件（多个命名空间）"""
        original_content = b"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="2.0">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:title>Book Title</dc:title>
<dc:creator>Author Name</dc:creator>
</metadata>
</package>"""

        # 读取
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 修改内容
        title_elem = node.element.find(".//title")
        if title_elem is not None:
            title_elem.text = "New Title"

        # 保存
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        # 验证命名空间声明
        self.assertIn("xmlns", result)
        # 验证内容修改成功
        if title_elem is not None:
            self.assertIn("New Title", result)

    def test_ncx_file(self):
        """测试 NCX 文件"""
        original_content = b"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE ncx PUBLIC "-//NISO//DTD ncx 2005-1//EN" "http://www.daisy.org/z3986/2005/ncx-2005-1.dtd">
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
<head>
<meta name="dtb:uid" content="urn:uuid:12345"/>
</head>
<docTitle>
<text>Table of Contents</text>
</docTitle>
</ncx>"""

        # 读取
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 保存
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        # 验证 DOCTYPE 保留
        self.assertIn("<!DOCTYPE", result)
        self.assertIn("Table of Contents", result)

    def test_complex_header(self):
        """测试复杂的 header（多个处理指令、注释等）"""
        original_content = b"""<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="style.xsl"?>
<!-- This is a comment -->
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
<!-- Another comment -->
<?custom-instruction data="value"?>
<html xmlns="http://www.w3.org/1999/xhtml">
<head><title>Complex Header</title></head>
<body><p>Content</p></body>
</html>"""

        # 读取
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 保存
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        # 验证所有 header 内容都被保留
        self.assertIn('<?xml version="1.0" encoding="UTF-8"?>', result)
        self.assertIn('<?xml-stylesheet type="text/xsl" href="style.xsl"?>', result)
        self.assertIn("<!-- This is a comment -->", result)
        self.assertIn("<!DOCTYPE html", result)
        self.assertIn("<!-- Another comment -->", result)
        self.assertIn('<?custom-instruction data="value"?>', result)
        self.assertIn("Complex Header", result)

    def test_header_with_whitespace_and_newlines(self):
        """测试 header 中包含大量空白和换行的情况"""
        original_content = b"""

<?xml version="1.0" encoding="UTF-8"?>


<!DOCTYPE html>


<html>
<head><title>Test</title></head>
<body><p>Content</p></body>
</html>"""

        # 读取
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 保存
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        # 验证 header（包括所有空白）被保留
        # header 应该包含从开始到 <html 之前的所有内容
        lines = result.split("<html>")
        header_part = lines[0]
        self.assertIn("<?xml", header_part)
        self.assertIn("<!DOCTYPE", header_part)
        # 验证保留了空白行
        self.assertTrue("\n\n" in header_part)

    def test_namespace_prefix_restoration(self):
        """测试命名空间前缀恢复 - 修复 namespace prefix 丢失的核心问题"""
        original_content = b"""<?xml version="1.0" encoding="utf-8"?>
<package version="3.0" unique-identifier="uid" xml:lang="en" xmlns="http://www.idpf.org/2007/opf" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <metadata>
    <dc:identifier id="uid">test-book-id</dc:identifier>
    <dc:language>en</dc:language>
    <dc:title>Test Book Title</dc:title>
    <dc:creator>Test Author</dc:creator>
    <meta property="dcterms:modified">2025-12-31T00:00:00Z</meta>
  </metadata>
</package>"""

        # 读取并解析
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 验证内部标签已被清理（不包含命名空间 URI）
        for elem in node.element.iter():
            self.assertNotIn("{", elem.tag, f"Tag should be cleaned: {elem.tag}")

        # 保存
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        # 核心验证：namespace prefix 必须恢复
        self.assertIn('xmlns:dc="http://purl.org/dc/elements/1.1/"', result, "DC namespace declaration missing")
        self.assertIn("<dc:identifier", result, "dc:identifier prefix missing")
        self.assertIn("</dc:identifier>", result, "dc:identifier closing tag prefix missing")
        self.assertIn("<dc:language>", result, "dc:language prefix missing")
        self.assertIn("</dc:language>", result, "dc:language closing tag prefix missing")
        self.assertIn("<dc:title>", result, "dc:title prefix missing")
        self.assertIn("</dc:title>", result, "dc:title closing tag prefix missing")
        self.assertIn("<dc:creator>", result, "dc:creator prefix missing")
        self.assertIn("</dc:creator>", result, "dc:creator closing tag prefix missing")

        # 验证 xml:lang 属性（保留的 XML namespace）
        self.assertIn('xml:lang="en"', result, "xml:lang attribute missing")

        # 验证内容完整性
        self.assertIn("test-book-id", result)
        self.assertIn("Test Book Title", result)
        self.assertIn("Test Author", result)

    def test_mathml_namespace_prefix_restoration(self):
        """测试 MathML 命名空间前缀恢复"""
        original_content = b"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:m="http://www.w3.org/1998/Math/MathML">
<head><title>Math Test</title></head>
<body>
  <p>Inline math: <m:math display="inline"><m:mrow><m:mi>x</m:mi><m:mo>=</m:mo><m:mn>1</m:mn></m:mrow></m:math></p>
</body>
</html>"""

        # 读取并解析
        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        # 保存
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        # 验证 MathML namespace 声明
        self.assertIn('xmlns:m="http://www.w3.org/1998/Math/MathML"', result, "MathML namespace declaration missing")

        # 验证 MathML 元素的 prefix 恢复
        self.assertIn("<m:math", result, "m:math prefix missing")
        self.assertIn("</m:math>", result, "m:math closing tag prefix missing")
        self.assertIn("<m:mrow>", result, "m:mrow prefix missing")
        self.assertIn("</m:mrow>", result, "m:mrow closing tag prefix missing")
        self.assertIn("<m:mi>", result, "m:mi prefix missing")
        self.assertIn("<m:mo>", result, "m:mo prefix missing")
        self.assertIn("<m:mn>", result, "m:mn prefix missing")

    def test_unquoted_html_named_entities_are_supported(self):
        """测试引号外的 HTML 命名实体会被规范化为 XML 可解析内容"""
        original_content = b"""<html>
<body><p>A&nbsp;B &copy; &mdash; &lt;tag&gt; &#169; &#xA0;</p></body>
</html>"""

        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        p = node.element.find(".//p")
        self.assertIsNotNone(p)
        p = cast(Element, p)
        self.assertEqual(p.text, "A\u00a0B \u00a9 \u2014 <tag> \u00a9 \u00a0")

    def test_apostrophe_in_text_does_not_disable_html_entity_normalization(self):
        """测试正文中的 apostrophe 不会影响后续 HTML 命名实体规范化"""
        original_content = b"""<html>
<body><p>It's &copy;</p></body>
</html>"""

        input_file = io.BytesIO(original_content)
        node = XMLLikeNode(input_file)

        p = node.element.find(".//p")
        self.assertIsNotNone(p)
        p = cast(Element, p)
        self.assertEqual(p.text, "It's \u00a9")

    def test_quoted_html_named_entities_are_left_unchanged(self):
        """测试引号内的 HTML 命名实体不会被规范化"""
        original_content = b"""<html>
<body><p title="A&nbsp;B">Hello</p></body>
</html>"""

        input_file = io.BytesIO(original_content)
        with self.assertRaises(ValueError):
            XMLLikeNode(input_file)

    def test_xlink_href_does_not_prefix_plain_html_href(self):
        """Regression test for issue #154: xlink:href must not turn plain href into a namespaced attribute."""
        original_content = b"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"
      xmlns:xlink="http://www.w3.org/1999/xlink">
<head><link href="../Styles/style.css" rel="stylesheet" type="text/css"/></head>
<body>
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 800">
    <image width="600" height="800" xlink:href="../Images/map.jpg"/>
  </svg>
  <p>Text<a href="notes.xhtml#n1" epub:type="noteref" id="r1">1</a> more.</p>
</body></html>"""

        node = XMLLikeNode(io.BytesIO(original_content))
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        parsed = fromstring(result)
        xhtml_ns = "http://www.w3.org/1999/xhtml"
        svg_ns = "http://www.w3.org/2000/svg"
        xlink_ns = "http://www.w3.org/1999/xlink"
        epub_ns = "http://www.idpf.org/2007/ops"

        link_elem = parsed.find(f".//{{{xhtml_ns}}}link")
        self.assertIsNotNone(link_elem)
        link_elem = cast(Element, link_elem)
        self.assertEqual(link_elem.get("href"), "../Styles/style.css")
        self.assertIsNone(link_elem.get(f"{{{xlink_ns}}}href"))
        self.assertEqual(link_elem.get("type"), "text/css")
        self.assertIsNone(link_elem.get(f"{{{epub_ns}}}type"))

        anchor_elem = parsed.find(f".//{{{xhtml_ns}}}a")
        self.assertIsNotNone(anchor_elem)
        anchor_elem = cast(Element, anchor_elem)
        self.assertEqual(anchor_elem.get("href"), "notes.xhtml#n1")
        self.assertIsNone(anchor_elem.get(f"{{{xlink_ns}}}href"))
        self.assertEqual(anchor_elem.get(f"{{{epub_ns}}}type"), "noteref")
        self.assertIsNone(anchor_elem.get("type"))

        image_elem = parsed.find(f".//{{{svg_ns}}}image")
        self.assertIsNotNone(image_elem)
        image_elem = cast(Element, image_elem)
        self.assertEqual(image_elem.get(f"{{{xlink_ns}}}href"), "../Images/map.jpg")
        self.assertIsNone(image_elem.get("href"))
        self.assertIn('xmlns:xlink="http://www.w3.org/1999/xlink"', result)
        self.assertIn('xlink:href="../Images/map.jpg"', result)

    def test_epub_type_does_not_prefix_plain_ol_type(self):
        """Regression test for issue #154 comment: epub:type must not turn <ol type="a"> into epub:type."""
        original_content = b"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head><link href="style.css" rel="stylesheet" type="text/css"/></head>
<body epub:type="bodymatter">
  <section epub:type="chapter">
    <ol type="a">
      <li>First item</li>
      <li>Second item</li>
    </ol>
  </section>
</body></html>"""

        node = XMLLikeNode(io.BytesIO(original_content))
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        parsed = fromstring(result)
        xhtml_ns = "http://www.w3.org/1999/xhtml"
        epub_ns = "http://www.idpf.org/2007/ops"

        ol_elem = parsed.find(f".//{{{xhtml_ns}}}ol")
        self.assertIsNotNone(ol_elem)
        ol_elem = cast(Element, ol_elem)
        self.assertEqual(ol_elem.get("type"), "a")
        self.assertIsNone(ol_elem.get(f"{{{epub_ns}}}type"))

        body_elem = parsed.find(f".//{{{xhtml_ns}}}body")
        self.assertIsNotNone(body_elem)
        body_elem = cast(Element, body_elem)
        self.assertEqual(body_elem.get(f"{{{epub_ns}}}type"), "bodymatter")
        self.assertIsNone(body_elem.get("type"))

        section_elem = parsed.find(f".//{{{xhtml_ns}}}section")
        self.assertIsNotNone(section_elem)
        section_elem = cast(Element, section_elem)
        self.assertEqual(section_elem.get(f"{{{epub_ns}}}type"), "chapter")
        self.assertIsNone(section_elem.get("type"))

        link_elem = parsed.find(f".//{{{xhtml_ns}}}link")
        self.assertIsNotNone(link_elem)
        link_elem = cast(Element, link_elem)
        self.assertEqual(link_elem.get("type"), "text/css")
        self.assertIsNone(link_elem.get(f"{{{epub_ns}}}type"))

    def test_same_element_preserves_prefixed_and_unprefixed_same_local_name(self):
        """An element with both prefixed and unprefixed attributes sharing a local name keeps all of them."""
        original_content = b"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml"
      xmlns:a="http://example.com/ns-a"
      xmlns:b="http://example.com/ns-b"
      xml:lang="en" lang="en">
<body>
  <div a:type="alpha" b:type="beta" type="plain">content</div>
</body></html>"""

        node = XMLLikeNode(io.BytesIO(original_content))
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        parsed = fromstring(result)
        xml_ns = "http://www.w3.org/XML/1998/namespace"
        xhtml_ns = "http://www.w3.org/1999/xhtml"
        ns_a = "http://example.com/ns-a"
        ns_b = "http://example.com/ns-b"

        self.assertEqual(parsed.get(f"{{{xml_ns}}}lang"), "en")
        self.assertEqual(parsed.get("lang"), "en")

        div_elem = parsed.find(f".//{{{xhtml_ns}}}div")
        self.assertIsNotNone(div_elem)
        div_elem = cast(Element, div_elem)
        self.assertEqual(div_elem.get(f"{{{ns_a}}}type"), "alpha")
        self.assertEqual(div_elem.get(f"{{{ns_b}}}type"), "beta")
        self.assertEqual(div_elem.get("type"), "plain")

    def test_reconstructed_element_preserves_attribute_namespaces_on_save(self):
        """Rebuilding an element via Element(elem.tag, elem.attrib) preserves per-attribute namespaces."""
        original_content = b"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<body>
  <p><a href="notes.xhtml#n1" epub:type="noteref">1</a></p>
  <ol type="a"><li>item</li></ol>
</body></html>"""

        node = XMLLikeNode(io.BytesIO(original_content))
        p_elem = cast(Element, node.element.find(".//p"))
        old_a = cast(Element, p_elem.find("a"))
        new_a = Element(old_a.tag, old_a.attrib)
        new_a.text = "translated"
        p_elem.remove(old_a)
        p_elem.append(new_a)

        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        parsed = fromstring(result)
        xhtml_ns = "http://www.w3.org/1999/xhtml"
        epub_ns = "http://www.idpf.org/2007/ops"

        a_elem = cast(Element, parsed.find(f".//{{{xhtml_ns}}}a"))
        self.assertEqual(a_elem.text, "translated")
        self.assertEqual(a_elem.get("href"), "notes.xhtml#n1")
        self.assertEqual(a_elem.get(f"{{{epub_ns}}}type"), "noteref")

        ol_elem = cast(Element, parsed.find(f".//{{{xhtml_ns}}}ol"))
        self.assertEqual(ol_elem.get("type"), "a")
        self.assertIsNone(ol_elem.get(f"{{{epub_ns}}}type"))

    def test_deduplicate_xml_id_after_append_block(self):
        """Regression test: retained xml:id attributes are deduplicated alongside plain id attributes."""
        original_content = b"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml">
<body>
  <p xml:id="intro">Hello</p>
  <p id="both" xml:id="both">Both</p>
  <p id="shared">First</p>
  <p xml:id="shared">Second</p>
</body></html>"""

        node = XMLLikeNode(io.BytesIO(original_content))
        body = cast(Element, node.element.find(".//body"))
        intro = body[0]
        intro_copy = Element(intro.tag, intro.attrib)
        intro_copy.text = "Bonjour"
        body.insert(1, intro_copy)

        both = body[2]
        both_copy = Element(both.tag, both.attrib)
        both_copy.text = "Tous les deux"
        body.insert(3, both_copy)

        deduplicate_ids_in_element(node.element)

        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        parsed = fromstring(result)
        xhtml_ns = "http://www.w3.org/1999/xhtml"
        xml_id_key = "{http://www.w3.org/XML/1998/namespace}id"
        paragraphs = parsed.findall(f".//{{{xhtml_ns}}}p")
        self.assertEqual(len(paragraphs), 6)

        self.assertEqual(paragraphs[0].get(xml_id_key), "intro")
        self.assertIsNone(paragraphs[0].get("id"))
        self.assertEqual(paragraphs[1].get(xml_id_key), "intro__translated")
        self.assertIsNone(paragraphs[1].get("id"))

        self.assertEqual(paragraphs[2].get("id"), "both")
        self.assertEqual(paragraphs[2].get(xml_id_key), "both")
        self.assertEqual(paragraphs[3].get("id"), "both__translated")
        self.assertEqual(paragraphs[3].get(xml_id_key), "both__translated")

        self.assertEqual(paragraphs[4].get("id"), "shared")
        self.assertEqual(paragraphs[5].get(xml_id_key), "shared__translated")

    def test_root_qualified_attribute_does_not_collide_with_plain_attribute(self):
        """Regression test: root-namespace attributes keep their prefix and do not collide with plain names."""
        original_content = b"""<?xml version="1.0" encoding="utf-8"?>
<package version="2.0" xmlns="http://www.idpf.org/2007/opf"
         xmlns:dc="http://purl.org/dc/elements/1.1/"
         xmlns:opf="http://www.idpf.org/2007/opf">
  <metadata>
    <dc:creator opf:role="aut" role="x">Author Name</dc:creator>
  </metadata>
</package>"""

        node = XMLLikeNode(io.BytesIO(original_content))
        output_file = io.BytesIO()
        node.save(output_file)
        result = output_file.getvalue().decode("utf-8")

        self.assertIn('xmlns="http://www.idpf.org/2007/opf"', result)
        self.assertIn('xmlns:opf="http://www.idpf.org/2007/opf"', result)

        parsed = fromstring(result)
        dc_ns = "http://purl.org/dc/elements/1.1/"
        opf_ns = "http://www.idpf.org/2007/opf"
        creator = cast(Element, parsed.find(f".//{{{dc_ns}}}creator"))
        self.assertEqual(creator.get(f"{{{opf_ns}}}role"), "aut")
        self.assertEqual(creator.get("role"), "x")


if __name__ == "__main__":
    unittest.main()
