# New Year & mid-year sale – عروض السنة الجديدة وأوكازيون نص السنة (Jan 1 – 31 2027), website only

Owner (Jan 1 2027, handwritten list): 10% men's tracksuits; 15% kids' and women's tracksuits; 20% sweatshirts;
10% all toys (kids' toys + beach toys); 10% sneakers sizes 41, 42, 43. Last line of the note unreadable: not applied.
End date Jan 31 chosen by default (owner had not set one).

- Applied Jan 1 00:27 UTC: `plan.json` (149 products, 532 variants), 0 errors. price = offer, compareAt = old price
  (or the existing higher compare-at, for 13 variants already on sale). Originals in `originals.json`.
- Staff portal: 532 `website_price_holds` until 2027-01-31.
- Theme 167216709680: `sections/ny-strip.liquid` (strip on every page, until 1801432800 = Feb 1 00:00 Cairo),
  New Year hero's second button → /collections/sale.
- End: scheduled task "New Year sale end: restore prices" (2027-01-31T22:05Z) runs `apply.py restore`.
