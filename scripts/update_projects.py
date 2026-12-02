from pathlib import Path
#!/usr/bin/env python3
"""Refresh the public repository section in the profile README."""
import json
import os
import urllib.request
from datetime import datetime

USERNAME = "akonghaba"
README = "README.md"
START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"


def github_repos():
    url = f"https://api.github.com/users/{USERNAME}/repos?type=owner&sort=updated&per_page=100"
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "akonghaba-profile-readme",
    })
    token = os.getenv("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def clean(value):
    return (value or "").replace("\r", " ").replace("\n", " ").strip()


def render(repos):
    projects = [
        repo for repo in repos
        if repo.get("name") != USERNAME
        and not repo.get("fork", False)
        and not repo.get("archived", False)
    ]
    projects.sort(key=lambda repo: repo.get("pushed_at") or "", reverse=True)

    if not projects:
        return "_No public projects found yet._"

    output = []
    for repo in projects:
        updated = repo.get("pushed_at") or repo.get("updated_at")
        date = "unknown"
        if updated:
            try:
                date = datetime.fromisoformat(updated.replace("Z", "+00:00")).strftime("%Y-%m-%d")
            except ValueError:
                pass
        output.extend([
            f"### [{clean(repo.get('name'))}]({repo.get('html_url')})",
            "",
            clean(repo.get("description")) or "No description provided.",
            "",
            f"**{clean(repo.get('language')) or 'Not specified'}** · ★ {repo.get('stargazers_count', 0)} · Updated {date}",
            "",
        ])
    return "\n".join(output).rstrip()


def main():
    content = Path(README).read_text(encoding="utf-8")
    if START not in content or END not in content:
        raise SystemExit("Project markers are missing from README.md")
    if content.index(START) >= content.index(END):
        raise SystemExit("Project markers are in the wrong order")

    repos = github_repos()
    replacement = f"{START}\n{render(repos)}\n{END}"
    before, remainder = content.split(START, 1)
    _, after = remainder.split(END, 1)
    updated = before + replacement + after
    if updated != content:
        Path(README).write_text(updated, encoding="utf-8")
        print(f"Updated project section using {len(repos)} public repositories.")
    else:
        print("Project section is already up to date.")


if __name__ == "__main__":
    main()
