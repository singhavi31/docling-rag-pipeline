from utils.extractor_utils import extract_pdf_to_markdown, extract_website_to_docs

# --------------------------------------------------------------
# Extract PDF → Markdown
# --------------------------------------------------------------
pdf_saved_path = extract_pdf_to_markdown(
    pdf_url="https://arxiv.org/pdf/2408.09869",
    output_path="markdown/docling.md"
)

# print(f"PDF markdown saved to: {pdf_saved_path}")

# --------------------------------------------------------------
# Extract Website → Markdown Files
# --------------------------------------------------------------
# saved_files = extract_website_to_docs(
#     sitemap_url="https://github.com/docling-project/docling",
#     output_dir="markdown/website_docs"
# )

# print(f"Saved {len(saved_files)} website markdown files")
# for path in saved_files:
#     print(" →", path)
