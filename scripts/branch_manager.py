#!/usr/bin/env python3
"""Branch management helper.

Commands:
  new <name>     - Create and switch to new branch
  done           - Merge current branch to main and delete
  status         - Show branch status vs main
  clean          - Delete merged local branches
  list           - List all branches
"""

import subprocess
import sys


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    """Run a command."""
    return subprocess.run(cmd, capture_output=True, text=True)


def get_current_branch() -> str:
    """Get current branch name."""
    result = run(["git", "branch", "--show-current"])
    return result.stdout.strip()


def new_branch(name: str):
    """Create and switch to new branch."""
    run(["git", "checkout", "main"])
    run(["git", "pull", "origin", "main"])

    result = run(["git", "checkout", "-b", name])
    if result.returncode == 0:
        print(f"Created and switched to branch: {name}")
    else:
        print(f"Error: {result.stderr}")


def branch_done():
    """Merge current branch to main and delete."""
    branch = get_current_branch()

    if branch == "main":
        print("Already on main branch.")
        return

    run(["git", "checkout", "main"])
    result = run(["git", "merge", "--no-ff", branch])

    if result.returncode == 0:
        run(["git", "branch", "-d", branch])
        print(f"Merged and deleted branch: {branch}")
    else:
        print(f"Merge failed: {result.stderr}")
        print(f"Switching back to {branch}")
        run(["git", "checkout", branch])


def branch_status():
    """Show branch status compared to main."""
    branch = get_current_branch()

    result = run(["git", "rev-list", "--left-right", "--count", f"main...{branch}"])
    parts = result.stdout.strip().split()
    if len(parts) == 2:
        behind, ahead = parts
    else:
        behind, ahead = "?", "?"

    print(f"Branch: {branch}")
    print(f"  {ahead} commits ahead of main")
    print(f"  {behind} commits behind main")

    result = run(["git", "diff", "--name-only", "main"])
    files = [f for f in result.stdout.strip().split("\n") if f]
    print(f"  {len(files)} files changed")


def clean_branches():
    """Delete merged local branches."""
    result = run(["git", "branch", "--merged", "main"])
    branches = [b.strip() for b in result.stdout.split("\n") if b.strip()]
    branches = [b for b in branches if b not in ["main", "master"] and not b.startswith("*")]

    if not branches:
        print("No merged branches to clean.")
        return

    print(f"Deleting {len(branches)} merged branches:")
    for branch in branches:
        run(["git", "branch", "-d", branch])
        print(f"  Deleted: {branch}")


def list_branches():
    """List all branches."""
    current = get_current_branch()
    result = run(["git", "branch", "-a"])

    print("Branches:")
    for line in result.stdout.strip().split("\n"):
        branch = line.strip()
        if branch.startswith("*"):
            print(f"  {branch} (current)")
        else:
            print(f"  {branch}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return

    command = sys.argv[1]

    if command == "new" and len(sys.argv) > 2:
        new_branch(sys.argv[2])
    elif command == "done":
        branch_done()
    elif command == "status":
        branch_status()
    elif command == "clean":
        clean_branches()
    elif command == "list":
        list_branches()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
