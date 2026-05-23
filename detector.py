#!/usr/bin/env python3
"""
Language detection utilities for AI Code Translator.
"""

import re
from pathlib import Path


LANGUAGE_PATTERNS = {
    "python": {
        "keywords": ["def ", "import ", "from ", "class ", "if __name__", "print(", "self.", "elif "],
        "patterns": [r"^\s*def \w+\(", r"^\s*class \w+", r"^import \w+", r"^from \w+ import"],
    },
    "javascript": {
        "keywords": ["const ", "let ", "var ", "function ", "=> ", "require(", "module.exports", "async "],
        "patterns": [r"^\s*const \w+", r"^\s*function \w+", r"console\.log\("],
    },
    "typescript": {
        "keywords": ["interface ", ": string", ": number", ": boolean", "export ", "import {", "type "],
        "patterns": [r":\s*(string|number|boolean|any)\b", r"^\s*interface \w+", r"^\s*type \w+\s*="],
    },
    "go": {
        "keywords": ["func ", "package ", "import (", "fmt.", "err != nil", ":= ", "go func"],
        "patterns": [r"^package \w+", r"^func \w+\(", r":=\s"],
    },
    "rust": {
        "keywords": ["fn ", "let mut ", "impl ", "pub ", "use ", "match ", "Option<", "Result<"],
        "patterns": [r"^\s*fn \w+\(", r"^\s*let mut \w+", r"^\s*impl \w+"],
    },
    "java": {
        "keywords": ["public class", "private ", "protected ", "System.out", "void ", "String[]", "@Override"],
        "patterns": [r"^\s*public class \w+", r"^\s*public static void main"],
    },
    "cpp": {
        "keywords": ["#include", "std::", "cout", "cin", "nullptr", "template<", "namespace "],
        "patterns": [r"^#include\s*[<\"]", r"std::\w+", r"^\s*template\s*<"],
    },
}


def detect_from_content(content):
    """Detect language from code content using heuristics."""
    scores = {}

    for lang, rules in LANGUAGE_PATTERNS.items():
        score = 0
        for keyword in rules["keywords"]:
            score += content.count(keyword) * 2
        for pattern in rules["patterns"]:
            score += len(re.findall(pattern, content, re.MULTILINE)) * 5
        scores[lang] = score

    if not scores or max(scores.values()) == 0:
        return None

    return max(scores, key=scores.get)


def detect_from_file(filepath):
    """Detect language from file extension and content."""
    ext_map = {
        ".py": "python", ".js": "javascript", ".ts": "typescript",
        ".go": "go", ".rs": "rust", ".java": "java",
        ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp", ".h": "cpp",
    }

    ext = Path(filepath).suffix.lower()
    if ext in ext_map:
        return ext_map[ext]

    # Fallback to content detection
    try:
        content = Path(filepath).read_text(encoding="utf-8", errors="replace")
        return detect_from_content(content)
    except:
        return None


def get_language_info(lang):
    """Get language metadata."""
    info = {
        "python": {"name": "Python", "ext": ".py", "comment": "#", "package_file": "requirements.txt"},
        "javascript": {"name": "JavaScript", "ext": ".js", "comment": "//", "package_file": "package.json"},
        "typescript": {"name": "TypeScript", "ext": ".ts", "comment": "//", "package_file": "package.json"},
        "go": {"name": "Go", "ext": ".go", "comment": "//", "package_file": "go.mod"},
        "rust": {"name": "Rust", "ext": ".rs", "comment": "//", "package_file": "Cargo.toml"},
        "java": {"name": "Java", "ext": ".java", "comment": "//", "package_file": "pom.xml"},
        "cpp": {"name": "C++", "ext": ".cpp", "comment": "//", "package_file": "CMakeLists.txt"},
    }
    return info.get(lang)
