"""Standalone TikTok Shop Viral Yellow-Cart scraper (returns plain dicts, zero studio deps)."""
from __future__ import annotations

import json
import random
import re
import time
from typing import Any, Iterable

from curl_cffi import requests as curl_requests

from engines.tiktok_signer import sign as sign_tiktok_query

BASE_URL = "https://www.tiktok.com"
DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"
)
_REHYDRATION_RE = re.compile(r'id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', re.S)
_BASE_PARAMS: tuple[tuple[str, str], ...] = (
    ("aid", "1988"), ("app_language", "en"), ("app_name", "tiktok_web"),
    ("browser_language", "en-US"), ("browser_name", "Mozilla"), ("browser_online", "true"),
    ("browser_platform", "Win32"), ("browser_version", "5.0 (Windows)"),
    ("channel", "tiktok_web"), ("cookie_enabled", "true"), ("device_id", "7123456789012345678"),
    ("device_platform", "web_pc"), ("focus_state", "true"), ("from_page", "user"),
    ("history_len", "4"), ("is_fullscreen", "false"), ("is_page_visible", "true"),
    ("language", "en"), ("os", "windows"), ("priority_region", "US"),
    ("referer", ""), ("region", "US"), ("root_referer", "https://www.tiktok.com/"),
    ("screen_height", "1080"), ("screen_width", "1920"), ("tz_name", "America/Los_Angeles"),
    ("webcast_language", "en"),
)


def _int(v: Any) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def _session(proxy_url: str = "") -> curl_requests.Session:
    s = curl_requests.Session(impersonate="chrome")
    s.headers.update({"user-agent": DEFAULT_UA})
    if proxy_url.strip():
        s.proxies = {"http": proxy_url.strip(), "https": proxy_url.strip()}
    return s


def discover_tiktok_shop_viral(
    keyword: str,
    limit: int = 20,
    region: str = "ID",
    proxy_url: str = "",
) -> list[dict[str, Any]]:
    q = (keyword or "").strip()
    if not q:
        raise ValueError("Keyword is required.")
    cap = min(50, max(1, int(limit or 20)))

    sess = None
    for attempt in range(8):
        cand = _session(proxy_url)
        try:
            r = cand.get(f"{BASE_URL}/@tiktok", headers={"accept": "text/html,*/*;q=0.8", "accept-language": "en-US,en;q=0.9"}, timeout=25)
            if _REHYDRATION_RE.search(r.text):
                sess = cand
                break
        except Exception:
            pass
        time.sleep(1.2 + attempt)
    if sess is None:
        raise RuntimeError("TikTok anonymous session bootstrap hit temporary WAF; retry shortly.")

    def _call(extra: Iterable[tuple[str, str]]) -> dict[str, Any]:
        ms_tok = {c.name: c.value for c in sess.cookies.jar}.get("msToken", "")
        signed, _ = sign_tiktok_query(list(_BASE_PARAMS) + list(extra), DEFAULT_UA, ms_token=ms_tok)
        for attempt in range(3):
            try:
                resp = sess.get(f"{BASE_URL}/api/search/item/full/?{signed}", headers={"accept": "application/json", "referer": f"{BASE_URL}/"}, timeout=25)
                if resp.text.strip().startswith("{"):
                    return json.loads(resp.text)
            except Exception:
                time.sleep(1.0 * (attempt + 1) * random.uniform(0.8, 1.2))
        return {}

    queries = [(q, "0"), (q, "12")] if "tiktok shop" in q.lower() else [(f"{q} tiktok shop", "0"), (q, "0")]
    by_pid: dict[str, tuple[int, dict[str, Any]]] = {}
    default_cur = "IDR" if region.upper() == "ID" else "USD"

    for kw, off in queries:
        if len(by_pid) >= cap:
            break
        data = _call([("keyword", kw), ("count", "12"), ("offset", off)])
        for raw in data.get("item_list") or []:
            item = raw.get("item") if isinstance(raw.get("item"), dict) else raw
            stats = item.get("stats") or {}
            author = str((item.get("author") or {}).get("uniqueId") or "")
            vid = str(item.get("id") or "")
            views = _int(stats.get("playCount"))
            likes = _int(stats.get("diggCount"))
            vurl = f"{BASE_URL}/@{author}/video/{vid}" if (author and vid) else ""
            for anc in item.get("anchors") or []:
                if not isinstance(anc, dict) or anc.get("type") != 35:
                    continue
                try:
                    outer = json.loads(anc.get("extra") or "[]")
                except Exception:
                    continue
                for e in (outer if isinstance(outer, list) else []):
                    if not isinstance(e, dict) or e.get("type") != 33:
                        continue
                    try:
                        inner = json.loads(e.get("extra") or "{}")
                    except Exception:
                        continue
                    pid = str(inner.get("product_id") or "").strip()
                    title = str(inner.get("title") or inner.get("elastic_title") or "").strip()
                    if not pid or not title:
                        continue
                    imgs = [u for u in (inner.get("img_url") or []) if isinstance(u, str) and u.startswith("http")]
                    if inner.get("cover_url") and inner["cover_url"] not in imgs:
                        imgs.append(inner["cover_url"])
                    cats = " > ".join(
                        str(c.get("category_name") or "").strip()
                        for c in sorted(inner.get("categories") or [], key=lambda x: _int(x.get("level")) if isinstance(x, dict) else 99)
                        if isinstance(c, dict) and c.get("category_name")
                    )
                    rec = {
                        "item_id": f"TTS_{pid}",
                        "platform": "tiktok_shop",
                        "name": title[:180],
                        "price": float(inner.get("price") or 0),
                        "currency": str(inner.get("currency") or default_cur).upper(),
                        "category": cats,
                        "traffic": f"Viral ({views:,} views · {likes:,} likes)" if views else "TikTok Shop Viral",
                        "video_views": views,
                        "shop_name": f"@{author}" if author else "TikTok Shop",
                        "image_urls": imgs[:8],
                        "url": vurl or f"https://shop.tiktok.com/view/product/{pid}",
                    }
                    prev = by_pid.get(pid)
                    if prev is None or views > prev[0]:
                        by_pid[pid] = (views, rec)

    return [rec for _, rec in sorted(by_pid.values(), key=lambda x: x[0], reverse=True)[:cap]]
