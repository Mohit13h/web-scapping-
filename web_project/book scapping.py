import requests 
from bs4 import BeautifulSoup
import pandas
import time
from urllib.parse import urljoin
from excel_exporter import save_to_excel

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

url = "https://books.toscrape.com/"
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.content, 'html.parser')
categories = soup.find('ul', class_='nav nav-list').find('ul').find_all('a')

category_datas = []

for category in categories: 
    category_name = category.get_text(strip=True)
    category_url = url + category['href']
    category_datas.append({'Name': category_name, 'URL': category_url})



data = []

while category_datas:
    category_data = category_datas.pop(0)
    
    category_name = category_data['Name']
    category_url = category_data['URL']

    response = requests.get(category_url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')

    books = soup.find_all('article', class_='product_pod')
    for book in books:
        title = book.h3.a['title']
        price = book.find('p', class_='price_color').get_text()
        availability = book.find('p', class_='instock availability').get_text(strip=True)
        data.append({'Title': title, 'Price': price, 'Availability': availability, 'Category': category_name})


    next_btn = soup.find('li', class_='next')
    if next_btn:
        next_url = urljoin(category_url, next_btn.a['href'])
        category_datas.insert(0, {'Name': category_name, 'URL': next_url})
    
    # time.sleep(2)
    print(f"Scraped category: {category_url} ✅")

    

# df = pandas.DataFrame(data)
# df.to_csv('web_project/books_data.csv', index=False, encoding='utf-8')

# print("Data saved successfully_____________")

save_to_excel(data=data, filename='web_project/books_data.xlsx', sheet_name='Books')





        