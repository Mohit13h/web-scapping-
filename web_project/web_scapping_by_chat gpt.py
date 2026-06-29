from bs4 import BeautifulSoup
import requests
import pandas as pd
import time
from excel_exporter import save_to_excel
from urllib.parse import urljoin

home_url = "https://web-scraping.dev"
products_url = home_url + "/products"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

data = []
visited = set()

while True:

    if products_url in visited:
        print(f"Already visited: {products_url}")
        break

    visited.add(products_url)

    print(f"\nScraping: {products_url}")

    response = requests.get(products_url, headers=headers, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")

    products = soup.select("div.row.product")

    print(f"Products found: {len(products)}")

    if not products:
        print("No more products found.")
        break

    for product in products:

        title_tag = product.select_one("div.col-8.description h3.mb-0 a")
        price_tag = product.select_one("div.col-2.price-wrap div.price")

        if not title_tag or not price_tag:
            continue

        title = title_tag.get_text(strip=True)

        price = float(price_tag.get_text(strip=True))

        product_link = urljoin(home_url, title_tag["href"])

        data.append({
            "title": title,
            "price": price,
            "link": product_link
        })

    paging = soup.select_one("div.paging")

    next_btn = None

    if paging:

        links = paging.find_all("a")

        current_page = int(products_url.split("page=")[-1]) if "page=" in products_url else 1

        for a in links:

            href = a.get("href")

            if href and "page=" in href:

                next_page = int(href.split("page=")[-1])

                if next_page == current_page + 1:
                    next_btn = a
                    break

    if next_btn:

        next_url = urljoin(home_url, next_btn["href"])

        products_url = next_url

        print(f"Next page: {products_url}")

        time.sleep(2)

    else:
        print("\nAll pages scraped successfully 🎯")
        break

print(f"\nTotal products scraped: {len(data)}")

df = pd.DataFrame(data)

save_to_excel(
    data=data,
    filename="web_project/products_data2.xlsx",
    sheet_name="Products"
)

print("\nExcel file saved successfully ✅")