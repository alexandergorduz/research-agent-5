import sys
from pathlib import Path

from fastmcp.resources import resource

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import OUTPUT_DIR




@resource("resource://output-dir")
def output_dir() -> str:
    """
    Get full path to the output directory and list its contents.
    """

    PROJECT_DIR = Path(__file__).parent.parent

    output_dir = PROJECT_DIR / OUTPUT_DIR

    if not output_dir.exists():

        return "Output directory not found."

    contents = "\n".join(f"- {item.name}" for item in output_dir.iterdir())

    return (
        f"Output directory: {output_dir.resolve()}\n"
        f"Contents:\n{contents}"
    )