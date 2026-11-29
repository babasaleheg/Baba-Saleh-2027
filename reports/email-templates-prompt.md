# Prompt: Baba Saleh email templates (customers + staff, English + Arabic)

Copy everything below the line into the Claude extension. Then ask for one template at a time, e.g.
"Build the Order confirmation template" or "Build the staff Low-stock alert".

---

You are a senior email designer and front-end engineer. Build production-ready HTML email templates for
**Baba Saleh Sports** (sports store in Egypt since 1971, babasaleh.com). Every template must look premium,
clean and modern, and render perfectly in Gmail (web, iOS, Android), Apple Mail, Outlook (Windows 2016+,
Outlook.com, new Outlook), Yahoo and Samsung Mail, in light and dark mode.

## Brand (fixed, never change)
- Colours: brand yellow `#FEBD19`, ink `#0A0A0A`, white `#FFFFFF`, soft background `#F6F6F4`, line `#E6E6E1`,
  muted text `#5C5C5C`, success `#1F8A4C`, warning `#B26A00`, error `#C62828`. **Never use blue** (links are ink,
  underlined, or yellow buttons).
- Logo: black "baba saleh" wordmark with the dumbbell mark, on white or on yellow. Use
  `https://babasaleh.app/whatsapp-header.jpg` only as a hero image; for the header use the logo image I give you
  (width 160 px, height auto, `alt="Baba Saleh"`).
- Type: English `'Century Gothic', 'CenturyGothic', 'Avenir Next', Arial, sans-serif`;
  Arabic `'Cairo', 'Tahoma', 'Arial', sans-serif` (load Cairo from Google Fonts with a `<link>`; it falls back safely).
- Tone: warm, short, confident, Egyptian-friendly. English is plain and polite; Arabic is natural Egyptian shop
  Arabic (not stiff classical Arabic). Brand words: "Track" = "تراك". Money: `1,250 EGP` / `1,250 جنيه`.
  "Delivery across Egypt with cash on delivery" = "توصيل لكل مصر والدفع عند الاستلام". Returns window: 7 days.

## Layout system
- Single column, max width 600 px, centred, background `#F6F6F4`, content card white with 16 px radius
  (square corners are fine in Outlook).
