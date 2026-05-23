#!/usr/bin/env python3
"""
AI Code Translator — Translate code between programming languages using AI.
Supports: Python, JavaScript, TypeScript, Go, Rust, Java, C++
"""

import os
import sys
import json
import argparse
import requests
from pathlib import Path


SUPPORTED_LANGUAGES = {
    "python": {"ext": ".py", "name": "Python"},
    "javascript": {"ext": ".js", "name": "JavaScript"},
    "typescript": {"ext": ".ts", "name": "TypeScript"},
    "go": {"ext": ".go", "name": "Go"},
    "rust": {"ext": ".rs", "name": "Rust"},
    "java": {"ext": ".java", "name": "Java"},
    "cpp": {"ext": ".cpp", "name": "C++"},
}

ALIASES = {"py": "python", "js": "javascript", "ts": "typescript", "rs": "rust"}


def get_api_config():
    """Load API configuration from environment."""
    api_url = os.environ.get("AI_API_URL")
    api_key = os.environ.get("AI_API_KEY")
    model = os.environ.get("AI_MODEL", "gpt-4o-mini")
    if not api_url or not api_key:
        sys.exit("Set AI_API_URL and AI_API_KEY environment variables.")
    return api_url, api_key, model


def detect_language(filepath):
    """Auto-detect source language from file extension."""
    ext = Path(filepath).suffix.lower()
    for lang, info in SUPPORTED_LANGUAGES.items():
        if info["ext"] == ext:
            return lang
    return None


def translate_code(source_code, source_lang, target_lang, api_url, api_key, model):
    """Translate code using AI API."""
    source_name = SUPPORTED_LANGUAGES[source_lang]["name"]
    target_name = SUPPORTED_LANGUAGES[target_lang]["name"]

    prompt = f"""Translate the following {source_name} code to {target_name}.

Requirements:
- Maintain the same functionality and logic
- Use idiomatic patterns for the target language
- Preserve comments (translated to English if needed)
- Include necessary imports/dependencies
- Handle error cases appropriately for the target language
- Do NOT include any explanation, only output the translated code

Source ({source_name}):
```
{source_code}
```

Translated ({target_name}):"""

    resp = requests.post(
        f"{api_url}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": "You are an expert code translator. Output only code, no explanations."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 4096,
        },
        timeout=60,
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]

    # Strip markdown code blocks if present
    if content.startswith("```"):
        lines = content.split("\n")
        lines = lines[1:]  # Remove first ```lang
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        content = "\n".join(lines)

    return content


def batch_translate(input_dir, output_dir, source_lang, target_lang, api_url, api_key, model):
    """Translate all files in a directory."""
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    source_ext = SUPPORTED_LANGUAGES[source_lang]["ext"]
    target_ext = SUPPORTED_LANGUAGES[target_lang]["ext"]

    files = list(input_path.glob(f"*{source_ext}"))
    if not files:
        print(f"No {source_ext} files found in {input_dir}")
        return

    print(f"\nTranslating {len(files)} files: {source_lang} → {target_lang}\n")

    results = {"success": 0, "failed": 0, "files": []}

    for i, filepath in enumerate(files, 1):
        print(f"[{i}/{len(files)}] {filepath.name}", end=" → ")
        try:
            source_code = filepath.read_text(encoding="utf-8")
            translated = translate_code(source_code, source_lang, target_lang, api_url, api_key, model)

            out_name = filepath.stem + target_ext
            out_file = output_path / out_name
            out_file.write_text(translated, encoding="utf-8")

            print(f"✅ {out_name}")
            results["success"] += 1
            results["files"].append({"source": str(filepath), "output": str(out_file), "status": "success"})
        except Exception as e:
            print(f"❌ {e}")
            results["failed"] += 1
            results["files"].append({"source": str(filepath), "status": "failed", "error": str(e)})

    print(f"\nResults: {results['success']} success, {results['failed']} failed")
    return results


def main():
    parser = argparse.ArgumentParser(description="AI Code Translator")
    parser.add_argument("input", help="Source file or directory")
    parser.add_argument("-t", "--target", required=True, help="Target language (python/javascript/go/rust/java/cpp)")
    parser.add_argument("-s", "--source", help="Source language (auto-detect if not specified)")
    parser.add_argument("-o", "--output", help="Output file or directory")
    parser.add_argument("--batch", action="store_true", help="Translate entire directory")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be translated")
    args = parser.parse_args()

    # Resolve aliases
    target_lang = ALIASES.get(args.target, args.target)
    if target_lang not in SUPPORTED_LANGUAGES:
        sys.exit(f"Unsupported target language: {args.target}\nSupported: {', '.join(SUPPORTED_LANGUAGES.keys())}")

    api_url, api_key, model = get_api_config()

    if args.batch:
        source_lang = ALIASES.get(args.source, args.source) if args.source else None
        if not source_lang:
            sys.exit("--source required for batch mode")
        output_dir = args.output or f"translated_{target_lang}"
        if args.dry_run:
            source_ext = SUPPORTED_LANGUAGES[source_lang]["ext"]
            files = list(Path(args.input).glob(f"*{source_ext}"))
            print(f"Would translate {len(files)} files from {source_lang} to {target_lang}")
            for f in files:
                print(f"  {f.name}")
        else:
            batch_translate(args.input, output_dir, source_lang, target_lang, api_url, api_key, model)
    else:
        # Single file
        source_code = Path(args.input).read_text(encoding="utf-8")
        source_lang = ALIASES.get(args.source, args.source) if args.source else detect_language(args.input)
        if not source_lang:
            sys.exit("Cannot detect source language. Use --source to specify.")

        if args.dry_run:
            print(f"Would translate {args.input} from {source_lang} to {target_lang}")
            return

        print(f"Translating: {source_lang} → {target_lang}")
        translated = translate_code(source_code, source_lang, target_lang, api_url, api_key, model)

        if args.output:
            Path(args.output).write_text(translated, encoding="utf-8")
            print(f"Saved: {args.output}")
        else:
            print(f"\n{'='*60}\n{translated}\n{'='*60}")


if __name__ == "__main__":
    main()
