import sys
import json
from pathlib import Path
from datetime import datetime

from fastmcp.resources import resource

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import CHUNKS_DIR




@resource("resource://knowledge-base-stats")
def knowledge_base_stats() -> str:
    """
    Get the statistics of the knowledge base.
    """

    PROJECT_DIR = Path(__file__).parent.parent

    chunks_path = PROJECT_DIR / CHUNKS_DIR / "chunks.json"

    if not chunks_path.exists():

        return (
            "Knowledge base stats:\n"
            "- documents_count: 0\n"
            "- updated_at: unknown (chunks.json not found)"
        )

    try:

        with open(chunks_path, "r", encoding="utf-8") as file:

            chunks = json.load(file)

    except Exception as e:

        return f"Knowledge base stats error: failed to read chunks.json ({e})"

    documents_count = len(chunks)

    updated_at = datetime.fromtimestamp(chunks_path.stat().st_mtime).isoformat(timespec="seconds")

    return (
        "Knowledge base stats:\n"
        f"- documents_count: {documents_count}\n"
        f"- updated_at: {updated_at}"
    )