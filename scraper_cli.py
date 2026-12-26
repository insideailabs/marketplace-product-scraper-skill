#!/usr/bin/env python3
"""Standalone Free CLI — Inside Marketplace Product Scraper (Zero Login · Zero API Key)."""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import Any

from engines.shopee_public import discover_shopee_flash_sale, fetch_shopee_product_mfe
from engines.tiktok_shop_viral import discover_tiktok_shop_viral


def _to_csv(rows: list[dict[str, Any]]) -> str:
    cols = [
        "item_id",
        "platform",
        "name",
        "price",
        "currency",
        "category",
        "traffic",
        "shop_name",
        "primary_image",
        "url",
    ]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols)
    w.writeheader()
    for r in rows:
        imgs = r.get("image_urls") or []
        w.writerow(
            {
                "item_id": r.get("item_id", ""),
                "platform": r.get("platform", ""),
                "name": r.get("name", ""),
                "price": r.get("price", 0),
                "currency": r.get("currency", ""),
                "category": r.get("category", ""),
                "traffic": r.get("traffic", ""),
                "shop_name": r.get("shop_name", ""),
                "primary_image": imgs[0] if imgs else "",
                "url": r.get("url", ""),
            }
        )
    return buf.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="scraper_cli.py",
        description="Inside Marketplace Product Scraper (Zero Login · Zero API Key)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_tt = sub.add_parser("tiktok-shop", help="Scrape live TikTok Shop Yellow-Cart products from viral videos")
    p_tt.add_argument("keyword", help="Product keyword, e.g. 'serum niacinamide'")
    p_tt.add_argument("--region", default="ID", help="Default currency region (ID or US)")
    p_tt.add_argument("--limit", type=int, default=20)
    p_tt.add_argument("--proxy", default="")
    p_tt.add_argument("--csv", dest="csv_out", default="", help="Optional CSV output path")
    p_tt.add_argument("--json", dest="as_json", action="store_true")

    p_sf = sub.add_parser("shopee-flash", help="Scrape live Shopee Flash Sale deals (ID/SG/MY/TH/VN/PH/BR)")
    p_sf.add_argument("--country", default="ID", help="Market code: ID, SG, MY, TH, VN, PH, BR")
    p_sf.add_argument("--query", default="all", help="Category or keyword filter (default: all)")
    p_sf.add_argument("--limit", type=int, default=25)
    p_sf.add_argument("--proxy", default="")
    p_sf.add_argument("--csv", dest="csv_out", default="")
    p_sf.add_argument("--json", dest="as_json", action="store_true")

    p_su = sub.add_parser("shopee-url", help="Extract HD gallery & grounded description from any Shopee product URL")
    p_su.add_argument("url", help="Shopee product URL")
    p_su.add_argument("--proxy", default="")
    p_su.add_argument("--csv", dest="csv_out", default="")
    p_su.add_argument("--json", dest="as_json", action="store_true")

    args = parser.parse_args()
    rows: list[dict[str, Any]] = []

    if args.cmd == "tiktok-shop":
        rows = discover_tiktok_shop_viral(args.keyword, limit=args.limit, region=args.region, proxy_url=args.proxy)
    elif args.cmd == "shopee-flash":
        rows = discover_shopee_flash_sale(args.query, limit=args.limit, country=args.country, proxy_url=args.proxy)
    elif args.cmd == "shopee-url":
        item = fetch_shopee_product_mfe(args.url, proxy_url=args.proxy)
        if item:
            rows = [item]

    if args.csv_out:
        Path(args.csv_out).write_text(_to_csv(rows), encoding="utf-8")
        print(f"Saved {len(rows)} products to {args.csv_out}", file=sys.stderr)

    if args.as_json:
        print(json.dumps({"count": len(rows), "products": rows}, ensure_ascii=False, indent=2))
    else:
        print(f"Found {len(rows)} product(s):")
        for idx, r in enumerate(rows, 1):
            p_str = f"{r.get('currency', '')} {r.get('price', 0):,.0f}" if r.get("price") else "See listing"
            print(f" {idx:2d}. [{r.get('platform')}] {str(r.get('name'))[:72]} | {p_str} | {r.get('traffic', '')}")
            print(f"     URL: {r.get('url')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
