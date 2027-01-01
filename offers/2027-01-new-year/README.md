# New Year & mid-year sale – عروض السنة الجديدة وأوكازيون نص السنة (Jan 1 – 31 2027), website only

Owner (Jan 1 2027, handwritten list): 10% men's tracksuits; 15% kids' and women's tracksuits; 20% sweatshirts;
10% all toys (kids' toys + beach toys); 10% sneakers sizes 41, 42, 43. Last line of the note unreadable: not applied.
End date Jan 31, confirmed by the owner Jan 1. The PDF (`offers.pdf`, 169 items) adds 354005 and 354205: neither is on the website.

- First version (Jan 1 00:27 UTC, from the handwritten note, files in `v1-note/`) was restored at 11:04 UTC when the
  owner sent the exact sheet `offers.xlsx` ("أسعار العرض"; the "الباكدجات" packages are NOT applied, owner's request).
- Applied Jan 1 11:07 UTC from the sheet: `plan.json` (103 products, 510 variants, 95 of 167 codes; 72 codes not on the
  website → `not_on_website.xlsx`), 0 errors. Sheet offer price when the website price equals the sheet's old price;
  otherwise the sheet's % off the website price rounded to 5 (`report.json`, 12 variants).
- Old note: `plan.json` (149 products, 532 variants), 0 errors. price = offer, compareAt = old price
  (or the existing higher compare-at, for 13 variants already on sale). Originals in `originals.json`.
- Staff portal: 510 `website_price_holds` until 2027-01-31.
- Theme 167216709680: `sections/ny-strip.liquid` (strip on every page, until 1801432800 = Feb 1 00:00 Cairo),
  New Year hero's second button → /collections/sale.
- End: scheduled task "New Year sale end: restore prices" (2027-01-31T22:05Z) runs `apply.py restore`.
