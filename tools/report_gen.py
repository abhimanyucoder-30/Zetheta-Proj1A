"""Markdown report generator."""

from __future__ import annotations


def report_generator(template: str, sections: dict, sources: list | None = None) -> dict:
    lines = [f"# {sections.get('title', template.replace('_', ' ').title())}", ""]
    for name, content in sections.items():
        if name == "title":
            continue
        heading = name.replace("_", " ").title()
        lines.extend([f"## {heading}", ""])
        if isinstance(content, list):
            if content and all(isinstance(item, dict) for item in content):
                lines.extend(_markdown_table(content))
            else:
                lines.extend([f"- {item}" for item in content])
        else:
            lines.append(str(content))
        lines.append("")
    if sources:
        lines.extend(["## Source Register", ""])
        for source in sources:
            lines.append(f"- {source}")
    return {"report_markdown": "\n".join(lines).strip() + "\n", "template": template, "source_count": len(sources or []), "confidence": 0.76}


def _markdown_table(rows: list[dict]) -> list[str]:
    headers = []
    for row in rows:
        for key in row:
            if key not in headers:
                headers.append(key)
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(header, "")) for header in headers) + " |")
    return lines
