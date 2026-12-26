"""Standalone Shopee Public Surface scraper (returns plain dicts, zero studio deps)."""
from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urlparse

from curl_cffi import requests as cffi_req

MARKETS: dict[str, tuple[str, str, str, str, str]] = {
    "ID": ("https://shopee.co.id", "IDR", "id-ID,id;q=0.9,en-US;q=0.8", "id", "https://down-id.img.susercontent.com/file"),
    "SG": ("https://shopee.sg", "SGD", "en-SG,en;q=0.9", "en", "https://down-sg.img.susercontent.com/file"),
    "MY": ("https://shopee.com.my", "MYR", "ms-MY,ms;q=0.9,en-US;q=0.8", "en", "https://down-my.img.susercontent.com/file"),
    "TH": ("https://shopee.co.th", "THB", "th-TH,th;q=0.9,en-US;q=0.8", "en", "https://down-th.img.susercontent.com/file"),
    "VN": ("https://shopee.vn", "VND", "vi-VN,vi;q=0.9,en-US;q=0.8", "en", "https://down-vn.img.susercontent.com/file"),
    "PH": ("https://shopee.ph", "PHP", "en-PH,en;q=0.9", "en", "https://down-ph.img.susercontent.com/file"),
    "BR": ("https://shopee.com.br", "BRL", "pt-BR,pt;q=0.9,en-US;q=0.8", "pt-BR", "https://down-br.img.susercontent.com/file"),
}
_HOST_CC = {"shopee.co.id": "ID", "shopee.sg": "SG", "shopee.com.my": "MY", "shopee.co.th": "TH", "shopee.vn": "VN", "shopee.ph": "PH", "shopee.com.br": "BR"}
_MFE_RE = re.compile(r'<script[^>]+type=["\']text/mfe-initial-data["\'][^>]*>(.*?)</script>', re.I | re.S)


def _session(proxy_url: str = "") -> cffi_req.Session:
    s = cffi_req.Session(impersonate="chrome110")
    if proxy_url.strip():
        s.proxies = {"http": proxy_url.strip(), "https": proxy_url.strip()}
    return s


def discover_shopee_flash_sale(
    query: str = "all",
    limit: int = 25,
    country: str = "ID",
    proxy_url: str = "",
) -> list[dict[str, Any]]:
    cc = (country or "ID").upper()
    if cc not in MARKETS:
        cc = "ID"
    host, cur, alang, slang, cdn = MARKETS[cc]
    cap = min(50, max(1, int(limit or 25)))
    hdrs = {"accept": "application/json", "accept-language": alang, "x-api-source": "pc", "x-requested-with": "XMLHttpRequest", "x-shopee-language": slang}
    s = _session(proxy_url)

    rs = s.get(f"{host}/api/v4/flash_sale/get_all_sessions", headers=hdrs, timeout=15)
    if rs.status_code != 200:
        raise RuntimeError(f"Shopee Flash Sale sessions HTTP {rs.status_code}")
    sessions = ((rs.json().get("data") or {}).get("sessions") or [])
    if not sessions:
        return []

    promo_id = sessions[0].get("promotionid")
    q_low = (query or "").strip().lower()
    cat_id, cat_label = 0, "All"
    if q_low and q_low not in ("all", "semua"):
        for c in sessions[0].get("categories") or []:
            cn = str(c.get("catname") or "").strip()
            cid = int(c.get("catid") or 0)
            if cid > 0 and (q_low in cn.lower() or cn.lower() in q_low):
                cat_id, cat_label = cid, cn
                break

    params: dict[str, Any] = {"promotionid": promo_id, "limit": 50, "offset": 0, "need_personalize": "true", "with_dp_items": "true"}
    if cat_id > 0:
        params["categoryid"] = cat_id
    ri = s.get(f"{host}/api/v4/flash_sale/flash_sale_get_items", params=params, headers=hdrs, timeout=18)
    if ri.status_code != 200:
        return []
    items = ((ri.json().get("data") or {}).get("items") or [])
    out: list[dict[str, Any]] = []
    for it in items:
        iid = str(it.get("itemid") or "")
        sid = str(it.get("shopid") or "")
        name = str(it.get("name") or "").strip()
        if not iid or not name:
            continue
        raw_p = float(it.get("price") or 0) / 100_000.0
        price = float(round(raw_p)) if cur in ("IDR", "VND") else round(raw_p, 2)
        stock = int(it.get("stock") or 0)
        fs_stock = int(it.get("flash_sale_stock") or 0)
        disc = str(it.get("discount") or "")
        img = str(it.get("image") or "")
        img_url = f"{cdn}/{img}" if img and not img.startswith("http") else img
        out.append(
            {
                "item_id": f"SHP_{iid}",
                "platform": "shopee",
                "name": name[:180],
                "price": price,
                "currency": cur,
                "category": cat_label,
                "traffic": f"Flash Sale {disc} (Stock {stock}/{fs_stock})" if fs_stock else f"Flash Sale {disc}",
                "stock": stock,
                "shop_name": "Shopee Mall" if it.get("is_shop_official") else ("Star Seller" if it.get("is_shop_preferred") else f"Shopee {cc}"),
                "image_urls": [img_url] if img_url else [],
                "url": f"{host}/product/{sid}/{iid}" if sid else host,
            }
        )

    if q_low and cat_id == 0 and q_low not in ("all", "semua"):
        toks = [t for t in re.split(r"[^a-z0-9]+", q_low) if len(t) >= 2]
        matched = [x for x in out if any(tok in x["name"].lower() for tok in toks)]
        if matched:
            return matched[:cap]
    return out[:cap]


