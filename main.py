import datetime
import json
import subprocess
import pandas
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from seleniumbase import SB
import play_sound

# upwork-scraper.dwg
# uusage: python main.py http
def refresh_page():
    global driver
    mydata = ['','','','']
    driver.refresh()
    try:
        # time.sleep(100)
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.CLASS_NAME, "job-tile-title")))

        Header = driver.find_element(By.CLASS_NAME, "job-tile-title")
        Content = driver.find_element(By.CLASS_NAME, "text-body-sm")
        Token = driver.find_element(By.CLASS_NAME, "air3-token-container")
        sub_url = Header.find_element(By.TAG_NAME, 'a').get_attribute('href')

        Token_text = ""
        for hehe in Token.text.split("\n"):
            Token_text = Token_text + hehe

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
    global driver
    global cache
    global count
    global dataframe
    # just call above at once, the call the refresh , put these function in a sub_def
    # when run this script automation, it will raise the web driver everytime, how I can work with the current task ?
    #         if content exit or not exit, print the notification
    # os.walk , print the current extracted data into a local file, or store in an list of list, to compare with the later, it there is any not  _> run at remote server, so, no use , where we can find Chromedriver at remote ?
    #     eachtime refresh page, get the newest element from, just capture the first element of that .
    mydata = refresh_page()

    # heree
    # If the website encounters the Cloudflare, will return empty list, don't doanything and waitfor the next time refresh.
    if mydata == ['','','','']:
        return
    # print(mydata)
    for sub_content in mydata:
        # Match our proposal
        if check_key_word(str(sub_content).lower(),upwork_key):
            if cache == []:
                # print(f"{sub_content}")
                # play_sound.play_sound("note.mp3")
                # info = input("Do you want to continue ?")
                # if info == "":
                #     cache.append(mydata[0])
                #     continue
                # else:
                #     break
                # cache is used to store all the header name, not the sublist like mydata, cache will not be a single variable because it is used to store for other URLs. cache[0] is for the url[0], cache [1] is for url[1] ,..
                print(f' \n Attention Attention: \n {datetime.datetime.now()}')
                print(mydata[0] + "\n-----------------*---*----------------\n" + mydata[1])
                cache.append(mydata[0])
                # break to make sure there is no more data is append in the same request
                break
            elif cache[0] != mydata[0]:
                # if sys.argv[1] == "pc":
                #     play_sound.play_sound("note.mp3")
                # else:
                # By default, we run with phone_calls.py

                # Alert when the proposal require VietNam people

                # driver.switch_to.new_window('tab')
                driver.open_new_window()
                driver.get(mydata[3])
                # driver.switch_to_window(-1)


                # sections = driver.find_elements(By.CLASS_NAME, "air3-card-sections")
                # for section in sections:
                #     if "VIETNAM" in section.text.upper():
                #         print(f"URGENT: {mydata[3]}")
                #         mydata[4] = "Urgent"
                #         subprocess.run("python phone_calls.py", shell=True)

                invite_sents = driver.find_elements(By.XPATH,
                                                    '//section[@class="air3-card-section air3-grid-container"]')
                post_status_2 = driver.find_elements(By.XPATH, '//*[contains(@data-qa,"client-job-posting-stats")]')
                try:
                    invite_sent_y_n = invite_sents[0].text.split("\n")[
                    invite_sents[0].text.split("\n").index("Invites sent:") + 1]
                    cal = post_status_2[0].text.split("\n")
                    jobs_posted = int(cal[0].split()[0])
                    rate = int(cal[1].split()[0].rstrip('%')) / 100
                except Exception as e:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    # heree should pass or return -> return
                    return
                if int(invite_sent_y_n) < 3 and (round(jobs_posted * rate) > 5 or rate > 0.8):
                    # Only play sound to notify if the proposal is in demand
                    print("\n\n",f"invite sent {invite_sent_y_n}, jobs on Upwork {round(jobs_posted*rate)}","\n\n")
                    print("This job implies the condition: invite_sent < 3 and jobs_posted > 5")
                    play_sound.play_sound("note.mp3")
                    print(f' \n Attention Attention: \n {datetime.datetime.now()}')
                    print(mydata[0] + "\n" + mydata[1])

                    # update to LIFO : last in first out: to compare later this update status
                    #     update the value of cache[0] - the first index point to first match of Request list. Avoid the next time this condition still match

                    cache[0] = mydata[0]
                #  Return back again the old window
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                pandas.DataFrame(data=mydata).to_csv(path_or_buf="output.csv",mode='a', index=False)
                # subprocess.run("python phone_calls.py", shell = True)

                break
            else:
                count = count + 1

def login(driver, username, password):
    wait = WebDriverWait(driver, 20)

    user = wait.until(EC.presence_of_element_located((By.ID, "username_username")))
    user.clear()
    user.send_keys(username)

    wait.until(
        EC.element_to_be_clickable((By.ID, "username_password_continue"))
    ).click()

    password_field = wait.until(
        EC.visibility_of_element_located((By.ID, "login_password"))
    )
    password_field.clear()
    password_field.send_keys(password)

    wait.until(
        EC.element_to_be_clickable((By.ID, "login_control_continue"))
    ).click()

    try:
        wait.until(
            lambda current_driver: (
                "upwork.com" in current_driver.current_url.lower()
                and "/ab/account-security/login" not in current_driver.current_url.lower()
            )
        )
    except Exception as error:
        raise RuntimeError(
            "Login did not complete; the browser remained on "
            f"{driver.current_url}"
        ) from error

    print(f"Login successful. Redirected to: {driver.current_url}")

if __name__ == '__main__':

    # store the current cookies for reuse later
    # import json
    #
    # with open('credential_0515.json', 'w') as outfile:
    #     json.dump(driver.get_cookies(), outfile)

    # the thread running the playsound get the whole process make the time.sleep() can not reach -> work around: use a small mp3 file.
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("-url")
    parser.add_argument("-key")
    args = parser.parse_args()
    # currently, the script only capture the newest job post, because the upwork_key is the same with key in upwork browser.
    # "web scraping" OR "data mining" OR "data extraction" OR "data scraping" OR "python" AND "Automation"

    url = args.url
    upwork_key = args.key

    with SB(uc=True, headed=True) as sb:
        driver = sb.driver
        driver.get("https://www.upwork.com/ab/account-security/login")

        # # using cookies from previous save
        # with open('credential_0520.json', 'r') as infile:
        #     cookies = json.load(infile)
        # for cookie in cookies:
        #     if 'sameSite' in cookie:
        #         if cookie['sameSite'] == 'Unspecified':
        #             cookie['sameSite'] = 'Strict'
        #     driver.add_cookie(cookie)

        try:
            # Why the schedule package can not work ?
            # schedule.every(60).seconds.do(checking_request_vs_proposal,url)
            cache = list()
            count = 0
            time.sleep(10)
            login(driver, "nguyenanminhthien97@gmail.com", "minhthien97")

            # https://www.upwork.com/nx/s/find-work/
            driver.get(url) 

            while (1):
                time.sleep(10)
                checking_request_vs_proposal(upwork_key)
                # Have sleep inside driver.refresh ready
                # time.sleep(60)
        except KeyboardInterrupt:
            pass
# driver.get_cookies()