from bs4 import BeautifulSoup
import requests
import pandas as pd
import time
from excel_exporter import save_to_excel
from urllib.parse import urljoin

home_url = "https://web-scraping.dev"
products_url = home_url + "/products"
headers = {
'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36' }

data = []
visited = set()

while True:
    if products_url in visited:
        print(f"Already visited: {products_url} — stopping to avoid a loop.")
        break
    visited.add(products_url)
    
    response = requests.get(products_url, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, 'html.parser')
    products = soup.select('div.row.product')
    for product in products:
        title = product.select_one('div.col-8.description h3.mb-0 a').get_text(strip=True)
        price = product.select_one('div.col-2.price-wrap div.price').get_text(strip=True)
        # title = product.find('div', class_='col-8 description').find('h3', class_='mb-0').find('a').get_text(strip=True)
        # price = product.find('div', class_='col-2 price-wrap').find('div', class_='price').get_text(strip=True)
        data.append({'title': title, 'price': price})


    paging = soup.find('div', class_='paging')
    next_btn = None
    links = paging.find_all('a')
    current_page = products_url.split("page=")[-1] if "page=" in products_url else "1"

    for a in links:
        href = a.get('href')
        if href and "page=" in href:
            next_page = href.split("page=")[-1]
            if int(next_page) > int(current_page):
                next_btn = a
                break

    if next_btn:
        next_url = urljoin(home_url, next_btn['href'])
        products_url = next_url
        print(f"Scraped: {products_url} ✅")
        time.sleep(2)  # Be respectful to the server
    else:
        print("All pages scraped sir 🎯")
        break
    

save_to_excel(data=data, filename='web_project/products_data2.xlsx', sheet_name='Products')
