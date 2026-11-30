import json
import re
import urllib.error
import urllib.request

API = "https://api.github.com"

CHECKS = [
    ("description", 10, "About field", "Add a one line description with the main search phrase."),
    ("topics", 10, "Topics", "Add 6 to 15 lowercase hyphenated topics."),
    ("readme", 10, "README", "Add a README with what, why, how to run and limits."),
    ("license", 5, "License", "Add a LICENSE file."),
    ("changelog", 5, "Changelog", "Add CHANGELOG.md with an Unreleased section."),
    ("contributing", 5, "Contributing", "Add CONTRIBUTING.md in root or .github."),
    ("conduct", 5, "Code of conduct", "Add CODE_OF_CONDUCT.md."),
    ("issue_form", 5, "Issue form", "Add a yml form under .github/ISSUE_TEMPLATE."),
    ("ci", 10, "CI workflow", "Add a workflow under .github/workflows."),
    ("release", 5, "Release", "Tag a version and create a release."),
    ("homepage", 5, "Homepage or Pages", "Add a demo or docs URL to the About field."),
    ("citation", 5, "CITATION.cff", "Add a citation file on the default branch."),
    ("discussions", 5, "Discussions", "Enable Discussions in repository settings."),
    ("issues", 5, "Issues", "Enable Issues in repository settings."),
]


def _get(path, optional=False):
    request = urllib.request.Request(
        API + path,
        headers={"User-Agent": "repohealth", "Accept": "application/vnd.github+json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if optional and exc.code == 404:
            return None
        if exc.code == 403:
            raise ValueError("GitHub rate limit reached or access denied") from exc
        raise ValueError("GitHub returned HTTP {}".format(exc.code)) from exc
    except (OSError, ValueError) as exc:
        raise ValueError("Could not reach GitHub: {}".format(exc)) from exc


REPO_NAME = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def fetch(owner_repo):
    # The value is placed in an API path. Refuse traversal and URL syntax so
    # this tool can only read the repository the caller asked for.
    if not isinstance(owner_repo, str) or not REPO_NAME.fullmatch(owner_repo.strip()):
        raise ValueError("Use owner/repo with letters, digits, dot, dash or underscore")
    owner_repo = owner_repo.strip()
    base = "/repos/" + owner_repo

    repo = _get(base)
    topics = _get(base + "/topics", optional=True) or {}
    root = _get(base + "/contents", optional=True) or []
    dotgithub = _get(base + "/contents/.github", optional=True) or []
    releases = _get(base + "/releases", optional=True) or []
    pages = _get(base + "/pages", optional=True)

    names = {item.get("name", "") for item in root if isinstance(item, dict)}
    dot_names = {item.get("name", "") for item in dotgithub if isinstance(item, dict)}

    return {
        "repo": repo,
        "topic_count": len(topics.get("names", [])),
        "root_files": names,
        "dotgithub_files": dot_names,
        "release_count": len(releases),
        "pages": pages is not None,
    }


def evaluate(data):
    repo = data.get("repo", {})
    root = data.get("root_files", set())
    dot = data.get("dotgithub_files", set())
    topic_count = data.get("topic_count", 0)

    present = {
        "description": bool((repo.get("description") or "").strip()),
        "topics": 6 <= topic_count <= 15,
        "readme": any(name.lower().startswith("readme") for name in root),
        "license": any(name.lower().startswith("license") for name in root),
        "changelog": "CHANGELOG.md" in root,
        "contributing": "CONTRIBUTING.md" in root or "CONTRIBUTING.md" in dot,
        "conduct": "CODE_OF_CONDUCT.md" in root or "CODE_OF_CONDUCT.md" in dot,
        "issue_form": "ISSUE_TEMPLATE" in dot,
        "ci": "workflows" in dot,
        "release": data.get("release_count", 0) > 0,
        "homepage": bool((repo.get("homepage") or "").strip()) or data.get("pages", False),
        "citation": "CITATION.cff" in root,
        "discussions": bool(repo.get("has_discussions")),
        "issues": bool(repo.get("has_issues")),
    }

    max_score = sum(points for _, points, _, _ in CHECKS)
    score = sum(points for key, points, _, _ in CHECKS if present.get(key))
    missing = [
        {"check": label, "fix": fix}
        for key, _, label, fix in CHECKS
        if not present.get(key)
    ]

    return {
        "score": score,
        "max_score": max_score,
        "missing": missing,
        "present_count": sum(1 for value in present.values() if value),
        "verdict": "HEALTHY" if not missing else "NEEDS WORK",
    }