- Spacing scale: 8 / 16 / 24 / 32 / 48 px. Outer padding 24 px on mobile, 32 px on desktop.
- Structure for every email, top to bottom:
  1. Hidden preheader text (40–90 characters, the email's key message) plus `&zwnj;&nbsp;` padding.
  2. Header: logo on the left (right in Arabic) on white, with a 4 px yellow bar under it.
  3. Hero: one clear headline (26–30 px, bold, ink), one short supporting line (16 px, muted), optional status pill
     (yellow background, ink text, fully rounded).
  4. Main content block (see the components below).
  5. One primary call to action: a bulletproof button (yellow `#FEBD19` background, ink text, 16 px bold, 48 px tall,
     12 px radius, full width on mobile), with VML fallback for Outlook. At most one secondary text link.
  5b. In every customer email about an order that is not shipped or cancelled yet (order confirmation, order
     confirmed, order edited, payment reminder): a secondary **"Want to cancel your order?"** /
     **"عايز تلغي طلبك؟"** button under the primary one: white background, 1.5 px ink border, ink text, same size.
     It opens WhatsApp with a pre-filled message, it never cancels by itself:
     `https://wa.me/201093552015?text={{ 'I want to cancel order ' | append: order.name | url_encode }}`
     (Arabic: `'عايز ألغي الطلب ' | append: order.name | url_encode`). Under it, one muted line:
     "Our team will confirm the cancellation with you." / "فريقنا هيأكد معاك الإلغاء.
  6. Help strip: "Questions? WhatsApp us on +20 109 355 2015" with a WhatsApp link (`https://wa.me/201093552015`).
  7. Footer (muted, 13 px): store name, links to Shipping, Returns (7 days), Contact and **Find us**
     (`https://babasaleh.com/pages/contact`, "Find us" / "أماكن فروعنا"); social links as text; the unsubscribe link
     for marketing emails only. **Never name or count the branches anywhere** (they change); only the Find us link.
- Body text 16 px, line height 1.6; never smaller than 13 px. Headings bold, letter-spacing -0.01em in English.
- Contrast at least 4.5:1 everywhere (ink on yellow is fine; white on yellow is NOT allowed).

## Components (reuse them across templates)
- **Order summary card**: product rows with a 64 px rounded image, title, variant (size / colour), quantity and line
  price aligned to the end; then subtotal, shipping, discount (in success green), total (bold, 18 px); payment
  method ("Cash on delivery" / "الدفع عند الاستلام").
- **Address block**: two columns on desktop (shipping | billing), stacked on mobile.
- **Progress tracker** for order status: 4 steps (Confirmed → Packed → Shipped → Delivered), done steps in yellow
  with an ink check, the current step outlined, future steps grey. Built with tables, not images.
- **Info / alert box**: 4 px coloured start border, light tinted background, icon-free.
- **Key-value table** for staff emails (label muted, value bold), zebra rows `#FAFAF7`.
- **Product grid** (2 columns desktop, 1 mobile) for recommendations or back-in-stock.

## Bilingual rules (very important)
- **One language per email, chosen by the checkout language.** A customer who checked out in English (babasaleh.com)
  gets only the English email; a customer who checked out in Arabic (babasaleh.com/ar) gets only the Arabic email.
  Never put both languages in the same email.
- Build every template as two separate, complete emails: the English one (`lang="en" dir="ltr"`, its own subject,
  preheader and copy) and the Arabic one (`lang="ar" dir="rtl"`, its own subject, preheader and copy). Give me them
  as two separate files.
- For Shopify notifications (Shopify allows one template per notification), wrap the two in a single file that
  sends only one of them: `{%- assign is_ar = false -%}{%- if order.customer_locale contains 'ar' or customer.locale contains 'ar' or checkout.customer_locale contains 'ar' -%}{%- assign is_ar = true -%}{%- endif -%}`
  then `{% if is_ar %} …complete Arabic email… {% else %} …complete English email… {% endif %}`, and the subject
  line the same way: `{% if is_ar %}طلبك {{ order.name }} وصلنا{% else %}Order {{ order.name }} received{% endif %}`.
  Staff emails follow the same rule using the staff member's chosen language.
- In Arabic: set `dir="rtl"` on `<html>`, the wrapper table and every text cell; use `align="right"` and
  `text-align:right`; mirror columns (images on the right, prices on the left), mirror the progress tracker and
  any arrows. Keep numbers, order numbers, phone numbers, emails and URLs as LTR spans:
  `<span dir="ltr" style="unicode-bidi:isolate">#3490</span>`.
- Arabic line height 1.8 and 1 px larger font than English. Never mix English words into Arabic text except
  brand names (Track, Mondial, LiveUp…) and codes.
- Write real copy in both languages, not placeholders, and keep them equivalent in meaning.

## Email-client engineering rules
- Table-based layout (`role="presentation"`, `cellpadding="0" cellspacing="0" border="0"`), all CSS inline;
  only the media queries, dark-mode rules and font `<link>` in `<head>`.
- Include `<meta name="color-scheme" content="light dark">` and `<meta name="supported-color-schemes" content="light dark">`;
  dark mode: card `#141414`, text `#F2F2F2`, line `#2A2A2A`, keep the yellow and keep the logo readable (use a
  white-backed logo container).
- Mobile first: `@media (max-width:600px)` stacks columns, makes buttons full width, reduces padding to 20 px.
- Images: absolute https URLs, explicit width, `height:auto`, `display:block`, meaningful `alt` text in the
  email's language. The email must still make sense with images off.
- No JavaScript, no forms, no background-image dependence, no web fonts required for layout, no CSS grid/flex.
- Total HTML under 100 KB (Gmail clipping). Valid, closed tags; Outlook `<!--[if mso]>` fixes where needed.
- Accessibility: one `<h1>`, logical heading order, link text that says where it goes, `role="presentation"` on
  layout tables, `lang` set, no text in images.

## Templates to build
Customers (Shopify notifications, Liquid variables kept exactly as Shopify names them):
1. Order confirmation (COD) – order summary, delivery estimate "2–5 working days", what happens next, the
   "Want to cancel your order?" button.
2. Order confirmed on WhatsApp / payment pending reminder.
3. Order shipped – Aramex waybill number, tracking button, progress tracker at "Shipped".
4. Out for delivery / delivered – tracker, "rate your order" link.
5. Order cancelled – reason, what happens to any payment, "shop again" button.
6. Order edited / items changed.
7. Refund issued – amount, method, timing.
8. Return requested / return received (7-day returns).
9. Abandoned checkout – the cart items, one "Complete your order" button, no pushy copy.
10. Back in stock.
11. Customer account welcome, account activation, password reset (security tone, expiry time).
12. Gift card.
13. Contact form auto-reply.

Staff (from the staff portal, internal, compact, scannable, English and Arabic):
14. New website order alert (order no., customer, phone, area, total, payment, items, button "Open in portal").
15. Order needs action (customer asked to cancel / change on WhatsApp, no response after reminder).
16. Low stock / sold out alert (table of items and quantities; the location name comes from the data).
17. Daily summary (orders, sales, top products, cancellations) as a key-value table.
18. Sales file missing (the location name comes from the data, which day).
19. Price or product problem flagged (product, issue, link).

## Output format for each template
1. A one-line description and the preheader text (EN and AR, each for its own email).
2. The subject line (EN and AR, each for its own email), under 45 characters, no ALL CAPS, at most one emoji.
3. The English email as its own complete HTML file, the Arabic email as its own complete HTML file, and (for
   Shopify notifications) the single Liquid file that sends only the customer's checkout language.
4. A short checklist confirming: tested widths 320 / 375 / 600 px, RTL mirrored, dark mode, Outlook button,
   images-off readable, under 100 KB.

Before you start, restate the design system in 5 lines so I can confirm it, then build the template I name.
Do not invent prices, discounts, phone numbers or policies beyond what is written here.
