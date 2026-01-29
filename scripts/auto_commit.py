#!/usr/bin/env python3
"""Automated commit helper script.

This script analyzes staged changes and suggests a commit message.
Usage: python scripts/auto_commit.py [--commit]
"""

import subprocess
import sys
import re
from typing import Optional


def get_staged_diff() -> str:
    """Get the diff of staged changes."""
    result = subprocess.run(
        ["git", "diff", "--cached", "--stat"],
        capture_output=True,
        text=True
    )
    return result.stdout


def get_staged_files() -> list[str]:
    """Get list of staged files."""
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        capture_output=True,
        text=True
    )
    return [f for f in result.stdout.strip().split("\n") if f]


def analyze_changes(files: list[str]) -> str:
    """Analyze file changes to determine commit type."""
    types = []

    for f in files:
        if f.startswith("test") or "test_" in f:
            types.append("test")
        elif f.endswith(".md") or f.startswith("docs/"):
            types.append("docs")
        elif f.endswith(".json") or f.endswith(".yaml") or f.endswith(".toml"):
            types.append("chore")
        else:
            types.append("feat")

    if types:
        return max(set(types), key=types.count)
    return "chore"


def determine_scope(files: list[str]) -> Optional[str]:
    """Determine the scope based on file paths."""
    dirs = [f.split("/")[0] if "/" in f else None for f in files]
    dirs = [d for d in dirs if d]

    if dirs and len(set(dirs)) == 1:
        return dirs[0]
    return None


def generate_subject(files: list[str], commit_type: str) -> str:
    """Generate a commit subject line."""
    if len(files) == 1:
        filename = files[0].split("/")[-1]
        if commit_type == "test":
            return f"add tests for {filename.replace('test_', '').replace('.py', '')}"
        elif commit_type == "docs":
            return f"update {filename}"
        else:
            return f"update {filename}"
    else:
        return f"update {len(files)} files"


def generate_commit_message() -> str:
    """Generate a complete commit message."""
    files = get_staged_files()

    if not files:
        return "No staged changes found."

    commit_type = analyze_changes(files)
    scope = determine_scope(files)
    subject = generate_subject(files, commit_type)

    if scope:
        message = f"{commit_type}({scope}): {subject}"
    else:
        message = f"{commit_type}: {subject}"

    if len(files) > 1:
        message += "\n\nChanged files:\n"
        for f in files:
            message += f"- {f}\n"

    return message


def main():
    """Main entry point."""
    message = generate_commit_message()
    print("Suggested commit message:")
    print("-" * 40)
    print(message)
    print("-" * 40)

    if "--commit" in sys.argv:
        confirm = input("\nCommit with this message? [y/N]: ")
        if confirm.lower() == "y":
            subprocess.run(["git", "commit", "-m", message])
            print("Committed!")
    else:
        print("\nUse --commit flag to actually commit.")


if __name__ == "__main__":
    main()
