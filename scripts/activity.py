"""Public GitHub activity only. No credentials or raw API responses on disk."""

import json
import os
from datetime import date, datetime, timedelta, timezone
from random import Random
from urllib.error import HTTPError
from urllib.request import Request, urlopen

LOGIN = "Achintya-Narula"
API = "https://api.github.com"
DAY = timedelta(days=1)
PROFILE_TZ = timezone(timedelta(hours=5, minutes=30))

REPOSITORIES = """
query($login:String!, $cursor:String) {
  user(login:$login) {
    followers { totalCount }
    repositories(first:100, after:$cursor, ownerAffiliations:[OWNER],
                 privacy:PUBLIC, isFork:false) {
      pageInfo { hasNextPage endCursor }
      nodes {
        id nameWithOwner visibility isFork stargazerCount owner { login }
        languages(first:100) {
          pageInfo { hasNextPage endCursor }
          edges { size node { name } }
        }
      }
    }
  }
}"""

LANGUAGES = """
query($id:ID!, $cursor:String!) {
  node(id:$id) { ... on Repository {
    visibility
    languages(first:100, after:$cursor) {
      pageInfo { hasNextPage endCursor }
      edges { size node { name } }
    }
  }}
}"""

# GitHub's aggregate calendar can include restricted activity for the token's
# owner. Use only its dates. Rebuild counts from explicitly public records.
ACTIVITY = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    contributionsCollection(from:$from, to:$to) {
      contributionCalendar { weeks { contributionDays { date } } }
      commitContributionsByRepository(maxRepositories:100) {
        repository { visibility }
        contributions(first:100) {
          pageInfo { hasNextPage }
          nodes { occurredAt isRestricted commitCount }
        }
      }
      issueContributions(first:100) {
        pageInfo { hasNextPage }
        nodes { occurredAt isRestricted issue { repository { visibility } } }
      }
      pullRequestContributions(first:100) {
        pageInfo { hasNextPage }
        nodes { occurredAt isRestricted pullRequest { repository { visibility } } }
      }
      pullRequestReviewContributions(first:100) {
        pageInfo { hasNextPage }
        nodes { occurredAt isRestricted repository { visibility } }
      }
      repositoryContributions(first:100) {
        pageInfo { hasNextPage }
        nodes { occurredAt isRestricted repository { visibility } }
      }
    }
  }
}"""


def _request(path, token=None, body=None):
    headers = {"User-Agent": "Achintya-Narula-profile", "Accept": "application/vnd.github+json"}
    # Avoid shared-runner IP limits. Local personal tokens never reach REST.
    if not token and os.environ.get("GITHUB_ACTIONS") == "true":
        token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    if body:
        headers["Content-Type"] = "application/json"
    request = Request(API + path, data=json.dumps(body).encode() if body else None, headers=headers)
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def _graphql(token, query, **variables):
    result = _request("/graphql", token, {"query": query, "variables": variables})
    if result.get("errors") or not result.get("data"):
        raise RuntimeError("Incomplete GitHub GraphQL response. Check token permissions and quota.")
    return result["data"]


def _cursor(connection):
    page = connection["pageInfo"]
    if page["hasNextPage"]:
        if not page["endCursor"]:
            raise ValueError("Missing pagination cursor")
        return page["endCursor"]
    return None


def _inventory(token):
    cursor = None
    languages = {}
    stars = 0
    names = set()
    while True:
        user = _graphql(token, REPOSITORIES, login=LOGIN, cursor=cursor)["user"]
        repos = user["repositories"]
        for repo in repos["nodes"]:
            if (repo["visibility"] != "PUBLIC" or repo["isFork"]
                    or repo["owner"]["login"].lower() != LOGIN.lower()
                    or repo["nameWithOwner"] in names):
                continue
            stars += repo["stargazerCount"]
            names.add(repo["nameWithOwner"])
            page = repo["languages"]
            while True:
                for edge in page["edges"]:
                    name = edge["node"]["name"]
                    languages[name] = languages.get(name, 0) + edge["size"]
                after = _cursor(page)
                if not after:
                    break
                more = _graphql(token, LANGUAGES, id=repo["id"], cursor=after)["node"]
                if more["visibility"] != "PUBLIC":
                    raise ValueError("Repository visibility changed during collection")
                page = more["languages"]
        cursor = _cursor(repos)
        if not cursor:
            return names, stars, languages, user["followers"]["totalCount"]


def _days(token, start, end):
    # Boundaries are evaluated by GitHub in profile-local days. Neighbouring
    # UTC days cover partial dates before we trim to the requested window.
    limits = {"from": f"{start - DAY}T00:00:00Z", "to": f"{end + DAY}T23:59:59Z"}
    info = _graphql(token, ACTIVITY, login=LOGIN, **limits)["user"]["contributionsCollection"]
    groups = info["commitContributionsByRepository"]
    others = ("issueContributions", "pullRequestContributions",
              "pullRequestReviewContributions", "repositoryContributions")
    pages = [group["contributions"] for group in groups] + [info[key] for key in others]
    # Per-repository connections have independent cursors. Bisect the range
    # before adding anything so a partial page can never double-count a day.
    if len(groups) >= 100 or any(p["pageInfo"]["hasNextPage"] for p in pages):
        if start == end:
            raise ValueError("Too many contributions in a single day to report safely")
        mid = start + (end - start) // 2
        return _days(token, start, mid) | _days(token, mid + DAY, end)
    days = {}
    for week in info["contributionCalendar"]["weeks"]:
        for day in week["contributionDays"]:
            d = date.fromisoformat(day["date"])
            if start <= d <= end:
                days[d] = [0, 0]
    for group in groups:
        if group["repository"]["visibility"] != "PUBLIC":
            continue
        for node in group["contributions"]["nodes"]:
            # GitHub already buckets commits by day, using the author's date.
            d = date.fromisoformat(node["occurredAt"][:10])
            if node["isRestricted"] is False and d in days:
                days[d][0] += node["commitCount"]
    for key in others:
        for node in info[key]["nodes"]:
            if node["isRestricted"] is not False:
                continue
            parent = node.get("issue") or node.get("pullRequest") or node
            d = datetime.fromisoformat(node["occurredAt"]).astimezone(PROFILE_TZ).date()
            if d in days and parent["repository"]["visibility"] == "PUBLIC":
                days[d][1] += 1
    return days


def _subject(message):
    first = message.strip().partition("\n")[0]
    return " ".join("".join(c for c in first if c.isprintable()).split())[:120]


def _events(names):
    # Only the public feed and public owned inventory are eligible.
    events = []
    seen = set()
    for page in range(1, 4):  # GitHub exposes at most 300 events
        rows = _request(f"/users/{LOGIN}/events/public?per_page=100&page={page}")
        for row in rows:
            repo = row["repo"]["name"]
            if row["public"] is not True or repo not in names or row["id"] in seen:
                continue
            seen.add(row["id"])
            data = row["payload"]
            if row["type"] == "PushEvent":
                sha = data.get("head", "")
                if len(sha) != 40 or any(c not in "0123456789abcdef" for c in sha):
                    continue
                try:
                    commit = _request(f"/repos/{repo}/commits/{sha}")["commit"]
                    text = _subject(commit["message"]) or f"Push {sha[:7]}"
                except HTTPError as exc:
                    if exc.code not in (404, 422):
                        raise
                    continue
            elif row["type"] == "PullRequestEvent":
                number = data.get("number") or data.get("pull_request", {}).get("number")
                text = _subject(f"PR #{number} {data['action']}" if number else f"PR {data['action']}")
            else:
                continue
            events.append((repo.split("/")[-1], text, row["created_at"]))
            if len(events) == 5:
                return events
        if len(rows) < 100:
            break
    profile = f"{LOGIN}/{LOGIN}"
    if not events and profile in names:
        url = f"/repos/{profile}/commits?author={LOGIN}&per_page=5"
        for row in _request(url):
            commit = row["commit"]
            events.append((LOGIN, _subject(commit["message"]), commit["author"]["date"]))
    return events


def _summary(today, days, languages, stars, repos, followers, events, fake):
    start = today - 364 * DAY
    sunday = start - (start.weekday() + 1) % 7 * DAY
    calendar = [[-1] * 7 for _ in range(53)]
    commits = [0] * 52
    total = streak = 0
    for i in range(365):
        d = start + i * DAY
        if d not in days:
            streak = 0
            continue
        count, other = days[d]
        week, weekday = divmod((d - sunday).days, 7)
        calendar[week][weekday] = count + other
        total += count + other
        streak = streak + 1 if count + other else 0
        if i:
            commits[(i - 1) // 7] += count
    return dict(fake=fake, commits=commits, calendar=calendar, contributions=total, streak=streak,
                stars=stars, repos=repos, followers=followers, events=events,
                languages=sorted(languages.items(), key=lambda x: (-x[1], x[0]))[:5],
                language_total=sum(languages.values()))


def collect(token: str | None, today: date):
    """Collect real data or return a marked, deterministic offline preview."""
    if not token:
        rng = Random(52)
        days = {today - i * DAY: [rng.choice([0, 0, 0, 1, 2, 5]), int(i < 3)] for i in range(365)}
        languages = dict(Python=40, Java=30, TypeScript=15, HTML=8, CSS=5, SQL=2)
        events = [("preview", f"Sample event {i+1}", f"{today-i*DAY}T00:00:00Z") for i in range(5)]
        return _summary(today, days, languages, 12, 6, 7, events, True)
    names, stars, languages, followers = _inventory(token)
    # Stay below the one-year query limit, including timezone margins.
    days = _days(token, today - 364 * DAY, today - 183 * DAY)
    days.update(_days(token, today - 182 * DAY, today))
    if not days:
        raise ValueError("GitHub returned no calendar days")
    return _summary(today, days, languages, stars, len(names), followers, _events(names), False)
