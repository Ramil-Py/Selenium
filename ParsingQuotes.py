import os
import json
import requests
from bs4 import BeautifulSoup as BS
from fake_useragent import UserAgent

Data_dict={}

def Download_page():
    ua = UserAgent()
    rua = ua.random

    for i in range(1,11):
        url = f"https://quotes.toscrape.com/page/{i}/"

        r = requests.get(url, rua)

        os.makedirs("QuotesPages", exist_ok=True)
        with open(f"QuotesPages/Quotes_{i}.html", "w") as file:
            file.write(r.text)
            print(f"Данные с [{i}] страницы загружены")

def Download_data():
    for i in range(1,11):
        with open(f"QuotesPages/Quotes_{i}.html", "r") as file:
            code = file.read()

        page = BS(code, "lxml")
        quotes = page.find_all("div", {'class': "quote"})
        for quote in quotes:
            Text = quote.find("span", {'class': "text"}).text.strip()
            Author = quote.find("small", {'class': "author"}).text.strip()
            
            symbols = ["’", "“", "”"]
            for s in symbols:
                if s in Author:
                    Author = Author.replace(s, '')
                if s in Text:
                    Text = Text.replace(s, '')

            Data_dict[Text] = Author
        
        with open("Quotes_Data.json", "w") as file:
            json.dump(Data_dict, file, ensure_ascii=False, indent=4)


def main():
    Download_page()
    Download_data()

if __name__ == '__main__':
    main()