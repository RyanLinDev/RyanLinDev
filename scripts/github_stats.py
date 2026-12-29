"""Fetch GitHub stats for the profile cards (GraphQL, stdlib only)."""
import json
import os
import sys
import urllib.request
from collections import Counter

USERNAME = "RyanLinDev"
API = "https://api.github.com/graphql"

QUERY = """query($login: String!) { user(login: $login) {
  followers { totalCount }
  issues { totalCount }
  repositoriesContributedTo(first: 1) { totalCount }
  repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
    totalCount
    nodes {
      name
      stargazerCount
      languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
    }
  }
  contributionsCollection {
    totalCommitContributions
    totalPullRequestContributions
    totalIssueContributions
    contributionCalendar { totalContributions }
  }
} }"""


def top_languages(sizes, limit=5, floor=0.5):
    """Share of code size per language, top N plus an "Other" bucket."""
    total = sum(sizes.values()) or 1
    ranked = sorted(sizes.items(), key=lambda kv: (-kv[1], kv[0]))
    out, acc = [], 0.0
    for name, size in ranked[:limit]:
        pct = round(size * 100.0 / total, 1)
        if pct < floor:
            continue
        out.append([name, pct])
        acc += pct
    other = round(100.0 - acc, 1)
    if out and other >= 0.1:
        out.append(["Other", other])
    return out


def top_repos(nodes, limit=5):
    """Top repositories by stars, ties broken by name."""
    ranked = sorted(nodes, key=lambda n: (-n["stargazerCount"], n["name"]))
    return [[n["name"], n["stargazerCount"]] for n in ranked[:limit]]


def shape(data, username=USERNAME):
    user = data["user"]
    cc = user["contributionsCollection"]
    repos = user["repositories"]["nodes"]
    sizes = Counter()
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] += edge["size"]
    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "pull_requests": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "issues_total": user["issues"]["totalCount"],
        "repositories": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "followers": user["followers"]["totalCount"],
        "contributed_to": user["repositoriesContributedTo"]["totalCount"],
        "languages": top_languages(sizes),
        "top_repos": top_repos(repos),
    }


def fetch_data(token, username=USERNAME):
    body = json.dumps({"query": QUERY, "variables": {"login": username}}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Authorization": f"bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "profile-card-builder",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError("; ".join(e.get("message", str(e)) for e in payload["errors"]))
    return shape(payload["data"], username)


if __name__ == "__main__":
    token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("set PROFILE_TOKEN or GITHUB_TOKEN")
    print(json.dumps(fetch_data(token), indent=2, ensure_ascii=False))
