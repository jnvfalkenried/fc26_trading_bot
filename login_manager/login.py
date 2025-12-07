import time

from seleniumwire import request, webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC

from dotenv import dotenv_values

from web_de import WebDeImapClient

FUT_WEB_APP_URL = "https://www.ea.com/ea-sports-fc/ultimate-team/web-app/"

class BrowserClient:
    def __init__(self) -> None:
        # get env var
        self.config = dotenv_values(".env")
        # start selenium driver
        self.driver = webdriver.Chrome()

    def login(self):
        # go to fut web app
        self.driver.get(FUT_WEB_APP_URL)

        # wait till load, click on "Anmelden"
        el: WebElement = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='Login']/div/div/button[1]")))
        el.click()

        self.send_login_data()
        self.send_verfication_code()
        
        # TODO better wait, wait for welcome page to be loaded, so that sid can be seen in headers
        time.sleep(20)
        
        # get SID
        sid  = self.get_sid(self.driver.requests)
        
        # TODO analyse cookies
        # print(driver.get_cookies())

        return str(sid)

    def send_login_data(self):

        # wait till load, send keys
        el_email: WebElement = WebDriverWait(self.driver, 10).until(lambda d: d.find_element(By.ID, "email"))
        el_pwd: WebElement = WebDriverWait(self.driver, 10).until(lambda d: d.find_element(By.ID, "password"))
        el_submit: WebElement = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='logInBtn']")))

        # send email and password keys
        el_email.send_keys(self.config["EMAIL"])
        el_pwd.send_keys(self.config["PWD"])
        el_submit.click()

    def send_verfication_code(self):

        # send verify code
        # TODO set cookies, so that email client is not needed
        el_verify: WebElement = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='btnSendCode']")))
        el_verify.click()
        
        code = self.get_verfication_code()

        # get_verfication_code() sends empty string, if it couldn't find the email
        if code == "":
            print("Couldn't get verfication code")
            
        # enter verfication code and submit
        enter_verfication_code: WebElement = WebDriverWait(self.driver, 10).until(lambda d: d.find_element(By.ID, "twoFactorCode"))
        enter_verfication_code.send_keys(code)
        submit_verfication_code: WebElement = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.ID, "btnSubmit")))
        submit_verfication_code.click()

    def get_verfication_code(self):
        # get verification code
        email_client = WebDeImapClient()
        code = email_client.get_verification_code()
        return code

    def get_sid(self, requests: "list[request.Request]"):
        for req in requests:
            if req.headers["X-UT-SID"]:
                return req.headers["X-UT-SID"]

    # end browser session
    def close(self):
        self.driver.quit()