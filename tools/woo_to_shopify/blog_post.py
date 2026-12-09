"""Publish one bilingual article to the Health & Fitness blog.

    python3 blog_post.py post.json          # create (or update, if the handle exists) and publish
    python3 blog_post.py --list             # topics already published (blog_posts.json)

post.json:
{
  "handle": "winter-home-workout",
  "topic": "Home Workouts",                     # the only plain tag = topic chip on the blog
  "products": ["yoga-mat", "counter-jump-rope"],  # product handles: "Shop this article" + {{p:handle}} cards
  "image_product": "yoga-mat",                  # hero image comes from this product's photo
  "en": {"title", "summary", "body", "meta_title", "meta_description", "image_alt"},
  "ar": {same keys}
}

In the body, a line {{p:handle}} becomes a product card (photo, name, link) in the right language.
Only products that are active and in stock are used. The script never edits products or stock.
"""
import datetime, json, os, re, sys

from seo_bilingual import register, resources_by_id
from sync import gql, log

BLOG = "gid://shopify/Blog/109765427248"
HERE = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(HERE, "blog_posts.json")

PRODUCT = """query($q:String!){products(first:1,query:$q){nodes{id handle title status totalInventory
  featuredMedia{preview{image{url altText}}}
  translations(locale:"ar"){key value}}}}"""
FIND = """query($q:String!){articles(first:1,query:$q){nodes{id handle blog{id}}}}"""
CREATE = """mutation($a:ArticleCreateInput!){articleCreate(article:$a){article{id handle} userErrors{field message}}}"""
UPDATE = """mutation($id:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$id,article:$a){article{id handle} userErrors{field message}}}"""


def product(handle):
    nodes = gql(PRODUCT, {"q": f"handle:{handle}"})["products"]["nodes"]
    p = nodes[0] if nodes and nodes[0]["handle"] == handle else None
    if not p:
        sys.exit(f"product not found: {handle}")
    if p["status"] != "ACTIVE" or (p["totalInventory"] or 0) <= 0:
        sys.exit(f"product not active / in stock: {handle}")
    img = ((p.get("featuredMedia") or {}).get("preview") or {}).get("image")
    if not img:
        sys.exit(f"product has no photo: {handle}")
    ar_title = next((t["value"] for t in p["translations"] if t["key"] == "title"), p["title"])
    return {"handle": handle, "title": p["title"], "ar_title": ar_title, "img": img["url"]}


def card(p, ar):
    url = ("/ar" if ar else "") + f"/products/{p['handle']}"
    name = p["ar_title"] if ar else p["title"]
    cta = "شوف المنتج ←" if ar else "View product →"
    src = p["img"] + ("&" if "?" in p["img"] else "?") + "width=400"
    return (f'<a class="bj-product" href="{url}"><img src="{src}" alt="{name}" width="400" height="400" loading="lazy">'
            f'<p><strong>{name}</strong><span>{cta}</span></p></a>')


def render(body, prods, ar):
    def sub(m):
        h = m.group(1).strip()
        if h not in prods:
            sys.exit(f"{{{{p:{h}}}}} used in the body but not listed in products")
        return card(prods[h], ar)
    return re.sub(r"\{\{\s*p:([\w-]+)\s*\}\}", sub, body)


def main(path):
    post = json.load(open(path, encoding="utf-8"))
    en, ar = post["en"], post["ar"]
    topics = open(os.path.join(HERE, "../../snippets/blog-topic.liquid"), encoding="utf-8").read()
    if f"when '{post['topic']}'" not in topics:
        sys.exit(f"topic {post['topic']!r} has no Arabic label in snippets/blog-topic.liquid: add it and push the snippet first")
    handles = list(dict.fromkeys(post["products"] + [post["image_product"]]))
    prods = {h: product(h) for h in handles}
    # One topic tag only: Shopify sorts tags, and the theme shows the first plain tag as the article's topic
    tags = [post["topic"]] + [f"shop:{h}" for h in post["products"]]

    fields = {
        "title": en["title"],
        "handle": post["handle"],
        "body": render(en["body"], prods, False),
        "summary": f"<p>{en['summary']}</p>",
        "tags": tags,
        "image": {"url": prods[post["image_product"]]["img"], "altText": en["image_alt"]},
        "isPublished": True,
        "author": {"name": "Baba Saleh"},
        "metafields": [
            {"namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": en["meta_title"]},
            {"namespace": "global", "key": "description_tag", "type": "multi_line_text_field", "value": en["meta_description"]},
        ],
    }
    found = [a for a in gql(FIND, {"q": f"handle:{post['handle']}"})["articles"]["nodes"] if a["blog"]["id"] == BLOG]
    if found:
        fields.pop("isPublished")
        r = gql(UPDATE, {"id": found[0]["id"], "a": fields})["articleUpdate"]
    else:
        fields["blogId"] = BLOG
        fields["publishDate"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        r = gql(CREATE, {"a": fields})["articleCreate"]
    if r["userErrors"]:
        sys.exit(f"article failed: {r['userErrors']}")
    aid = r["article"]["id"]
    log("article", "updated" if found else "created", r["article"]["handle"])

    # Arabic (rule 5: Arabic pages never show English)
    res = resources_by_id([aid])[aid]
    log("ARTICLE translatable keys:", sorted(res["content"]))
    values = {
        "title": ar["title"],
        "body_html": render(ar["body"], prods, True),
        "summary_html": f"<p>{ar['summary']}</p>",
        "meta_title": ar["meta_title"],
        "meta_description": ar["meta_description"],
    }
    stats = {"ar_fields": 0}
    register(aid, res, values, stats, force=tuple(values))
    missing = [k for k in values if k not in res["content"]]
    log("arabic fields", stats["ar_fields"], "missing keys:", missing or "none")

    done = json.load(open(LOG_FILE, encoding="utf-8")) if os.path.exists(LOG_FILE) else []
    done = [d for d in done if d["handle"] != post["handle"]] + [{
        "date": datetime.date.today().isoformat(), "handle": post["handle"], "topic": post["topic"],
        "title": en["title"], "products": post["products"],
    }]
    json.dump(done, open(LOG_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"https://babasaleh.com/blogs/health-fitness/{r['article']['handle']}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--list"]:
        for d in json.load(open(LOG_FILE, encoding="utf-8")) if os.path.exists(LOG_FILE) else []:
            print(d["date"], d["topic"], "|", d["title"])
    else:
        main(sys.argv[1])
