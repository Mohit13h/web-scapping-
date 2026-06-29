import requests
from bs4 import BeautifulSoup

base_url =    "https://books.toscrape.com/catalogue/"

# Example setup
url = 'https://books.toscrape.com/catalogue/page-1.html'
response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')

categories = soup.find("ul", class_="nav nav-list").ul.find_all("a")

len_categories = len(categories)

print(len_categories)



# with open("web_project/ul.html", "w") as f:
#     f.write(str(categories))

# for categories in categories:
#     print(categories.a["href"])