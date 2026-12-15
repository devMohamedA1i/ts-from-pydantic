"""TypeScript interface generation from Python (Pydantic-style) classes."""

from __future__ import annotations

import ast


def _ts_type(annotation, known):
    if annotation is None:
        return "unknown"
    if isinstance(annotation, ast.Subscript):
        if isinstance(annotation.value, ast.Name) and annotation.value.id == "Literal":
            return _ts_type(annotation.slice, known)
        base = _ts_type(annotation.value, known)
        inner = _ts_type(annotation.slice, known)
        if base == "Optional":
            return f"{inner} | null"
        if base == "list":
            return f"{inner}[]"
        if base == "set":
            return f"{inner}[]"
        if base == "dict":
            return "Record<string, unknown>"
        return f"{base}<{inner}>"
    if isinstance(annotation, ast.Name):
        name = annotation.id
        mapping = {
            "str": "string",
            "int": "number",
            "float": "number",
            "bool": "boolean",
            "Any": "unknown",
            "datetime": "string",
            "date": "string",
            "Decimal": "number",
        }
        if name in mapping:
            return mapping[name]
        if name in known:
            return name
        return "unknown" if name == "Any" else name
    if isinstance(annotation, ast.Constant):
        if isinstance(annotation.value, str):
            return f'"{annotation.value}"'
        return "unknown"
    if isinstance(annotation, ast.Tuple):
        parts = [_ts_type(elt, known) for elt in annotation.elts]
        return " | ".join(parts)
    return "unknown"


def _is_optional(annotation):
    return (
        isinstance(annotation, ast.Subscript)
        and isinstance(annotation.value, ast.Name)
        and annotation.value.id == "Optional"
    )


def _literal_value(annotation):
    if isinstance(annotation, ast.Constant) and isinstance(annotation.value, str):
        return annotation.value
    if (
        isinstance(annotation, ast.Subscript)
        and isinstance(annotation.value, ast.Name)
        and annotation.value.id == "Literal"
        and isinstance(annotation.slice, ast.Constant)
    ):
        return str(annotation.slice.value)
    return None


def parse_models(source):
    tree = ast.parse(source)
    classes = []
    known = {n.name for n in tree.body if isinstance(n, ast.ClassDef)}
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        fields = []
        for stmt in node.body:
            if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                fields.append(
                    {
                        "name": stmt.target.id,
                        "annotation": stmt.annotation,
                        "optional": _is_optional(stmt.annotation),
                        "literal": _literal_value(stmt.annotation),
                        "has_default": stmt.value is not None,
                    }
                )
        classes.append({"name": node.name, "fields": fields})
    return classes, known


def generate_typescript(source):
    classes, known = parse_models(source)
    lines = []
    discriminated = {}
    for cls in classes:
        for field in cls["fields"]:
            if field["literal"] is not None:
                discriminated.setdefault(field["name"], []).append(cls["name"])
    for cls in classes:
        lines.append(f"export interface {cls['name']} {{")
        for field in cls["fields"]:
            ts_type = _ts_type(field["annotation"], known)
            marker = "?" if field["optional"] or field["has_default"] else ""
            lines.append(f"  {field['name']}{marker}: {ts_type};")
        lines.append("}")
        lines.append("")
    for field_name, class_names in discriminated.items():
        if len(set(class_names)) > 1:
            union = " | ".join(sorted(set(class_names)))
            pascal = "".join(p[:1].upper() + p[1:] for p in field_name.split("_"))
            lines.append(f"export type {pascal}Event = {union};")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def generate_from_file(path):
    with open(path, encoding="utf-8") as handle:
        return generate_typescript(handle.read())
