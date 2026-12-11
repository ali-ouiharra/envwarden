#!/usr/bin/env python3
"""
EnvWarden - Synchronise automatiquement ton .env.example et bloque les fuites de secrets.
Zéro dépendance externe. Python 3.8+
"""

import ast
import os
import re
import sys
from pathlib import Path
from typing import Set, List, Tuple

SECRET_PATTERNS = [
    (r"sk-ant-[a-zA-Z0-9\-_]{20,}", "Clé API Anthropic (Claude)"),
    (r"sk-[a-zA-Z0-9]{20,}", "Clé API OpenAI / Stripe"),
    (r"hf_[a-zA-Z0-9]{30,}", "Token Hugging Face"),
    (r"ghp_[a-zA-Z0-9]{36}", "Token GitHub Personal Access"),
    (r"AKIA[0-9A-Z]{16}", "Clé AWS Access Key"),
    (r"xox[baprs]-[0-9a-zA-Z]{10,48}", "Token Slack"),
    (r"AIza[0-9A-Za-z\-_]{35}", "Clé API Google / Gemini"),
]

IGNORE_DIRS = {".git", ".venv", "venv", "env", "__pycache__", "node_modules", "dist", "build"}


class EnvVisitor(ast.NodeVisitor):
    """Parcourt l'AST Python pour trouver os.getenv(), os.environ.get() et os.environ[...]"""

    def __init__(self):
        self.env_vars: Set[str] = set()

    def _is_os_environ(self, node: ast.AST) -> bool:
        return (
            isinstance(node, ast.Attribute)
            and node.attr == "environ"
            and isinstance(node.value, ast.Name)
            and node.value.id == "os"
        )

    def visit_Call(self, node: ast.Call):
        if isinstance(node.func, ast.Attribute) and node.args:
            first_arg = node.args[0]
            if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, str):
                if (
                    node.func.attr == "getenv"
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "os"
                ):
                    self.env_vars.add(first_arg.value)
                elif node.func.attr == "get" and self._is_os_environ(node.func.value):
                    self.env_vars.add(first_arg.value)
        self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript):
        if self._is_os_environ(node.value):
            if isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                self.env_vars.add(node.slice.value)
        self.generic_visit(node)


def scan_project(root_dir: Path) -> Tuple[Set[str], List[str]]:
    found_vars: Set[str] = set()
    security_warnings: List[str] = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

        for filename in filenames:
            if not filename.endswith(".py") or filename == "cli.py":
                continue

            filepath = Path(dirpath) / filename
            try:
                content = filepath.read_text(encoding="utf-8")
            except Exception:
                continue

            try:
                tree = ast.parse(content, filename=str(filepath))
                visitor = EnvVisitor()
                visitor.visit(tree)
                found_vars.update(visitor.env_vars)
            except SyntaxError:
                pass

            for line_num, line in enumerate(content.splitlines(), 1):
                for pattern, secret_type in SECRET_PATTERNS:
                    if re.search(pattern, line):
                        rel_path = filepath.relative_to(root_dir)
                        security_warnings.append(f"[ALERTE] {secret_type} détecté dans {rel_path}:{line_num}")

    return found_vars, security_warnings


def parse_env_file(env_path: Path) -> Set[str]:
    if not env_path.exists():
        return set()
    vars_in_file = set()
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key = line.split("=", 1)[0].strip()
            vars_in_file.add(key)
    return vars_in_file


def main():
    root = Path.cwd()
    example_file = root / ".env.example"

    print("🛡️  EnvWarden : Scan du projet en cours...")
    code_vars, warnings = scan_project(root)
    existing_example_vars = parse_env_file(example_file)

    missing_vars = sorted(code_vars - existing_example_vars)

    if warnings:
        print("\n🚨 PROBLÈMES DE SÉCURITÉ DÉTECTÉS :")
        for w in warnings:
            print(f"  {w}")
    else:
        print("✅ Aucun secret exposé en dur détecté.")

    if missing_vars:
        print(f"\n📝 {len(missing_vars)} variable(s) manquante(s) dans .env.example :")
        needs_newline = example_file.exists() and example_file.stat().st_size > 0
        with open(example_file, "a", encoding="utf-8") as f:
            if needs_newline:
                f.write("\n")
            f.write("# Ajouté automatiquement par EnvWarden\n")
            for var in missing_vars:
                print(f"  + {var}")
                f.write(f"{var}=\n")
        print(f"✨ {example_file.name} a été mis à jour !")
    else:
        print("\n👍 Ton .env.example est déjà parfaitement à jour.")

    if warnings:
        sys.exit(1)


if __name__ == "__main__":
    main()
