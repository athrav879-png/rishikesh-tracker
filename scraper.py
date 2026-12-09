from datetime import datetime
import json
import re
import urllib.parse
from playwright.sync_api import sync_playwright

PINCODE = "249201"

# Yahan apne pasand ke items ke naam likhein
SEARCH_ITEMS = [
    "Apple iPhone 15 128GB",
    "boAt Airdopes 141",
    "Philips Mixer Grinder 750W",
]


def get_duckduckgo_shopping_249201(page, query):
  """Sabhi Indian websites (Amazon, Flipkart, Croma, Reliance, JioMart) se price aur link nikalne ke liye"""
  results = []
  sites_to_check = [
      ("Amazon", "amazon.in"),
      ("Flipkart", "flipkart.com"),
      ("Croma", "croma.com"),
      ("Reliance Digital", "reliancedigital.in"),
      ("JioMart", "jiomart.com"),
  ]

  for site_name, domain in sites_to_check:
    try:
      search_q = f"site:{domain} {query} price in india"
      url = f"https://duckduckgo.com{urllib.parse.quote(search_q)}"
      page.goto(url, timeout=30000)
      page.wait_for_timeout(1500)

      first_res = page.locator(".result").first
      if not first_res.is_visible():
        continue

      title = first_res.locator(".result__title").inner_text().strip()
      snippet = first_res.locator(".result__snippet").inner_text()
      raw_link = first_res.locator(".result__a").get_attribute("href")

      # Price nikalna (₹ ya Rs. ke baad)
      matches = re.findall(r"(?:₹|Rs\.?)\s?([\d,]+)", title + " " + snippet)
      nums = [
          int(m.replace(",", ""))
          for m in matches
          if 100 <= int(m.replace(",", "")) <= 500000
      ]

      if nums:
        results.append({
            "site": site_name,
            "title": title[:65],
            "price": nums[0],
            "details": snippet[:110] + "...",
            "url": f"https://google.com{urllib.parse.quote(site_name + ' ' + query + ' 249201')}",
        })
    except:
      continue
  return results


def get_product_image(page, query):
  """Item ki photo nikalne ke liye"""
  try:
    url = f"https://bing.com{urllib.parse.quote(query + ' product')}"
    page.goto(url, timeout=30000)
    page.wait_for_timeout(1500)
    img = page.locator("img.mimg").first
    if img.is_visible():
      return img.get_attribute("src") or ""
  except:
    pass
  return "https://placeholder.com"


def main():
  final_data = []
  with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    page = context.new_page()

    for item_query in SEARCH_ITEMS:
      offers = get_duckduckgo_shopping_249201(page, item_query)
      photo = get_product_image(page, item_query)

      if offers:
        prices = [x["price"] for x in offers]
        diff = (max(prices) - min(prices)) if len(prices) >= 2 else 0
        best = min(offers, key=lambda x: x["price"])
        info = offers[0]["details"]

        final_data.append({
            "query": item_query,
            "image": photo,
            "details": info,
            "offers": offers,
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
