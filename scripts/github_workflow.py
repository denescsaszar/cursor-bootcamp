#!/usr/bin/env python3
"""GitHub workflow helper scripts.

Commands:
  init     - Initialize a new GitHub repo
  push     - Push to remote with proper setup
  pr       - Create a pull request
  sync     - Sync with upstream (for forks)
"""

import subprocess
import sys
import os


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    """Run a command and return result."""
    print(f"Running: {' '.join(cmd)}")
    return subprocess.run(cmd, capture_output=True, text=True)


def init_repo(name: str, private: bool = False):
    """Initialize a new GitHub repository."""
    if not os.path.exists(".git"):
        run(["git", "init"])

    result = subprocess.run(["which", "gh"], capture_output=True)
    if result.returncode != 0:
        print("GitHub CLI (gh) not found. Install from https://cli.github.com/")
        print("\nManual steps:")
        print(f"1. Create repo on GitHub: {name}")
        print(f"2. git remote add origin git@github.com:USERNAME/{name}.git")
        print("3. git push -u origin main")
        return

    visibility = "--private" if private else "--public"
    result = run(["gh", "repo", "create", name, visibility, "--source=.", "--push"])

    if result.returncode == 0:
        print(f"\nRepository created and pushed!")
        print(result.stdout)
    else:
        print(f"Error: {result.stderr}")


def push_changes(branch: str = None):
    """Push changes to remote."""
    if not branch:
        result = run(["git", "branch", "--show-current"])
        branch = result.stdout.strip()

    result = run(["git", "remote", "get-url", "origin"])
    if result.returncode != 0:
        print("No remote 'origin' found. Use 'init' command first.")
        return

    result = run(["git", "push", "-u", "origin", branch])
    if result.returncode == 0:
        print(f"Pushed to origin/{branch}")
    else:
        print(f"Push output: {result.stderr}")


def create_pr(title: str = None, body: str = None):
    """Create a pull request."""
    result = subprocess.run(["which", "gh"], capture_output=True)
    if result.returncode != 0:
        print("GitHub CLI (gh) required for PR creation.")
        return

    cmd = ["gh", "pr", "create"]
    if title:
        cmd.extend(["--title", title])
    if body:
        cmd.extend(["--body", body])

    if not title:
        subprocess.run(["gh", "pr", "create"])
    else:
        result = run(cmd)
        print(result.stdout or result.stderr)


def sync_fork():
    """Sync fork with upstream."""
    result = run(["git", "remote", "get-url", "upstream"])
    if result.returncode != 0:
        print("No 'upstream' remote found.")
        print("Add with: git remote add upstream <original-repo-url>")
        return

    run(["git", "fetch", "upstream"])
    run(["git", "checkout", "main"])
    run(["git", "merge", "upstream/main"])
    print("Synced with upstream!")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print(__doc__)
        return

    command = sys.argv[1]

    if command == "init":
        name = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(os.getcwd())
        private = "--private" in sys.argv
        init_repo(name, private)

    elif command == "push":
        branch = sys.argv[2] if len(sys.argv) > 2 else None
        push_changes(branch)

    elif command == "pr":
        title = sys.argv[2] if len(sys.argv) > 2 else None
        create_pr(title)

    elif command == "sync":
        sync_fork()

    else:
        print(f"Unknown command: {command}")
        print(__doc__)


if __name__ == "__main__":
    main()
