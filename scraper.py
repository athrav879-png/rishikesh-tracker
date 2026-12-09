from datetime import datetime
import json
from playwright.sync_api import sync_playwright

PINCODE = "249201"

PRODUCTS = [
    {
        "name": "Apple iPhone 15 (128 GB)",
        "amazon": "https://www.amazon.in/dp/B0CHX1W1XY",
        "flipkart": "https://www.flipkart.com/apple-iphone-15-black-128-gb/p/itm6ac6485515ae4"
    }
]

def get_amazon_data(page, url):
    try:
        page.goto(url, timeout=60000)
        page.click("#nav-global-location-popover-link", timeout=5000)
        page.wait_for_selector("#GLUXZipUpdateInput", timeout=5000)
        page.fill("#GLUXZipUpdateInput", PINCODE)
        page.click("#GLUXZipUpdate")
        page.wait_for_timeout(3000)

        price_el = page.locator(".a-price-whole").first
        price = int(price_el.inner_text().replace(",", "").replace(".", "").strip()) if price_el.is_visible() else None

        delivery_text = page.locator("#deliveryBlockMessage").inner_text().lower()
        available = "cannot be delivered" not in delivery_text and "currently unavailable" not in delivery_text
        return {"price": price, "available": available, "url": url}
    except Exception:
        return {"price": None, "available": False, "url": url}

def get_flipkart_data(page, url):
    try:
        page.goto(url, timeout=60000)
        pin_box = page.locator("#pincodeInputId")
        if pin_box.is_visible():
            pin_box.fill(PINCODE)
            page.keyboard.press("Enter")
            page.wait_for_timeout(3000)

        price_el = page.locator("div:has-text('₹')").first
        raw_price = price_el.inner_text().split("\n")[0]
        digits = "".join(filter(str.isdigit, raw_price))
        price = int(digits) if digits else None

        body_text = page.inner_text("body").lower()
        available = "not deliverable" not in body_text and "out of stock" not in body_text
        return {"price": price, "available": available, "url": url}
    except Exception:
        return {"price": None, "available": False, "url": url}

def main():
    output = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()

        for item in PRODUCTS:
            amz = get_amazon_data(page, item["amazon"])
            flp = get_flipkart_data(page, item["flipkart"])

            valid_prices = [x["price"] for x in [amz, flp] if x["available"] and x["price"]]
            diff = (max(valid_prices) - min(valid_prices)) if len(valid_prices) == 2 else 0

            best = "N/A"
            if valid_prices:
                if amz["available"] and (not flp["available"] or (amz["price"] or 9999999) <= (flp["price"] or 9999999)):
                    best = "Amazon"
                else:
                    best = "Flipkart"

            output.append({
                "name": item["name"],
                "amazon": amz,
                "flipkart": flp,
                "diff": diff,
                "best": best,
                "updated": datetime.now().strftime("%d %b %Y, %I:%M %p")
            })
        browser.close()

    with open("data.json", "w") as f:
        json.dump(output, f, indent=2)

if __name__ == "__main__":
    main()
