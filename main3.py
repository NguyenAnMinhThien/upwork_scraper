# This is for server
import datetime
import json
import subprocess
import pandas
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver import Keys,ActionChains
from undetected_chromedriver import ChromeOptions
import play_sound
import undetected_chromedriver as uc

# upwork-scraper.dwg
# The link to scrape
# The number of repeated time if use
# time.sleep(3)
# The list to store previous value and current value.
# uusage: python main.py http
def refresh_page():
    global driver
    mydata = ['','','','']
    driver.refresh()
    # driver.get(url)
    # todo: check
    try:
        time.sleep(100)
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.CLASS_NAME, "job-tile-title")))

        Header = driver.find_element(By.CLASS_NAME, "job-tile-title")
        Content = driver.find_element(By.CLASS_NAME, "text-body-sm")
        Token = driver.find_element(By.CLASS_NAME, "air3-token-container")
        sub_url = Header.find_element(By.TAG_NAME, 'a').get_attribute('href')

        # Token = driver.find_elements(By.CLASS_NAME, "air3-token-container")
        # Token_list = [mytoken.text for mytoken in Token]
        # token_text = ""
        # for data in Token_list:
        #     token_text = token_text + data
        Token_text = ""
        # Token_text = str.join()
        for hehe in Token.text.split("\n"):
            Token_text = Token_text + hehe
        # mydata = list()
        # for i in range(Header.__len__()):
        # mydata.append([Header[i],Content[i],Token[i]])
        # Only catch the first element that is newest.
        mydata = [Header.text,Content.text,Token_text, sub_url, datetime.datetime.now().__str__()]

    except Exception as e:
        time.sleep(60)
        pass
    return mydata

def check_key_word(text,upwork_key):
    import re
    with open(upwork_key,"r") as file:
        lines = file.readlines()
        lines = [line.strip() for line in lines if line != ""]
        true_list = [re.search(line, text) != None for line in lines ]
        return any(true_list)



def checking_request_vs_proposal(upwork_key):
    mydata = refresh_page()
    if mydata == ['','','','']:
        return
    for sub_content in mydata:
        if check_key_word(str(sub_content).lower(),upwork_key):
            if cache == []:
                print(f' \n Attention Attention: \n {datetime.datetime.now()}')
                print(mydata[0] + "\n" + mydata[1])
                cache.append(mydata[0])
                break
            elif cache[0] != mydata[0]:
                driver.switch_to.new_window('tab')
                driver.get(mydata[3])


                # 1. Check in description
                time.sleep(5)
                try:
                    para = driver.find_elements(By.XPATH, '//section[contains(@class,"air3-card-section")]')
                    ActionChains(driver).move_to_element(para[-1]).perform()
                    for paras in para:
                        if "SUMMARY" and "VIETNAM" in paras.text.upper():
                            message_tele = f"Contain_VietNam_in_description_{mydata[3]}"
                            subprocess.run(f"python3 bot.py '{message_tele}'", shell=True)
                            break
                except Exception as e:
                    print("Check VietNam in summary fails")

                try:
                    # 2. check client info
                    client_info  = driver.find_element(By.XPATH, '//div[contains(@data-test,"AboutClientUser") and contains(@class,"air3-card-section")]')
                    ActionChains(driver).move_to_element(client_info).perform()
                    if "VIETNAM" in client_info.text.upper():
                        message_tele = f"From_VietNam_client_{mydata[3]}"
                        subprocess.run(f"python3 bot.py '{message_tele}'", shell=True)
                except Exception as e:
                    print("Check if this is VietNam client fails")
                    #3. check Prefer qualification // may raise exception, so, put at last check
                try:
                    sections = driver.find_elements(By.CLASS_NAME, "air3-card-sections")
                    ActionChains(driver).move_to_element(sections[-1]).perform()
                    for section in sections:
                        if "VIETNAM" in section.text.upper():
                            message_tele = f"Require_VietNam_people_{mydata[3]}"
                            subprocess.run(f"python3 bot.py '{message_tele}'", shell=True)
                        elif "ASIA" in section.text.upper():
                            message_tele = f"Require_ASIA_people_{mydata[3]}"
                            subprocess.run(f"python3 bot.py '{message_tele}'", shell=True)
                except Exception as e:
                    print("Check if this client are requiring VietNam people")

                # 4. Check job on international compete

                try:
                    invite_sents = driver.find_elements(By.XPATH,
                                                        '//section[@class="air3-card-section air3-grid-container"]')
                    post_status_2 = driver.find_elements(By.XPATH, '//*[contains(@data-qa,"client-job-posting-stats")]')
                    invite_sent_y_n = invite_sents[0].text.split("\n")[
                    invite_sents[0].text.split("\n").index("Invites sent:") + 1]
                    cal = post_status_2[0].text.split("\n")
                    jobs_posted = int(cal[0].split()[0])
                    rate = int(cal[1].split()[0].rstrip('%')) / 100
                    if int(invite_sent_y_n) < 3 and round(jobs_posted * rate) > 5:
                        # Only play sound to notify if the proposal is in demand
                        print("\n\n", f"invite sent {invite_sent_y_n}, jobs on Upwork {round(jobs_posted * rate)}",
                              "\n\n")
                        print("This job implies the condition: invite_sent < 3 and jobs_posted > 5")
                        print(f' \n Attention Attention: \n {datetime.datetime.now()}')
                        print(mydata[0] + "\n" + mydata[1])
                        cache[0] = mydata[0]
                except Exception as e:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    # heree should pass or return -> return
                    return


                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                # pandas.DataFrame(data=mydata).to_csv(path_or_buf="output.csv",mode='a', index=False)
                break
            else:
                print("next check\n")
def login(driver,username,password):
    user = driver.find_element(By.ID,'login_username')
    user.send_keys(username)
    driver.find_element(By.ID,"login_password_continue").click()
    time.sleep(2)
    driver.find_element(By.ID, 'login_password').send_keys(password)
    driver.find_element(By.ID,"login_control_continue").click()
    time.sleep(2)

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("-url")
    parser.add_argument("-key")
    args = parser.parse_args()
    url = args.url
    upwork_key = args.key
    driver = uc.Chrome()
    driver.get(url)

    # using cookies from previous save
    with open('credential_0520.json', 'r') as infile:
        cookies = json.load(infile)
    for cookie in cookies:
        if 'sameSite' in cookie:
            if cookie['sameSite'] == 'Unspecified' :
                cookie['sameSite'] = 'Strict'
        driver.add_cookie(cookie)
    print("hihi")

    try:
        cache = list()
        count = 0
        time.sleep(10)
        login(driver, "nguyenanminhthien97@gmail.com", "minhthien97")
        while (1):
            time.sleep(10)
            checking_request_vs_proposal(upwork_key)
            # Have sleep inside driver.refresh ready
    except KeyboardInterrupt:
        driver.quit()
        pass
