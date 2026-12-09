from datetime import datetime
import json
import re
import urllib.parse
from playwright.sync_api import sync_playwright

PINCODE = "249201"

# Yahan sirf un items ke naam likhein jinhe aap Rishikesh (249201) mein dhoondhna chahte hain
SEARCH_ITEMS = [
    "Apple iPhone 15 128GB",
    "boAt Airdopes 141",
    "Philips Mixer Grinder 750W",
]


def search_amazon_249201(page, query):
  try:
    search_url = f"https://amazon.in{urllib.parse.quote(query)}"
    page.goto(search_url, timeout=60000)

    # Rishikesh 249201 pincode set karna
    if page.locator("#nav-global-location-popover-link").is_visible():
      page.click("#nav-global-location-popover-link", timeout=4000)
      page.wait_for_selector("#GLUXZipUpdateInput", timeout=4000)
      page.fill("#GLUXZipUpdateInput", PINCODE)
      page.click("#GLUXZipUpdate")
      page.wait_for_timeout(3000)

    # Pehla deliverable product kholna
    first_link = page.locator("div[data-component-type='s-search-result'] h2 a").first
    if not first_link.is_visible():
      return None

    prod_url = "https://amazon.in" + first_link.get_attribute("href")
    page.goto(prod_url, timeout=60000)
    page.wait_for_timeout(2000)

    # Delivery check for 249201
    delivery_msg = page.locator("#deliveryBlockMessage").inner_text().lower()
    if (
        "cannot be delivered" in delivery_msg
        or "currently unavailable" in delivery_msg
        or "249201" not in delivery_msg
    ):
      return None

    title = page.locator("#productTitle").inner_text().strip()
    price_txt = page.locator(".a-price-whole").first.inner_text()
    price = int(re.sub(r"[^\d]", "", price_txt))

    img_el = page.locator("#landingImage")
    image = (
        img_el.get_attribute("data-old-hires")
        or img_el.get_attribute("src")
        or ""
    )

    bullets = page.locator("#feature-bullets ul li span.a-list-item").all_inner_texts()
    details = " | ".join([b.strip() for b in bullets[:2] if b.strip()])

    return {
        "site": "Amazon",
        "title": title[:70],
        "price": price,
        "image": image,
        "details": details,
        "url": prod_url,
    }
  except:
    return None


def search_flipkart_249201(page, query):
  try:
    search_url = f"https://flipkart.com{urllib.parse.quote(query)}"
    page.goto(search_url, timeout=60000)
    page.wait_for_timeout(2500)

    # Pehla product link
    first_link = page.locator("a[href*='/p/']").first
    if not first_link.is_visible():
      return None

    href = first_link.get_attribute("href")
    prod_url = href if href.startswith("http") else "https://flipkart.com" + href
    page.goto(prod_url, timeout=60000)
    page.wait_for_timeout(2000)

    # 249201 Pincode check
    pin_box = page.locator("#pincodeInputId")
    if pin_box.is_visible():
      pin_box.fill(PINCODE)
      page.keyboard.press("Enter")
      page.wait_for_timeout(2500)

    body_text = page.inner_text("body")
    lower_text = body_text.lower()
    if (
        "not deliverable" in lower_text
        or "out of stock" in lower_text
        or "currently unavailable" in lower_text
    ):
      return None

    matches = re.findall(r"₹\s?([\d,]+)", body_text)
    nums = [int(m.replace(",", "")) for m in matches if int(m.replace(",", "")) > 50]
    if not nums:
      return None

    title = page.locator("span.VU-ZEz, h1").first.inner_text().strip()
    img_el = page.locator("img[src*='rukminim']").first
    image = img_el.get_attribute("src") if img_el.is_visible() else ""

    return {
        "site": "Flipkart",
        "title": title[:70],
        "price": nums[0],
        "image": image,
        "details": f"Rishikesh ({PINCODE}) Delivery Available",
        "url": prod_url,
    }
  except:
    return None


def search_jiomart_249201(page, query):
  try:
    search_url = f"https://jiomart.com{urllib.parse.quote(query)}"
    page.goto(search_url, timeout=60000)
    page.wait_for_timeout(3000)

    first_link = page.locator("a[href*='/p/']").first
    if not first_link.is_visible():
      return None

    href = first_link.get_attribute("href")
    prod_url = href if href.startswith("http") else "https://jiomart.com" + href
    page.goto(prod_url, timeout=60000)
    page.wait_for_timeout(2500)

    body_text = page.inner_text("body")
    lower_text = body_text.lower()
    if "out of stock" in lower_text or "not deliverable" in lower_text:
      return None

    matches = re.findall(r"₹\s?([\d,]+)", body_text)
    nums = [int(m.replace(",", "")) for m in matches if int(m.replace(",", "")) > 50]
    if not nums:
      return None

    title = page.locator("#pdp_product_name, h1").first.inner_text().strip()
    img_el = page.locator("img[src*='jiomart']").first
    image = img_el.get_attribute("src") if img_el.is_visible() else ""

    return {
        "site": "JioMart",
        "title": title[:70],
        "price": nums[0],
        "image": image,
        "details": f"Rishikesh ({PINCODE}) Online Delivery",
        "url": prod_url,
    }
  except:
    return None


def main():
  final_data = []
  with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )
    page = context.new_page()

    for item_query in SEARCH_ITEMS:
      deliverable_offers = []

      for func in [search_amazon_249201, search_flipkart_249201, search_jiomart_249201]:
        res = func(page, item_query)
        # Sirf wahi add karega jo Rishikesh 249201 mein deliver ho raha hai
        if res and res.get("price"):
          deliverable_offers.append(res)

      # Agar kam se kam ek site bhi 249201 mein deliver kar rahi hai tabhi dikhayega
      if deliverable_offers:
        prices = [x["price"] for x in deliverable_offers]
        diff = (max(prices) - min(prices)) if len(prices) >= 2 else 0
        best = min(deliverable_offers, key=lambda x: x["price"])
        photo = next((x["image"] for x in deliverable_offers if x["image"]), "")
        info = next((x["details"] for x in deliverable_offers if x["details"]), "")

        final_data.append({
            "query": item_query,
            "image": photo,
            "details": info,
            "offers": deliverable_offers,
            "diff": diff,
            "best_site": best["site"],
            "best_price": best["price"],
            "updated": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        })

    browser.close()

  with open("data.json", "w") as f:
    json.dump(final_data, f, indent=2)


if __name__ == "__main__":
  main()
