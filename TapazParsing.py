from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select
from multiprocessing import Pool
import csv, time

service = Service(executable_path=ChromeDriverManager().install(),log_output=None)
options = webdriver.ChromeOptions()
options.add_experimental_option('excludeSwitches', ['enable-logging'])
for arg in [
    "--headless=new",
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

#Filter Xpaths
new_selector = ("//div[@id='new']")
delivery_selector = ("//div[@id='delivery']")
brand_selector = ("//div[@id='make']")
price_selector = ("//div[@id='price']")
order_selector = ("//select[@id='order_select']")

#Locators
name_locator = (By.TAG_NAME, "h1")
price_locator = (By.XPATH, "//div[@class='product-price__i product-price__i--bold']")
description_locator = (By.XPATH, "//div[@class='product-description__content selectable']")
renew_locator = (By.XPATH, "(//span[@class='product-info__statistics__i-text'])[2]")

def parsing(link):
    try:
        driver.get(link)
        wait = WebDriverWait(driver, 5)
        name = wait.until(EC.presence_of_element_located(name_locator)).text.strip()
        price = wait.until(EC.presence_of_element_located(price_locator)).text.strip()
        description = wait.until(EC.presence_of_element_located(description_locator)).text.strip().replace('\n', ' ')
        renew = wait.until(EC.presence_of_element_located(renew_locator)).text.strip()
    except Exception as e:
        return ['name','price','renew','link','description']
    return [name,price,renew,link,description]

def select_new():
    x = int(input(f"Новая?(Цифра) \nДа(1) \nНет(2) \nБезразницы(3) \n"))
    block_new = driver.find_element(By.XPATH, f"{new_selector}")
    block_new.click()
    if x == 1:
        block_new_true = driver.find_element(By.XPATH, f"({new_selector}//a)[1]")
        block_new_true.click()
    elif x == 2:
        block_new_false = driver.find_element(By.XPATH, f"({new_selector}//a)[2]")
        block_new_false.click()
    else:
        return

def select_price():
    block_price = driver.find_element(By.XPATH, f"{price_selector}")
    block_price.click()

    min_price = int(input("Минимальная цена: "))
    block_lower_price = driver.find_element(By.XPATH, f"{price_selector}//input[@id='price_lower']")
    block_lower_price.send_keys(f"{min_price}")

    max_price = int(input("Максимальная цена: "))
    block_upper_price = driver.find_element(By.XPATH, f"{price_selector}//input[@id='price_upper']")
    block_upper_price.send_keys(f"{max_price}" + Keys.ENTER)

def select_order():
    order_element = driver.find_element(By.XPATH, f"{order_selector}[1]")
    order_select = Select(order_element)
    order_select.select_by_index(1)
    
def save_csv(data):
    bug = ['name','price','renew','link','description']
    for i in range(data.count(bug)):
        data.remove(bug) 
    with open('File.csv', "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=';')
        writer.writerow(["Название", "Цена", "Дата", "Ссылка", "Описание"])
        writer.writerows(data)

if __name__ == "__main__":
    driver.get(f"https://tap.az/elanlar/elektronika/noutbuklar")
    body = driver.find_element(By.TAG_NAME, "body")

    n = int(input("Количество объявлений: "))
    if n<50:
        x = int(input(f"Минимум 50 объектов\nСделать?(Цифра)\nДа(1)\nНет(2)\n"))
        if x == 1:
            n = 50
        else:
            print("Программа остановлена!")
            exit()

    select_new()
    select_price()
    select_order()

    start = time.time()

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
        print(f"\rОбработано {len(links)} | {n}", end="")

    for i in range(len(links)):
        links[i] = links[i].get_attribute("href")

    if n<100:
        with Pool(processes=3) as pool: 
            print("\rПроходимся по каждому объявлению..", end="   ")
            results = pool.map(parsing, links)
    elif n<150:
        with Pool(processes=4) as pool: 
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