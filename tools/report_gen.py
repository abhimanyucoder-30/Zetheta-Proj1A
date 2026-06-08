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
            lines.extend([f"- {item}" for item in content])
        else:
            lines.append(str(content))
        lines.append("")
    if sources:
        lines.extend(["## Source Register", ""])
        for source in sources:
            lines.append(f"- {source}")
    return {"report_markdown": "\n".join(lines).strip() + "\n", "template": template, "source_count": len(sources or []), "confidence": 0.76}
