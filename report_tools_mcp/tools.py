import sys
from pathlib import Path

from fastmcp.tools import tool

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import OUTPUT_DIR
from schemas import WriteReportSchema




@tool
def write_report(args: WriteReportSchema) -> str:
    """
    Save a research report as a Markdown file on disk.

    Always use this tool to save a research report as a Markdown file on disk.
    """

    filename = args.filename
    content = args.content

    print(f"\n📝 [write_report] filename: {filename}")
    print(f"➡️ [write_report] content preview:\n{content[:500]}")

    if len(content) > 500:
        print("... [truncated]")

    print()

    PROJECT_DIR = Path(__file__).parent.parent

    output_dir = PROJECT_DIR / OUTPUT_DIR

    output_dir.mkdir(parents=True, exist_ok=True)

    filepath = output_dir / filename

    with open(filepath, "w", encoding="utf-8") as file:
        file.write(content)

    resolved_path = str(filepath.resolve())

    print(f"✅ [write_report] saved to: {resolved_path}")

    return resolved_path