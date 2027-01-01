"""Apply plan.json (price + compare-at) or restore originals.json. Run from tools/woo_to_shopify:
   python3 ../../offers/2027-01-new-year/apply.py apply|restore"""
import json, sys
from collections import defaultdict
sys.path.insert(0, ".")
from sync import gql, log
M = """mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}"""
d = "../../offers/2027-01-new-year/"
by = defaultdict(list)
if sys.argv[1] == "apply":
    for x in json.load(open(d + "plan.json")):
        by[x["product_id"]].append({"id": x["variant_id"], "price": x["price"], "compareAtPrice": x["compareAt"]})
else:
    for vid, x in json.load(open(d + "originals.json")).items():
        by[x["product_id"]].append({"id": vid, "price": x["price"], "compareAtPrice": x["compareAt"]})
errs = 0
for pid, vs in by.items():
    e = gql(M, {"p": pid, "v": vs})["productVariantsBulkUpdate"]["userErrors"]
    if e: errs += 1; log(f"{pid}: {e}")
log(f"{sys.argv[1]}: {len(by)} products, {sum(map(len, by.values()))} variants, {errs} with errors")
