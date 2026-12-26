"""Refresh public profile data without secrets or external badge services."""
from collections import Counter
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, parse_qs, unquote, quote, urlencode
from datetime import datetime, timezone
from urllib.request import Request, urlopen, HTTPRedirectHandler, build_opener
import json, re, sys

USER = "lubiejewskidaniel"
BASE = "https://codeconsultingstudio.com"
HOSTS = {"codeconsultingstudio.com", "www.codeconsultingstudio.com", "api.github.com"}
IMAGE_HOST = "rfzamxrokrosujwjnkal.supabase.co"
ROOT = Path(__file__).resolve().parent
MARKER = re.compile(r"<!-- ARTICLES:START -->.*?<!-- ARTICLES:END -->", re.S)

class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl, HOSTS):
            raise ValueError("Unexpected redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def allowed(url, hosts):
    p = urlsplit(url)
    return p.scheme == "https" and p.hostname in hosts and not p.username and not p.password and p.port in (None, 443)

def fetch(url):
    if not allowed(url, HOSTS):
        raise ValueError("Unexpected source")
    req = Request(url, headers={"User-Agent":"CCS-GitHub-Profile/1.0", "Accept":"application/json" if urlsplit(url).hostname == "api.github.com" else "text/html"})
    with build_opener(SafeRedirect()).open(req, timeout=25) as response:
        data = response.read(5_000_001)
        if len(data) > 5_000_000:
            raise ValueError("Response too large")
        return data.decode("utf-8")

def get_public_stats():
    user = json.loads(fetch(f"https://api.github.com/users/{USER}"))
    repos = []
    for page in range(1, 21):
        batch = json.loads(fetch(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}"))
        if not isinstance(batch, list):
            raise ValueError("Invalid repository list")
        repos.extend(r for r in batch if r.get("private") is False and r.get("owner", {}).get("login", "").lower() == USER)
        if len(batch) < 100:
            break
    else:
        raise ValueError("Pagination limit exceeded")
    months, counts = get_monthly_commits(repos)
    return len(repos), sum(r.get("stargazers_count", 0) for r in repos), int(user["followers"]), Counter(r["language"] for r in repos if r.get("language") and not r.get("fork")), months, counts

def get_monthly_commits(repos, now=None):
    """Count unique authored commits on default branches of owned public non-forks."""
    now = now or datetime.now(timezone.utc)
    month_index = now.year * 12 + now.month - 1
    months = [f"{i // 12:04d}-{i % 12 + 1:02d}" for i in range(month_index - 11, month_index + 1)]
    counts = dict.fromkeys(months, 0)
    since = months[0] + "-01T00:00:00Z"
    seen = set()
    requests = 0
    for repo in repos:
        if repo.get("private") is not False or repo.get("fork") or repo.get("owner", {}).get("login","").lower() != USER:
            continue
        if repo.get("size") == 0 or (repo.get("pushed_at") and repo["pushed_at"] < since):
            continue
        name = quote(repo["name"], safe="")
        for page in range(1, 21):
            requests += 1
            if requests > 45:
                raise ValueError("Public API request budget exceeded")
            query = urlencode({"author": USER, "since": since, "per_page": 100, "page": page})
            batch = json.loads(fetch(f"https://api.github.com/repos/{USER}/{name}/commits?{query}"))
            if not isinstance(batch, list):
                raise ValueError("Invalid commits response")
            for item in batch:
                sha = item.get("sha")
                author = item.get("author") or {}
                stamp = item.get("commit", {}).get("committer", {}).get("date", "")
                month = stamp[:7]
                if author.get("login","").lower() == USER and sha and sha not in seen and month in counts:
                    seen.add(sha)
                    counts[month] += 1
            if len(batch) < 100:
                break
        else:
            raise ValueError("Commit pagination limit exceeded")
    return months, [counts[m] for m in months]

def monthly_chart(months, counts):
    if len(months) != 12 or len(counts) != 12:
        raise ValueError("Expected twelve months")
    svg = ['<path d="M22 216H758" stroke="#35312e"/>',
           '<text x="22" y="238" font-size="14" font-weight="bold" fill="#dfbb93">Development activity · monthly authored commits</text>',
           '<text x="758" y="238" font-size="13" text-anchor="end" fill="#e8e1d8">' + str(sum(counts)) + ' total</text>']
    peak = max(1, max(counts))
    base = 368
    svg.append(f'<path d="M22 {base}H758" stroke="#64513f"/>')
    for i, (month, n) in enumerate(zip(months, counts)):
        x = 29 + i * 61
        height = 100 * n / peak
        svg.append(f'<rect x="{x}" y="{base-height:.2f}" width="42" height="{max(height,1):.2f}" rx="3" fill="#b78b61"/>')
        svg.append(f'<text x="{x+21}" y="{base-height-6:.2f}" text-anchor="middle" font-size="11" fill="#e8e1d8">{n}</text>')
        label = datetime.strptime(month, "%Y-%m").strftime("%b")
        svg.append(f'<text x="{x+21}" y="386" text-anchor="middle" font-size="11" fill="#e8e1d8">{label}</text>')
    svg.append(f'<text x="22" y="409" font-size="11" fill="#a7a4a0">{months[0]} to {months[-1]} · UTC · current month to date · owned public non-forks, default branches only</text>')
    return svg

def activity_svg(repos=None, stars=None, followers=None, langs=None, months=None, counts=None):
    values = [(repos, "Public repositories"), (stars, "Stars received"), (followers, "Followers")]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="780" height="220" viewBox="0 0 780 220" role="img"><title>Public GitHub activity</title><rect x="1" y="1" width="778" height="218" rx="16" fill="#0d1016" stroke="#64513f"/><g font-family="Arial, Helvetica, sans-serif">']
    for i, (value, label) in enumerate(values):
        x = 14 + i * 254
        value = "—" if value is None else str(value)
        svg.append(f'<rect x="{x}" y="14" width="244" height="92" rx="9" fill="#171b23" stroke="#35312e"/><text x="{x+122}" y="53" text-anchor="middle" font-size="30" font-weight="bold" fill="#dfbb93">{value}</text><text x="{x+122}" y="80" text-anchor="middle" font-size="14" fill="#e8e1d8">{label}</text>')
    svg.append('<text x="22" y="130" font-size="14" font-weight="bold" fill="#dfbb93">Primary languages · public non-fork repositories</text>')
    if langs:
        top = langs.most_common(5)
        total = sum(langs.values())
        x = 22
        colors = ["#dfbb93","#b78b61","#8b6749","#667a86","#58616c"]
        for i,(name,n) in enumerate(top):
            w = 736*n/total
            svg.append(f'<rect x="{x:.2f}" y="142" width="{w:.2f}" height="10" rx="3" fill="{colors[i]}"/>')
            x += w
        for i,(name,n) in enumerate(top):
            label = escape(name[:19])
            svg.append(f'<rect x="{22+i*149}" y="168" width="8" height="8" rx="2" fill="{colors[i]}"/><text x="{35+i*149}" y="176" font-size="11" fill="#e8e1d8">{label} ({n})</text>')
        svg.append('<text x="22" y="202" font-size="11" fill="#a7a4a0">Public source repositories only · counts of primary languages, not lines of code.</text>')
    else:
        svg.append('<text x="22" y="160" font-size="13" fill="#e8e1d8">Waiting for the first successful public-data refresh.</text><text x="22" y="202" font-size="11" fill="#a7a4a0">No private repository data is requested or displayed.</text>')
    if months is not None and counts is not None:
        svg[0] = svg[0].replace('height="220"','height="425"').replace('0 0 780 220','0 0 780 425').replace('height="218"','height="423"')
        svg.extend(monthly_chart(months, counts))
    svg.append('</g></svg>')
    return "\n".join(svg)+"\n"

def article_url(link):
    u = urljoin(BASE, link)
    p = urlsplit(u)
    if allowed(u, HOSTS - {"api.github.com"}) and re.fullmatch(r"/insights/[a-z0-9][a-z0-9-]*", p.path):
        return BASE + p.path
    return None

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.meta, self.images = [], {}, []
        self.h1, self.in_h1 = [], False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            u = article_url(a["href"])
            if u and u not in self.links:
                self.links.append(u)
        if tag == "meta":
            k = a.get("property") or a.get("name")
            if k and a.get("content"):
                self.meta[k] = a["content"]
        if tag == "img" and a.get("src"):
            self.images.append(a["src"])
        if tag == "h1":
            self.in_h1 = True
    def handle_endtag(self, tag):
        if tag == "h1":
            self.in_h1 = False
    def handle_data(self, data):
        if self.in_h1:
            self.h1.append(data)

def parse_page(html):
    p = Page()
    p.feed(html)
    return p

def cover_url(raw):
    if not raw:
        return None
    u = urljoin(BASE, raw)
    p = urlsplit(u)
    if p.path == "/_next/image" and p.hostname in HOSTS:
        u = parse_qs(p.query).get("url", [""])[0]
        p = urlsplit(u)
    if allowed(u, {IMAGE_HOST}) and p.path.startswith("/storage/v1/object/public/article-visuals/") and not p.query and not p.fragment and re.fullmatch(r"/storage/v1/object/public/article-visuals/[a-zA-Z0-9_./-]+\.(?:png|jpg|jpeg|webp)",p.path):
        return u
    return None

def clean(s,limit):
    return " ".join(s.split())[:limit]

def get_articles():
    listing = parse_page(fetch(BASE + "/insights"))
    if len(listing.links) < 3:
        raise ValueError("Fewer than three published articles found")
    rows = []
    for url in listing.links[:3]:
        page = parse_page(fetch(url))
        title = clean(" ".join(page.h1) or page.meta.get("og:title",""), 220)
        description = clean(page.meta.get("description") or page.meta.get("og:description",""), 320)
        cover = next((u for raw in [page.meta.get("og:image"), *page.images] if (u:=cover_url(raw))), None)
        if not (title and description and cover):
            raise ValueError("Incomplete public article metadata")
        rows.append((title,description,url,cover))
    return rows

def render_articles(rows):
    out = ['<!-- ARTICLES:START -->','<table align="center">']
    for title,desc,url,img in rows:
        url, img = escape(url,quote=True), escape(img,quote=True)
        out.extend(['  <tr>', f'    <td width="144"><a href="{url}"><img src="{img}" width="128" alt="Article cover"></a></td>', f'    <td><strong>{escape(title)}</strong><br>{escape(desc)}<br><a href="{url}"><img src="profile-button-article.svg" width="136" height="30" alt="Read Article"></a></td>', '  </tr>'])
    out.extend(['</table>','<!-- ARTICLES:END -->'])
    return "\n".join(out)

def main():
    failures = []
    try:
        stats = get_public_stats()
        (ROOT / "engineering-activity.svg").write_text(activity_svg(*stats),encoding="utf-8")
    except Exception as e:
        failures.append("GitHub refresh: " + type(e).__name__)
    try:
        rows = get_articles()
        file = ROOT / "README.md"
        old = file.read_text(encoding="utf-8")
        if len(MARKER.findall(old)) != 1:
            raise ValueError("Article block missing or ambiguous")
        file.write_text(MARKER.sub(lambda _: render_articles(rows),old),encoding="utf-8")
    except Exception as e:
        failures.append("Articles refresh: " + type(e).__name__)
    for failure in failures:
        print(failure, file=sys.stderr)
    return int(bool(failures))

if __name__ == "__main__":
    raise SystemExit(main())
