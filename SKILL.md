---
name: inside-marketplace-scraper
description: >
  Free zero-login, zero-API-key marketplace product scraper skill for TikTok Shop Viral
  Yellow-Cart products, Shopee Flash Sale live deals (ID/SG/MY/TH/VN/PH/BR), and Shopee
  Product URL HD gallery/description extraction. Outputs clean JSON or CSV ready for
  affiliate research, spreadsheets, n8n, or Inside Affiliate Studio.
---

# Inside Marketplace Product Scraper Skill (No Login · Zero API Key)

## Setup
Install dependencies once inside the skill folder:
```bash
pip install -r requirements.txt
```

## Commands

1. **Discover Viral TikTok Shop Yellow-Cart Products (ID & Global):**
   ```bash
   python scraper_cli.py tiktok-shop "<keyword>" --region ID --limit 20 --json
   ```
   Returns real Yellow-Cart `product_id`, full product title, 800x800 HD product images, 3-level official categories, viral video view counts, and clickable TikTok video URLs.

2. **Pull Live Shopee Flash Sale Products (ID, SG, MY, TH, VN, PH, BR):**
   ```bash
   python scraper_cli.py shopee-flash --country ID --query all --limit 30 --csv flash_deals.csv
   ```
   Returns live sale price, original price, discount %, live stock, Mall/Star Seller status, and HD CDN image URLs.

3. **Extract HD Gallery & Grounded Specs from Any Shopee Product URL:**
   ```bash
   python scraper_cli.py shopee-url "https://shopee.co.id/product/<shop_id>/<item_id>" --json
   ```
   Uses Shopee's public server-rendered MFE metadata (`x-requested-with: XMLHttpRequest`) without cookies or login.

## Guardrails
- Strictly public OSINT data only: never requires user credentials or cookies, and never bypasses CAPTCHAs or login walls (Shopee error `90309999`).
- For full cloud runs across Amazon, eBay, Tokopedia, Shopify, and WooCommerce, use the Apify Actor at `https://apify.com/insideai`.
- For automated AI affiliate video production (Google Flow Modern + Meta Muse Video 2), see `https://insideai.online`.
