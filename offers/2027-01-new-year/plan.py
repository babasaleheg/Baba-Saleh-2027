"""New Year & mid-year sale from the owner's sheet (offers.xlsx, sheet "أسعار العرض"; packages not applied).
Matches website variants by item code. Website price = sheet's before-price → sheet's offer price;
otherwise the sheet's % off the website price, rounded to 5. Run from tools/woo_to_shopify."""
import json, sys, openpyxl
sys.path.insert(0, ".")
from sync import gql
d = "../../offers/2027-01-new-year/"
rows = [r for r in openpyxl.load_workbook(d + "offers.xlsx", data_only=True)["أسعار العرض"].iter_rows(min_row=2, values_only=True) if r[1]]
Q = """query($q:String,$a:String){productVariants(first:100,after:$a,query:$q){pageInfo{hasNextPage endCursor}
 nodes{id sku title price compareAtPrice product{id title status}}}}"""
def find(code):
    out, a = [], None
    while True:
        r = gql(Q, {"q": f"sku:{code} OR sku:*{code}*", "a": a})["productVariants"]
        out += [v for v in r["nodes"] if code in [s.strip() for s in (v["sku"] or "").split("#")]]
        if not r["pageInfo"]["hasNextPage"]: return out
        a = r["pageInfo"]["endCursor"]
plan, originals, notfound, adjusted = [], {}, [], []
cands = {}  # variant id -> (variant, [rows])
for row in rows:
    code = str(row[1])
    vs = [v for v in find(code) if v["product"]["status"] == "ACTIVE"]
    if not vs: notfound.append(f"{code} {row[2]}"); continue
    for v in vs: cands.setdefault(v["id"], (v, []))[1].append(row)
for vid, (v, rs) in cands.items():
    price = float(v["price"])
    exact = [r for r in rs if abs(price - float(r[3])) < 0.01]
    group, code, name, before, pct, after = (exact or rs)[0]
    code = str(code)
    if exact: new = float(after)
    else:
        new = 5 * round(price * (1 - float(pct)) / 5)
        adjusted.append(f'{code} {v["product"]["title"]} / {v["title"]}: website {price:g} (sheet {before}) -> {new:g}')
    if new < 5 or new >= price: continue
    cmp = max(price, float(v["compareAtPrice"] or 0))
    plan.append({"product_id": v["product"]["id"], "product": v["product"]["title"], "variant_id": vid, "variant": v["title"],
                 "code": code, "group": group, "pct": pct, "price": f"{new:.2f}", "compareAt": f"{cmp:.2f}"})
    originals[vid] = {"product_id": v["product"]["id"], "price": v["price"], "compareAt": v["compareAtPrice"]}
json.dump(plan, open(d + "plan.json", "w"), ensure_ascii=False, indent=1)
json.dump(originals, open(d + "originals.json", "w"), ensure_ascii=False, indent=1)
json.dump({"not_on_website": notfound, "price_differs": adjusted}, open(d + "report.json", "w"), ensure_ascii=False, indent=1)
print(len(rows), "codes;", len({x["code"] for x in plan}), "on website;", len({x["product_id"] for x in plan}), "products;", len(plan), "variants")
print("not on website:", len(notfound), "| price differs from sheet:", len(adjusted))
