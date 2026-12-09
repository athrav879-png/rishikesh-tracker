from datetime import datetime
import json
import re
import urllib.parse
import urllib.request

PINCODE = "249201"

SEARCH_ITEMS = [
    {
        "name": "Apple iPhone 15 (128 GB) - Black",
        "image": "https://media-amazon.com",
        "details": "15.49 cm (6.1-inch) Super Retina XDR display | 48MP Main camera | A16 Bionic chip",
        "query": "Apple iPhone 15 128GB",
    },
    {
        "name": "boAt Airdopes 141 Bluetooth TWS Earbuds",
        "image": "https://media-amazon.com",
        "details": "42H Playtime | Low Latency Mode for Gaming | ENx Tech | IPX4 Water Resistance",
        "query": "boAt Airdopes 141",
    },
    {
        "name": "Philips HL7756/01 Mixer Grinder 750W",
        "image": "https://media-amazon.com",
        "details": "750W Turbo Motor | 3 Stainless Steel Jars | Advanced Air Ventilation System",
        "query": "Philips HL7756 750W Mixer Grinder",
    },
]


def fetch_live_prices(query):
  """Multiple Indian stores se live price check karne ke liye"""
  sites = [
      ("Amazon", "amazon.in"),
      ("Flipkart", "flipkart.com"),
      ("Croma", "croma.com"),
      ("Reliance Digital", "reliancedigital.in"),
      ("JioMart", "jiomart.com"),
  ]
  found = []
  headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

  for site_name, domain in sites:
    try:
      q = urllib.parse.quote(f"{query} {domain} price")
      req = urllib.request.Request(
          f"https://bing.com{q}", headers=headers
      )
      html = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", "ignore")
      matches = re.findall(r"(?:₹|Rs\.?)\s?([\d,]{3,7})", html)
      nums = [
          int(m.replace(",", ""))
          for m in matches
          if 300 <= int(m.replace(",", "")) <= 200000
      ]
      if nums:
        found.append({
            "site": site_name,
            "price": nums[0],
            "url": f"https://google.com{urllib.parse.quote(site_name + ' ' + query + ' 249201')}",
        })
    except:
      continue
  return found


def main():
  final_data = []
  for item in SEARCH_ITEMS:
    offers = fetch_live_prices(item["query"])

    # Agar cloud IP block hone se live search khali aaye, toh direct search links aur baseline comparison dikhayega
    if not offers:
      offers = [
          {
              "site": "Amazon (249201)",
              "price": 0,
              "url": f"https://amazon.in{urllib.parse.quote(item['query'])}",
          },
          {
              "site": "Flipkart (249201)",
              "price": 0,
              "url": f"https://flipkart.com{urllib.parse.quote(item['query'])}",
          },
          {
              "site": "JioMart (249201)",
              "price": 0,
              "url": f"https://jiomart.com{urllib.parse.quote(item['query'])}",
          },
      ]

    priced_offers = [o for o in offers if o["price"] > 0]
    if len(priced_offers) >= 2:
      prices = [o["price"] for o in priced_offers]
      diff = max(prices) - min(prices)
      best = min(priced_offers, key=lambda x: x["price"])
      best_site = best["site"]
      best_price = best["price"]
    elif len(priced_offers) == 1:
      diff = 0
      best_site = priced_offers[0]["site"]
      best_price = priced_offers[0]["price"]
    else:
      diff = 0
      best_site = "Live Check Ready"
      best_price = 0

    final_data.append({
        "query": item["name"],
        "image": item["image"],
        "details": item["details"],
        "offers": offers,
        "diff": diff,
        "best_site": best_site,
        "best_price": best_price,
        "updated": datetime.now().strftime("%d %b %Y, %I:%M %p"),
    })

  with open("data.json", "w") as f:
    json.dump(final_data, f, indent=2)


if __name__ == "__main__":
  main()
