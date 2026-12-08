"""Read one DuckDuckGo HTML result page without opening result websites."""

from html.parser import HTMLParser
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit
from urllib.request import Request, urlopen

from .rate_limit import SourcingStopped, verification_required


class _Results(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current = None
        self.results = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "a" and "result__a" in attributes.get("class", "").split():
            self.current = [urljoin("https://duckduckgo.com/", attributes.get("href", "")), []]

    def handle_data(self, data):
        if self.current:
            self.current[1].append(data)

    def handle_endtag(self, tag):
        if tag != "a" or not self.current:
            return
        link, title = self.current
        url = urlsplit(link)
        if url.hostname in {"duckduckgo.com", "www.duckduckgo.com"} and url.path == "/l/":
            link = parse_qs(url.query).get("uddg", [""])[0]
            url = urlsplit(link)
        if url.scheme in ("http", "https") and url.hostname and not url.username and not url.password:
            self.results.append({"title": "".join(title).strip(), "url": link})
        self.current = None


def search(query):
    request = Request("https://html.duckduckgo.com/html/?" + urlencode({"q": query}))
    with urlopen(request, timeout=12) as response:
        html = response.read(1024**2).decode("utf-8", errors="replace")
    if "anomaly-modal" in html or "challenge-form" in html or verification_required(html):
        raise SourcingStopped("DuckDuckGo yêu cầu xác minh. Chị kiểm tra trang trước khi tìm tiếp.")
    parser = _Results()
    parser.feed(html)
    return list({row["url"]: row for row in parser.results}.values())[:20]