def fetch_shopee_product_mfe(url: str, proxy_url: str = "") -> dict[str, Any] | None:
    s = _session(proxy_url)
    u = (url or "").strip()
    if any(t in urlparse(u).netloc.lower() for t in ("shp.ee", "s.shopee.", "shope.ee")):
        try:
            u = str(s.get(u, allow_redirects=True, timeout=15).url)
        except Exception:
            pass
    m = re.search(r"-i\.(\d+)\.(\d+)", u) or re.search(r"/(?:product|opaanlp)/(\d+)/(\d+)", u)
    if not m:
        return None
    sid, iid = m.group(1), m.group(2)
    dom = urlparse(u).netloc.lower().replace("www.", "")
    cc = next((code for k, code in _HOST_CC.items() if dom.endswith(k)), "ID")
    host, cur, alang, slang, cdn = MARKETS[cc]
    pdp = f"{host}/product/{sid}/{iid}"
    r = s.get(
        pdp,
        headers={
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "accept-language": alang,
            "x-api-source": "pc",
            "x-requested-with": "XMLHttpRequest",
            "x-shopee-language": slang,
        },
        timeout=25,
    )
    if r.status_code != 200:
        return None
    bm = _MFE_RE.search(r.text)
    if not bm:
        return None
    blob = json.loads(bm.group(1))
    init = blob.get("initialState") or {}
    cmap = (((init.get("DOMAIN_PDP") or {}).get("data") or {}).get("PDP_BFF_DATA") or {}).get("cachedMap") or {}
    item: dict[str, Any] = {}
    if isinstance(cmap, dict):
        ent = cmap.get(f"{sid}/{iid}") or next(iter(cmap.values()), None)
        if isinstance(ent, dict) and isinstance(ent.get("item"), dict):
            item = ent["item"]
    if not item:
        imap = (init.get("item") or {}).get("items") or {}
        item = imap.get(iid) or next(iter(imap.values()), {}) if isinstance(imap, dict) else {}
    title = str(item.get("title") or item.get("name") or "").strip()
    if not title:
        return None
    imgs = [f"{cdn}/{im}" if not str(im).startswith("http") else str(im) for im in (item.get("images") or []) if im][:8]
    cats = " > ".join(str(c.get("display_name") or "").strip() for c in (item.get("categories") or []) if isinstance(c, dict) and c.get("display_name"))
    return {
        "item_id": f"SHP_{iid}",
        "platform": "shopee",
        "name": title[:180],
        "brand": str(item.get("brand") or ""),
        "price": 0.0,
        "currency": str(item.get("currency") or cur).upper(),
        "category": cats,
        "description": str(item.get("description") or "")[:1500],
        "traffic": "Product MFE Metadata",
        "shop_name": f"Shopee {cc} (Shop {sid})",
        "image_urls": imgs,
        "url": pdp,
    }
