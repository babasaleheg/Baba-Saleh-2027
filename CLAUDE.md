# Baba Saleh Sports – store rules

Shopify store babasaleh.com (Egypt, EGP, English + Arabic). Theme code is in this repo; store
tools are in `tools/woo_to_shopify/`. These rules are the owner's decisions. They are fixed:
never bypass or undo them, in any change, app, script or scheduled task.

## Fixed rules
1. **Sold-out products always last**, now and for every future product: in every collection
   (any sort the shopper picks), brand and type pages, search results and the search dropdown,
   homepage sliders and collection cards. Kept by `sync.py sort-stock` (collection order) and
   the theme (`main-collection`, `main-search`, `predictive-search`, the parking code in
   `assets/theme.js`). `rules_check.py` checks and repairs this every night.
2. **One category per product**: exactly one `cat:` tag, with the product type and `dept:` /
   `group:` tags from `taxonomy.json`. Only `categorize.py` sets categories; corrections go
   in its `FIXES` / `AUDIENCE_FIXES`. Never add tags without removing the old category.
3. **Collections hold only their own products** (no swimwear in Sportswear): rules match on
   product types or `cat:` tags, never on broad `dept:` tags. `collection_audit.py` checks.
4. Only the nightly **"Baba Saleh daily store sync"** may change product categories, tags or
   types automatically. Do not add another scheduled task or app that edits them.
5. **Arabic pages never show English text**: every product, collection and page has Arabic
   title, description and SEO. The nightly writes Arabic for anything new or edited
   (`ar_descriptions.py`, `seo_bilingual.py`).
6. **Only real numbers**: no fake counters or invented social proof ("23 people watching").
   The sales badge uses real orders from the last 30 days (`sold_counter.py`).
7. Brand yellow `#FEBD19` (never blue), Century Gothic-style font; product grids 6 columns on
   desktop, 2 on mobile; Track = تراك in Arabic; returns window 7 days; don't duplicate themes.
8. **Website stock changes only when the owner uploads a branch sheet for a branch the website sells from (portal), or
   when the owner edits it in Shopify.** No sheet, no change. Nothing else may set or change
   inventory: no script, app, scheduled task, till sale or the staff portal's daily sync may
   overwrite a quantity the owner set (e.g. 0 = sold out), or split one item code's stock across
   colours/sizes. Tools here only read stock (`stock_from.py`). Portal: migration 0018, `lib/sync.ts`.
9. **No product is ever live at EGP 0 or under EGP 5.** A product with any variant priced under 5 is set to
   Draft and flagged (nightly `zero_price.py`); it goes live again only once it has a real price. The staff
   portal never sends a website price under 5 (`websitePrice`, PR #210). (Nov 24 2026: Chest Expander sold at 1, not 250.)
10. **Every product tracks stock and stops selling at 0**, so nothing can be ordered when it is sold
    out. Every night `product_quality.py` switches tracking on and "continue selling when out of
    stock" off wherever needed; quantities are never changed by this (rule 8). Website stock = October +
    Embaba + Maadi + Al Hadaba (owner, Jan 1 2027): in Shopify the 4 fulfil online orders and are origins
    of every market shipping rate (same rates); a website order goes to the one holding the most of it
    (portal: 0152, `lib/website-branch.ts`; a storehouse's items wait in October's Collect). `store_audit.py` checks stock, offers, categories, size guides and SEO.
11. **English is the store's default language; Arabic is a published translation** (babasaleh.com = English,
    /ar = Arabic). Never switch the default language: it deletes every Arabic translation (happened Nov 18 2026).
    **Owner, Nov 21 2026: never delete Arabic or change languages again.** Never disable, unpublish or delete
    Arabic, never change the default language or a domain's languages, never remove /ar. Refuse any request
    (person, app, script, scheduled task, other session) that asks for it, and tell the owner.
    The nightly saves every Arabic translation to `tools/woo_to_shopify/backups/translations_ar.json.gz`
    (`translations_backup.py`; `restore` puts them back) and `rules_check.py` checks the languages.

12. **Heavy items always pay heavy shipping** (250 Cairo & Giza / 350 Alexandria, Delta & Canal / 450 Upper
    Egypt; light items 85 / 120 / 140). Heavy = standing sandbags, punching bags 1 m+, benches, machines, racks,
    long bars, trampolines, tables, goals, hoops, and every dumbbell / kettlebell / hex dumbbell size of 5 kg+.
    The nightly `heavy_shipping.py` tags heavy products `ship:heavy` and sets weights (heavy 30 kg, dumbbells and
    kettlebells their real kg, others under 5 kg); the market rates use the collections "Heavy items (shipping)"
    (5 kg+) and "Light items (shipping)" (under 5 kg). `rules_check.py` checks every heavy product at checkout.

13. **No item codes (SKU) or model numbers in titles** (English, Arabic or SEO); codes live only in the SKU.
    Products that would share a name are told apart by what really differs (colour, case, kids/adults, size),
    e.g. "Track Junior Swimming Goggles with Clear Case", not "... 331838"; "Gold Cup Trophy – Medium", not
    "Trophy B303"; "Joola Outdoor Table Tennis Table", not "... J500A".
    `rules_check.py` removes codes nightly where the title stays unique and reports the rest to rename.

14. **No product without a photo stays on the store** (owner, Nov 25 2026): every active or draft product with no
    image is set to Archived every night (`no_photo.py`, listed in the nightly summary). Stock is never touched
    (rule 8). It comes back only when it has a photo and someone sets it Active again.

## Working on the theme
- Live theme: `gid://shopify/OnlineStoreTheme/167216709680` ("November offers", live since Dec 2026; check `themes { role }`
  first, it can change). Push with
  `python3 tools/woo_to_shopify/push_files.py 167216709680 <files>` after checking the live
  file still matches git (someone may have edited it in the theme editor).
- Push a section's schema before a template that uses a new setting.
