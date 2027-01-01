"""New Year & mid-year sale (owner, Jan 1 2027). Builds plan.json / originals.json. Run from tools/woo_to_shopify."""
import json, re, sys
sys.path.insert(0, ".")
from sync import gql

Q = """query($q:String,$a:String){products(first:100,after:$a,query:$q){pageInfo{hasNextPage endCursor}
 nodes{id title tags status variants(first:100){nodes{id title price compareAtPrice selectedOptions{name value}}}}}}"""

def products(q):
    out, a = [], None
    while True:
        r = gql(Q, {"q": q, "a": a})["products"]
        out += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]: return out
        a = r["pageInfo"]["endCursor"]

def pct_for(p):
    t, tags = p["title"].lower(), set(p["tags"])
    cat = next((x for x in tags if x.startswith("cat:")), "")
    if cat == "cat:tracksuits":
        if "for:men" in tags: return 10, "men's tracksuit", None
        if "for:kids" in tags or "for:women" in tags: return 15, "kids'/women's tracksuit", None
        return None, "tracksuit without audience", None
    if re.search(r"sweatshirt|hoodie|hooded", t) and not re.search(r"sweatband|headband|tracksuit", t):
        return 20, "sweatshirt", None
    if cat in ("cat:toys", "cat:beach-toys"):
        return 10, "toy", None
    if cat == "cat:running-shoes":
        return 10, "sneakers 41-43", {"41", "42", "43"}
    return None, None, None

plan, originals, skipped = [], {}, []
for p in products("status:active"):
    pct, why, sizes = pct_for(p)
    if why and not pct: skipped.append((p["title"], why)); continue
    if not pct: continue
    for v in p["variants"]["nodes"]:
        if sizes and not any(o["value"].strip() in sizes for o in v["selectedOptions"]): continue
        price = float(v["price"])
        new = round(price * (100 - pct) / 100)
        if price < 5 or new < 5 or new >= price: skipped.append((f'{p["title"]} / {v["title"]}', "price")); continue
        plan.append({"product_id": p["id"], "product": p["title"], "variant_id": v["id"], "variant": v["title"], "pct": pct, "group": why,
                     "price": f"{new:.2f}", "compareAt": f"{price:.2f}"})
        originals[v["id"]] = {"product_id": p["id"], "price": v["price"], "compareAt": v["compareAtPrice"]}

d = "../../offers/2027-01-new-year/"
json.dump(plan, open(d + "plan.json", "w"), ensure_ascii=False, indent=1)
json.dump(originals, open(d + "originals.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
c = Counter(x["group"] for x in plan); pc = {g: len({x["product_id"] for x in plan if x["group"] == g}) for g in c}
for g in c: print(f"{g}: {pc[g]} products, {c[g]} variants")
print("already on sale (had compare-at):", sum(1 for o in originals.values() if o["compareAt"] and float(o["compareAt"]) > float(o["price"])))
print("skipped:", skipped[:15], len(skipped))
