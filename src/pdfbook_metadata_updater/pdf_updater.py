"""PDF metadata updater.

Uses PyMuPDF (fitz) to write the validated metadata directly into the PDF file.
No AI agents are involved in this step.
"""
import fitz
import os
from pathlib import Path
from shutil import copy2
from typing import Any


def update_pdf_metadata(pdf_path: Path, new_metadata: dict[str, Any]) -> None:
    """
    Updates the metadata for a specified PDF file, creating a backup before modification.

    :param pdf_path: The path to the PDF file whose metadata is to be updated.
    :param new_metadata: A dictionary containing the metadata to be applied to the PDF.
    :return: None
    """
    namefile = pdf_path.name
    name, ext = namefile.rsplit(".", 1)
    new_file_path = pdf_path.parent / f"{name}-backup.{ext}"
    copy2(pdf_path, new_file_path)

    pdf = fitz.open(new_file_path)
    try:
        pdf.set_metadata(_update_metadata(pdf.metadata, new_metadata))
        pdf.set_xml_metadata(_generate_xml_metadata(new_metadata))
        pdf.save(pdf_path)
    except Exception as e:
        os.remove(new_file_path)
        print(f"An error occurred while updating the metadata of {pdf_path}: {e}")
    finally:
        pdf.close()


def _update_metadata(metadata: dict, new_metadata: dict) -> dict:
    """
    Updates the provided metadata dictionary with information from a new metadata dictionary.

    :param metadata: The original metadata dictionary to be updated.
    :param new_metadata: A dictionary containing new metadata fields to merge into the original dictionary.
    :return: The updated metadata dictionary.
    """
    metadata["title"] = new_metadata.get("title", "")
    if "authors" in new_metadata and new_metadata["authors"]:
        metadata["author"] = ", ".join(new_metadata["authors"])
    if new_metadata.get("publication_date"):
        metadata["creationDate"] = new_metadata["publication_date"]
    if new_metadata.get("isbn"):
        metadata["keywords"] = str(new_metadata["isbn"])
    if new_metadata.get("subject"):
        metadata["subject"] = new_metadata["subject"]

    return metadata


def _generate_xml_metadata(new_metadata: dict) -> str:
    """
    Generates an XML string containing XMP metadata based on the provided dictionary.

    :param new_metadata: A dictionary containing metadata fields such as title, authors, language, publisher, publication_date, and isbn.
    :type new_metadata: dict
    :return: A string containing the generated XML metadata in RDF format.
    :rtype: str
    """
    def _xml_escape(text: str) -> str:
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("'", "&apos;")
                .replace('"', "&quot;"))

    title = new_metadata.get('title', '')
    authors_str = ", ".join(new_metadata['authors']) if new_metadata.get('authors') else ''
    language = new_metadata.get('language', '')
    publisher = new_metadata.get('publisher', '')
    pub_date = new_metadata.get('publication_date', '')
    isbn = str(new_metadata.get('isbn', ''))

    parts = [
        "<?xpacket begin='\xef\xbb\xbf' id='W5M0MpCehiHzreSzNTczkc9d'?>",
        "<x:xmpmeta xmlns:x='adobe:ns:meta/' x:xmptk='XMP Core 5.1.2'>",
        "<rdf:RDF xmlns:rdf='http://www.w3.org/1999/02/22-rdf-syntax-ns#'>",
        "",
        # --- Dublin Core ---
        " <rdf:Description rdf:about=''",
        "  xmlns:dc='http://purl.org/dc/elements/1.1/'>",
    ]

    if title:
        parts.append("  <dc:title>")
        parts.append("   <rdf:Alt>")
        parts.append(f"    <rdf:li xml:lang='x-default'>{_xml_escape(title)}</rdf:li>")
        parts.append("   </rdf:Alt>")
        parts.append("  </dc:title>")

    if authors_str:
        parts.append("  <dc:creator>")
        parts.append("   <rdf:Seq>")
        parts.append(f"    <rdf:li>{_xml_escape(authors_str)}</rdf:li>")
        parts.append("   </rdf:Seq>")
        parts.append("  </dc:creator>")

    if language:
        parts.append("  <dc:language>")
        parts.append("   <rdf:Bag>")
        parts.append(f"    <rdf:li>{_xml_escape(language)}</rdf:li>")
        parts.append("   </rdf:Bag>")
        parts.append("  </dc:language>")

    if publisher:
        parts.append("  <dc:publisher>")
        parts.append("   <rdf:Bag>")
        parts.append(f"    <rdf:li>{_xml_escape(publisher)}</rdf:li>")
        parts.append("   </rdf:Bag>")
        parts.append("  </dc:publisher>")

    if pub_date:
        parts.append("  <dc:date>")
        parts.append("   <rdf:Seq>")
        parts.append(f"    <rdf:li>{_xml_escape(pub_date)}</rdf:li>")
        parts.append("   </rdf:Seq>")
        parts.append("  </dc:date>")

    parts.append(" </rdf:Description>")
    parts.append("")

    # --- PDF standard ---
    if authors_str:
        parts.append(" <rdf:Description rdf:about=''")
        parts.append("  xmlns:pdf='http://ns.adobe.com/pdf/1.3/'>")
        parts.append(f"  <pdf:Author>{_xml_escape(authors_str)}</pdf:Author>")
        parts.append(" </rdf:Description>")
        parts.append("")

    # --- Calibre ---
    parts.append(" <rdf:Description rdf:about=''")
    parts.append("  xmlns:calibre='http://calibre.kovidgoyal.net/2009/metadata'>")

    if title:
        parts.append(f"  <calibre:series>{_xml_escape(title)}</calibre:series>")
        parts.append("  <calibre:series_index>1.0</calibre:series_index>")
        parts.append(f"  <calibre:title_sort>{_xml_escape(title)}</calibre:title_sort>")

    if authors_str:
        parts.append(f"  <calibre:author_sort>{_xml_escape(authors_str)}</calibre:author_sort>")

    if isbn:
        parts.append(f"  <calibre:isbn>{_xml_escape(isbn)}</calibre:isbn>")

    parts.append(" </rdf:Description>")
    parts.append("")
    parts.append("</rdf:RDF>")
    parts.append("</x:xmpmeta>")
    parts.append("<?xpacket end='w'?>")

    return "\n".join(parts)
