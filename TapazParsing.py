from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.keys import Keys
from multiprocessing import Pool
import csv, time

service = Service(executable_path=ChromeDriverManager().install(),log_output=None)
options = webdriver.ChromeOptions()
options.add_experimental_option('excludeSwitches', ['enable-logging'])
for arg in [
    "--headless",
    "--disable-gpu",
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox",
    "--disable-infobars",
    "--disable-extensions",
    "--blink-settings=imagesEnabled=false",
    "--enable-unsafe-swiftshader",
    "--log-level=3"]:
    options.add_argument(arg)

options.page_load_strategy = 'eager'
driver = webdriver.Chrome(service=service, options=options)
driver.get(f"https://tap.az/elanlar/elektronika/noutbuklar")
body = driver.find_element(By.TAG_NAME, "body")

#Filter Xpaths
new_locator = ("//div[@id='new']")
delivery_locator = ("//div[@id='delivery']")
brand_locator = ("//div[@id='make']")
price_locator = ("//div[@id='price']")

#Selectors
name_selector = (By.TAG_NAME, "h1")
price_selector = (By.XPATH, "//div[@class='product-price__i product-price__i--bold']")
description_selector = (By.XPATH, "//div[@class='product-description__content selectable']")
renew_selector = (By.XPATH, "(//span[@class='product-info__statistics__i-text'])[2]")

def parsing(link):
    def select_new():
        x = int(input(f"Новая?(Цифра) \nДа(1) \nНет(2) \nБезразницы(3) \n"))
        block_new = driver.find_element(By.XPATH, f"{new_locator}")
        block_new.click()
        if x == 1:
            block_new_true = driver.find_element(By.XPATH, f"({new_locator}//a)[1]")
            block_new_true.click()
        elif x == 2:
            block_new_false = driver.find_element(By.XPATH, f"({new_locator}//a)[2]")
            block_new_false.click()
        else:
            return

    def select_price():
        block_price = driver.find_element(By.XPATH, f"{price_locator}")
        block_price.click()

        min_price = int(input("Минимальная цена: "))
        block_lower_price = driver.find_element(By.XPATH, "//input[@id='price_lower']")
        block_lower_price.send_keys(f"{min_price}")

        max_price = int(input("Максимальная цена: "))
        block_upper_price = driver.find_element(By.XPATH, "//input[@id='price_upper']")
        block_upper_price.send_keys(f"{max_price}")

    try:
        driver.get(link)
        wait = WebDriverWait(driver, 5)
        name = wait.until(EC.presence_of_element_located(name_selector)).text.strip()
        price = wait.until(EC.presence_of_element_located(price_selector)).text.strip()
        description = wait.until(EC.presence_of_element_located(description_selector)).text.strip().replace('\n', ' ')
        renew = wait.until(EC.presence_of_element_located(renew_selector)).text.strip()
    except Exception as e:
        return ['name','price','renew','link','description']
    return [name,price,renew,link,description]
    
def save_csv(data):
    with open('File.csv', "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=';')
        writer.writerow(["Название", "Цена", "Дата", "Ссылка", "Описание"])
        writer.writerows(data)

if __name__ == "__main__":
    n = int(input("Количество объявлений: "))

    start = time.time()
    # select_new()
    # select_price()

    links = driver.find_elements(By.XPATH, "//div[@class='js-endless-container products endless-products']//a")
    search_counts = int(driver.find_element(By.XPATH, "//span[@class='search-count']").text.split()[0][1:])

    print("Начало!")

    while len(links)<n:
        body.send_keys(Keys.PAGE_DOWN)
        links = driver.find_elements(By.XPATH, "//div[@class='js-endless-container products endless-products']//a")
        if n>search_counts:
            print(f"Всего объявлений {search_counts}")
            if int(input(f"Обработать {search_counts} объявлений? \nДА(1) \nНЕТ(2) \n")) == 1:     
                n=search_counts
            else:
                print("Программа остановлена!")
                exit()

        print(f"\rОбработка {len(links)} | {n}        ", end=" ")
    else:
        links = links[0:n]
        print(f"\rОбработано {n} | {n}", end="")

    for i in range(n):
        links[i] = links[i].get_attribute("href")

    if n<30:
        with Pool(processes=2) as pool: 
            print("\rПроходимся по каждому объявлению..", end="   ")
            results = pool.map(parsing, links)
    else:
        with Pool(processes=7) as pool: 
            print("\rПроходимся по каждому объявлению..", end="   ")
            results = pool.map(parsing, links)
    
    save_csv(data=results)

    end = time.time()
    total = round(end - start, 2)
    print(f"\r\nСпарсено {n} объектов за {total} секунд", end="  ")
    print("\nГотово!")