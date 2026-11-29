"""Arabic copies of the new bilingual email templates (runs nightly in daily.sh; safe any time).

The new Shopify notification templates hold both languages in one file (they pick English or Arabic by
the customer's checkout language with `is_ar`). Shopify also keeps a separate Arabic version of every
email, which Arabic customers receive, so after each template is finished the same file must be copied
into its Arabic version. This does that: for every email template whose English text contains the
`is_ar` switch, the Arabic subject and body are set to exactly the English ones when they differ.
Templates without the switch are never touched. Nothing Arabic is deleted (rule 11): the Arabic text
it replaces is saved first in backups/email_templates/.

    python3 email_templates_sync.py            # copy where needed
    python3 email_templates_sync.py --dry-run
"""
import json, os, sys, time

from sync import gql, log

DRY = "--dry-run" in sys.argv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups", "email_templates")
Q = """query($a: String) { translatableResources(first: 50, after: $a, resourceType: EMAIL_TEMPLATE) {
  pageInfo { hasNextPage endCursor } nodes { resourceId translatableContent { key value digest }
  translations(locale: "ar") { key value outdated } } } }"""
REG = """mutation($id: ID!, $t: [TranslationInput!]!) { translationsRegister(resourceId: $id, translations: $t) { userErrors { message } } }"""


def main():
    nodes, after = [], None
    while True:
        page = gql(Q, {"a": after})["translatableResources"]
        nodes += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]
    copied, bilingual = [], 0
    for n in nodes:
        en = {c["key"]: c for c in n["translatableContent"]}
        if "is_ar" not in ((en.get("body_html") or {}).get("value") or ""):
            continue
        bilingual += 1
        ar = {t["key"]: t for t in n["translations"]}
        todo = [k for k, c in en.items() if c["value"] and (ar.get(k, {}).get("value") != c["value"] or ar.get(k, {}).get("outdated"))]
        if not todo:
            continue
        name = n["resourceId"].split("/")[-1]
        if not DRY:
            os.makedirs(OUT, exist_ok=True)
            stamp = time.strftime("%Y-%m-%d")
            json.dump({"resourceId": n["resourceId"], "ar": n["translations"]},
                      open(os.path.join(OUT, f"{name}_ar_before_{stamp}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            errs = gql(REG, {"id": n["resourceId"], "t": [{"locale": "ar", "key": k, "value": en[k]["value"], "translatableContentDigest": en[k]["digest"]} for k in todo]})["translationsRegister"]["userErrors"]
            if errs:
                log("email template", name, "not copied:", errs)
                continue
        subject = (en.get("title") or {}).get("value", "")[:60]
        copied.append(f"{name} ({subject})")
        log(f"{'would copy' if DRY else 'copied'} to Arabic: email template {name} [{', '.join(todo)}]")
    log(f"email-templates {{'bilingual': {bilingual}, 'copied to Arabic': {len(copied)}}}")


if __name__ == "__main__":
    main()
