import html
import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = "crazyfull"
SITE_URL = f"https://{USERNAME}.github.io"
TOKEN = os.environ["GITHUB_TOKEN"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    bio
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          url
          homepageUrl
          stargazerCount
          primaryLanguage {
            name
          }
          pushedAt
        }
      }
    }
  }
}
"""

def fetch_pinned():
    payload = json.dumps({
        "query": QUERY,
        "variables": {"login": USERNAME}
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-pages-builder",
        },
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")

    return data["data"]["user"]

def build_html(user):
    display_name = html.escape(user.get("name") or USERNAME)
    bio = html.escape(user.get("bio") or f"Open-source projects by {USERNAME}")
    repos = user["pinnedItems"]["nodes"]

    cards = []
    for repo in repos:
        name = html.escape(repo["name"])
        desc = html.escape(repo.get("description") or "No description provided.")
        url = html.escape(repo["url"])
        lang = html.escape((repo.get("primaryLanguage") or {}).get("name") or "Code")
        stars = int(repo.get("stargazerCount") or 0)
        homepage = repo.get("homepageUrl")

        homepage_link = (
            f' · <a href="{html.escape(homepage)}" target="_blank" rel="noopener">Website</a>'
            if homepage else ""
        )

        cards.append(f"""
        <article class="card">
          <h2><a href="{url}" rel="noopener">{name}</a></h2>
          <p>{desc}</p>
          <div class="meta">
            <span>{lang}</span> · <span>★ {stars}</span>{homepage_link}
          </div>
        </article>""")

    cards_html = "\n".join(cards) if cards else "<p>No pinned repositories found.</p>"
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="google-site-verification" content="2gaE8UEWShriOVGkaRD2EnGz1HcJfZ1vMxNDy2mJelA" />
  <title>{display_name} — Open Source Projects</title>
  <meta name="description" content="{bio}">
  <link rel="canonical" href="{SITE_URL}/">
  <style>
    :root {{
      --bg: #0d1117;
      --card: #161b22;
      --border: #30363d;
      --text: #e6edf3;
      --muted: #8b949e;
      --accent: #58a6ff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 2rem 1rem;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
    }}
    main {{ max-width: 820px; margin: 0 auto; }}
    header {{ margin-bottom: 2rem; border-bottom: 1px solid var(--border); padding-bottom: 1rem; }}
    h1 {{ margin: 0 0 0.4rem; font-size: 1.9rem; }}
    .bio {{ margin: 0; color: var(--muted); }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1rem; }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1rem 1.2rem;
    }}
    .card h2 {{ margin: 0 0 0.5rem; font-size: 1.15rem; }}
    .card p {{ margin: 0 0 0.8rem; color: var(--muted); font-size: 0.95rem; }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .meta {{ font-size: 0.85rem; color: var(--muted); }}
    footer {{ margin-top: 2.5rem; font-size: 0.8rem; color: var(--muted); text-align: center; }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>{display_name}</h1>
      <p class="bio">{bio} · <a href="https://github.com/{USERNAME}">GitHub Profile</a></p>
    </header>
    <section class="grid">
      {cards_html}
    </section>
    <footer>
      Auto-generated from GitHub pinned repositories · Last updated: {updated}
    </footer>
  </main>
</body>
</html>
"""

def build_sitemap():
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{SITE_URL}/</loc>
    <lastmod>{today}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""

def main():
    user = fetch_pinned()
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(build_html(user))
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(build_sitemap())
    print("Generated index.html and sitemap.xml successfully.")

if __name__ == "__main__":
    main()
