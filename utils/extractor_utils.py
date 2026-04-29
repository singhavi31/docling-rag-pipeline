from docling.document_converter import DocumentConverter
from utils.file_utils import save_text_to_file
from utils.sitemap import get_sitemap_urls
import os
import re

converter = DocumentConverter()


def extract_pdf_to_markdown(pdf_url: str, output_path: str) -> str:
    """
    Convert a PDF to markdown and save it.
    """
    result = converter.convert(pdf_url)
    document = result.document
    markdown_output = document.export_to_markdown()

    save_text_to_file(markdown_output, output_path)
    return output_path


def _sanitize_filename(url: str) -> str:
    """
    Convert a URL into a safe filename.
    """
    filename = re.sub(r'[^a-zA-Z0-9_-]+', '_', url)
    return filename[:200]  # avoid extremely long filenames


def extract_website_to_docs(sitemap_url: str, output_dir: str):
    """
    Convert all pages from a sitemap into Docling documents
    AND save each page's markdown into output_dir.

    Returns:
        List[str]: Paths of saved markdown files.
    """
    urls = get_sitemap_urls(sitemap_url)
    conv_results_iter = converter.convert_all(urls)

    os.makedirs(output_dir, exist_ok=True)
    saved_files = []

    for url, result in zip(urls, conv_results_iter):
        if not result.document:
            continue

        document = result.document
        markdown_output = document.export_to_markdown()

        # Create a safe filename based on the URL
        filename = _sanitize_filename(url) + ".md"
        filepath = os.path.join(output_dir, filename)

        saved_path = save_text_to_file(markdown_output, filepath)
        saved_files.append(saved_path)

    return saved_files
