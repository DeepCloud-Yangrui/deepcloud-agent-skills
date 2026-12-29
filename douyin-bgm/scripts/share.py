"""Read the music label for one public Douyin post. Never follow media URLs."""

import json
import re
from urllib.error import HTTPError
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


HOSTS = {"douyin.com", "www.douyin.com", "v.douyin.com", "m.douyin.com",
         "iesdouyin.com", "www.iesdouyin.com"}
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) "
                   "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1"),
    "Accept": "text/html",
}
NUMBER = r"[1-9][0-9]{5,21}"
LIMIT = 4 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def parse_link(url):
    parts = urlsplit(url)
    host = parts.netloc.lower()
    if parts.scheme not in ("http", "https") or host not in HOSTS:
        raise ValueError("仅支持抖音分享链接。")
    if host == "v.douyin.com":
        match = re.fullmatch(r"/([A-Za-z0-9_-]{2,100})/?", parts.path)
        if match:
            return "short", match[1]
    match = re.fullmatch(rf"/(?:share/)?(video|note|music)/({NUMBER})/?", parts.path)
    if match:
        return match.groups()
    modal = parse_qs(parts.query).get("modal_id", [""])[0]
    if re.fullmatch(NUMBER, modal):
        return "video", modal
    raise ValueError("链接缺少作品编号，请分享单条作品。")


def resolve(text):
    urls = re.findall(r"""https?://[^\s<>"'，。！？【】（）]+""", text, re.I)
    links = set()
    for url in urls:
        try:
            links.add(parse_link(url.rstrip(".,;!)]、；")))
        except ValueError:
            continue
    if len(links) != 1:
        raise ValueError("请提供一条抖音视频、图文或音乐链接，可带分享文案。")
    kind, key = links.pop()
    for _ in range(3):
        if kind != "short":
            return kind, key
        url = f"https://v.douyin.com/{key}/"
        try:
            with build_opener(NoRedirect).open(Request(url, headers=HEADERS), timeout=12):
                raise ValueError("短链未返回作品地址，请提供作品长链接。")
        except HTTPError as exc:
            with exc:
                if exc.code not in (301, 302, 303, 307, 308) or not exc.headers.get("Location"):
                    raise ValueError(f"短链不可用（HTTP {exc.code}），请提供作品长链接。") from None
                kind, key = parse_link(urljoin(url, exc.headers["Location"]))
    if kind == "short":
        raise ValueError("短链跳转次数过多。")
    return kind, key


def read_page(kind, key):
    url = f"https://www.iesdouyin.com/share/{kind}/{key}/"
    with build_opener(NoRedirect).open(Request(url, headers=HEADERS), timeout=15) as response:
        if response.headers.get_content_type() != "text/html":
            raise ValueError("分享页未返回 HTML。")
        data = response.read(LIMIT + 1)
        if len(data) > LIMIT:
            raise ValueError("分享页超过大小限制。")
        return data.decode("utf-8", errors="replace")


def music_for(html, key):
    # The recommended posts in the same page can have unrelated songs.
    for marker in re.finditer(r"\b_ROUTER_DATA\s*=\s*", html):
        try:
            state = json.JSONDecoder().raw_decode(html, marker.end())[0]
        except (ValueError, RecursionError):
            continue
        stack = [state]
        while stack:
            entry = stack.pop()
            if isinstance(entry, list):
                stack.extend(entry)
            elif isinstance(entry, dict):
                if str(entry.get("aweme_id")) == key and isinstance(entry.get("music"), dict):
                    return entry["music"]
                stack.extend(entry.values())
    return {}


def label(value):
    if isinstance(value, str):
        return " ".join(value.split())[:300]
    return ""


def describe(music):
    title, author = label(music.get("title")), label(music.get("author"))
    mid = str(music.get("mid") or music.get("id_str") or music.get("id") or "")
    info = {"status": "unavailable"}
    if re.fullmatch(NUMBER, mid):
        info.update(music_id=mid, music_page=f"https://www.iesdouyin.com/share/music/{mid}/")
    if title:
        info.update(label=title, status="platform_label")
        if re.search(r"原声|原創聲音|original sound", title, re.I):
            info["status"] = "original_sound"
        match = re.search(r"原声中的歌曲\s*[:：]\s*(.+?)[）)]\s*$", title)
        if match and match[1].strip():
            info.update(status="song_in_label", song_credit=match[1].strip())
    if author:
        info["sound_author"] = author
    return info


def lookup(kind, key):
    if kind == "music":
        return describe({"mid": key})
    result = {"post_id": key, "post_page": f"https://www.douyin.com/{kind}/{key}"}
    try:
        result.update(describe(music_for(read_page(kind, key), key)))
    except (ValueError, OSError) as exc:
        result.update(status="unavailable", reason=f"读取公开页面失败（{type(exc).__name__}）")
    if result["status"] == "unavailable":
        result.setdefault("reason", "公开页未给出该作品的配乐标签。")
    return result
