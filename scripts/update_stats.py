"""Draw the analytics cards from public GitHub data.

The workflow passes its default GITHUB_TOKEN, which can only see public data.
Both cards are written after every request succeeded, so an API error leaves the
previous files untouched.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import date

from kit import BORDER, EMERALD, MUTED, SURFACE, TEXT, Canvas, width

USER = "kaanarda-dev"
API = "https://api.github.com"
# A bundled design export, not hand-written source. It would outweigh all code.
DESIGN_EXPORT = ("medilens-ai", "design/reference/MediLens AI.html", "HTML")

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      nodes {
        name
        languages(first: 30) { edges { size node { name } } }
      }
    }
  }
}
"""


def request(path: str, body: dict | None = None) -> dict:
    """Call the GitHub API and retry temporary failures twice."""
    headers = {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-stats",
    }
    data = json.dumps(body).encode() if body else None
    for attempt in range(3):
        try:
            call = urllib.request.Request(API + path, data=data, headers=headers)
            with urllib.request.urlopen(call, timeout=20) as response:
                result = json.load(response)
            if result.get("errors"):
                raise ValueError(result["errors"][0].get("message", "GraphQL error"))
            return result
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    raise AssertionError("unreachable")


def count_languages(repositories: list[dict], export_size: int) -> Counter:
    """Sum bytes per language without this repository and the design export."""
    totals: Counter = Counter()
    for repository in repositories:
        if repository["name"] == USER:
            continue
        for edge in repository["languages"]["edges"]:
            name, size = edge["node"]["name"], edge["size"]
            # GitHub stops counting the file if the repository marks it as generated.
            if (repository["name"], name) == (DESIGN_EXPORT[0], DESIGN_EXPORT[2]) and size >= export_size:
                size -= export_size
            if size:
                totals[name] += size
    return totals


def export_bytes() -> int:
    tree = request(f"/repos/{USER}/{DESIGN_EXPORT[0]}/git/trees/HEAD?recursive=1")
    return sum(entry.get("size", 0) for entry in tree["tree"] if entry["path"] == DESIGN_EXPORT[1])


def contributions_card(calendar: dict) -> Canvas:
    weeks = [
        (week["contributionDays"][0]["date"], sum(d["contributionCount"] for d in week["contributionDays"]))
        for week in calendar["weeks"]
    ]
    total, peak = calendar["totalContributions"], max(count for _, count in weeks)
    c = Canvas(400, 224, "Contributions", f"{total} contributions in the last 12 months. Busiest week: {peak}.")
    c.panel()
    c.text(24, 36, "Contributions", 15, TEXT, "bold")
    x = c.text(24, 80, f"{total:,}", 34, TEXT, "bold")
    c.text(x + 10, 80, "in the last 12 months", 14, MUTED)

    left, base, height, step = 24, 182, 72, 352 / len(weeks)
    month, last_label, peak_labeled = "", -100.0, False
    for index, (start, count) in enumerate(weeks):
        x = left + index * step
        if count:
            bar = max(3, height * count / peak)
            c.add(
                f'<path d="M{x:.1f} {base}v{-(bar - 1.5):.1f}q0-1.5 1.5-1.5h{step - 5:.1f}q1.5 0 1.5 1.5'
                f'V{base}z" fill="{EMERALD}"/>'
            )
            if count == peak and not peak_labeled:
                label = str(count)
                c.text(min(x, 376 - width(label, 12)), base - bar - 6, label, 12, TEXT)
                peak_labeled = True
        name = date.fromisoformat(start).strftime("%b")
        if name != month and x - last_label > 52 and x < 355:
            c.text(round(x, 1), 204, name, 12, MUTED)
            last_label = x
        month = name
    c.add(f'<path d="M{left} {base + 0.5}H376" stroke="{BORDER}"/>')
    return c


def languages_card(totals: Counter) -> Canvas:
    everything = sum(totals.values())
    # Languages below one percent are grouped as "Other".
    top = [(name, size) for name, size in totals.most_common(4) if size >= everything / 100]
    rest = everything - sum(size for _, size in top)
    rows = [(name, size / everything) for name, size in top]
    if rest:
        rows.append(("Other", rest / everything))
    shares = ", ".join(f"{name} {share:.1%}" for name, share in rows)
    c = Canvas(400, 224, "Languages in public repositories", f"{shares}. Share of code by size.")
    c.panel()
    c.text(24, 36, "Languages in public repositories", 15, TEXT, "bold")
    for index, (name, share) in enumerate(rows):
        y = 74 + index * (32 if len(rows) < 4 else 24)
        c.text(24, y, name, 14, TEXT)
        c.add(f'<rect x="124" y="{y - 9}" width="196" height="8" rx="4" fill="{SURFACE}"/>')
        c.add(
            f'<rect x="124" y="{y - 9}" width="{max(3, 196 * share):.1f}" height="8" '
            f'rx="{min(4, max(3, 196 * share) / 2):.1f}" fill="{EMERALD}"/>'
        )
        label = f"{share:.1%}"
        c.text(376 - width(label, 14), y, label, 14, TEXT)
    c.text(24, 192, "Share of code by size. Excludes this profile and one", 12, MUTED)
    c.text(24, 208, "bundled HTML design export in medilens-ai.", 12, MUTED)
    return c


def main() -> int:
    try:
        user = request("/graphql", {"query": QUERY, "variables": {"login": USER}})["data"]["user"]
        languages = count_languages(user["repositories"]["nodes"], export_bytes())
        cards = {
            "stats/contributions.svg": contributions_card(
                user["contributionsCollection"]["contributionCalendar"]
            ),
            "stats/languages.svg": languages_card(languages),
        }
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as error:
        print(f"::error::Statistics not updated, previous cards kept: {error}")
        return 1
    for name, card in cards.items():
        print(name, "updated" if card.save(name) else "unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
