from xml.etree.ElementTree import Element

from .const import ID_KEY
from .xml import iter_with_stack

_SUFFIX = "__translated"
_XML_ID_KEY = "{http://www.w3.org/XML/1998/namespace}id"
_ID_ATTR_KEYS = (ID_KEY, _XML_ID_KEY)


def deduplicate_ids_in_element(element: Element) -> Element:
    seen_ids: set[str] = set()
    original_id_count: dict[str, int] = {}

    for _, sub_element in iter_with_stack(element):
        present_keys = [key for key in _ID_ATTR_KEYS if key in sub_element.attrib]
        if not present_keys:
            continue

        # Keep matching id and xml:id values aligned on the same element.
        per_element_mapping: dict[str, str] = {}
        for attr_key in present_keys:
            original_id = sub_element.attrib[attr_key]
            if original_id in per_element_mapping:
                sub_element.attrib[attr_key] = per_element_mapping[original_id]
                continue

            if original_id not in seen_ids:
                seen_ids.add(original_id)
                original_id_count[original_id] = 1
                per_element_mapping[original_id] = original_id
            else:
                original_id_count[original_id] = original_id_count.get(original_id, 1) + 1
                occurrence = original_id_count[original_id]

                if occurrence == 2:
                    new_id = f"{original_id}{_SUFFIX}"
                else:
                    new_id = f"{original_id}{_SUFFIX}_{occurrence - 1}"

                counter = occurrence - 1
                while new_id in seen_ids:
                    counter += 1
                    new_id = f"{original_id}{_SUFFIX}_{counter}"

                sub_element.attrib[attr_key] = new_id
                seen_ids.add(new_id)
                per_element_mapping[original_id] = new_id

    return element
