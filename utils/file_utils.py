import os

def save_text_to_file(text: str, filepath: str) -> str:
    """
    Save a text string (markdown, json, plain text) to a file.

    Args:
        text (str): The content to write.
        filepath (str): Full path to the output file.

    Returns:
        str: Absolute path of the saved file.
    """
    # Ensure parent directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(text)

    return os.path.abspath(filepath)