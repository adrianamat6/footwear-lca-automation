from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def login(username: str, password: str) -> webdriver.Chrome:
    service = Service()  # o Service("C:/ruta/chromedriver.exe")
    driver = webdriver.Chrome(service=service)

    driver.get("http://dev.footwearlca360.com/user/login")

    wait = WebDriverWait(driver, 20)
    email_input = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="control-email"]')))
    pass_input = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="control-password"]')))

    email_input.clear()
    email_input.send_keys(username)

    pass_input.clear()
    pass_input.send_keys(password)
    pass_input.send_keys(Keys.ENTER)

    return driver
