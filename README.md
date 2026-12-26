# Inside Marketplace Product Scraper — Free AI Agent Skill (No Login · Zero API Key)

Free, standalone, MIT-licensed product discovery skill for **Claude Code, Antigravity, Codex, Hermes Agent**, and Python CLI users.

Extract real, public e-commerce product listings with **ZERO account login, ZERO cookies, and ZERO API keys**:
- **TikTok Shop Viral (Yellow-Cart):** Live `product_id`, full listing title, 800x800 HD images, 3-level official categories, viral video views, and clickable TikTok URLs.
- **Shopee Flash Sale (ID, SG, MY, TH, VN, PH, BR):** Live sale price, original price, discount %, live stock, Official Mall / Star Seller badges, and HD CDN images.
- **Shopee Product URL HD Extractor:** Paste any `shopee.*` product URL -> extracts full HD image gallery, grounded seller description, brand, categories, and variations via public server-rendered MFE data (never crosses Shopee's `90309999` login gate).

## Quick Install

```bash
pip install -r requirements.txt
```

## CLI Usage

```bash
# 1. TikTok Shop Viral Yellow-Cart Products (Zero Login)
python scraper_cli.py tiktok-shop "serum niacinamide" --limit 15 --csv tiktok_products.csv

# 2. Shopee Flash Sale Live Deals (ID / SG / MY / TH / VN / PH / BR)
python scraper_cli.py shopee-flash --country ID --query all --limit 25 --csv shopee_flash.csv

# 3. Extract HD Gallery & Description from Any Shopee Product URL
python scraper_cli.py shopee-url "https://shopee.co.id/product/785478590/44304244989" --json
```

## Install as AI Agent Skill
Copy `SKILL.md` into your agent's skill folder (e.g., `~/.agents/skills/inside-marketplace-scraper/SKILL.md` or `~/.claude/skills/inside-marketplace-scraper/SKILL.md`).

## Need Cloud Automation or Full AI Video Generation?
- **Apify Cloud Actor (1-Click No-Code + n8n + Amazon/eBay/Shopify/Tokopedia):** https://apify.com/insideai
- **Inside Affiliate Studio (Full Local AI Video Studio — Google Flow Modern + Meta Muse Video 2 + Auto-Publisher):** https://insideai.online

## License
MIT License — free for personal and commercial use. Public OSINT surfaces only; no login or anti-bot bypass.
