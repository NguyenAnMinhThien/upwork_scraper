import datetime
import json
import subprocess
import pandas
import time
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from seleniumbase import SB
from win11toast import toast


# upwork-scraper.dwg
# uusage: python main.py http
def refresh_page():
    mydata = ["", "", "", ""]
    driver.refresh()
    try:
        time.sleep(100)
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CLASS_NAME, "job-tile-title"))
        )

        Header = driver.find_element(By.CLASS_NAME, "job-tile-title")
        Content = driver.find_element(By.CLASS_NAME, "text-body-sm")
        Token = driver.find_element(By.CLASS_NAME, "air3-token-container")
        sub_url = Header.find_element(By.TAG_NAME, "a").get_attribute("href")

        Token_text = ""
        for hehe in Token.text.split("\n"):
            Token_text = Token_text + hehe

        # Only catch the first element that is newest.
        mydata = [
            Header.text,
            Content.text,
            Token_text,
            sub_url,
            datetime.datetime.now().__str__(),
        ]

    except Exception:
        time.sleep(60)
    return mydata


def check_key_word(text, upwork_key):
    import re

    with open(upwork_key, "r") as file:
        lines = file.readlines()
        lines = [line.strip() for line in lines if line != ""]
        true_list = [re.search(line, text) != None for line in lines]
        return any(true_list)


def check_ethnic():
    inviteSentThreshold = 3
    jobsPostedMustLarger = 5
    hireRateMustLarger = 0.8

    print(
        f"Will checking the condition: invite_sent < {inviteSentThreshold} and jobs_posted > {jobsPostedMustLarger} and hire rate must be larger than {hireRateMustLarger}"
    )
    invite_sents = driver.find_elements(
        By.XPATH,
        '//section[@class="air3-card-section air3-grid-container"]',
    )
    post_status_2 = driver.find_elements(
        By.XPATH, '//*[contains(@data-qa,"client-job-posting-stats")]'
    )

    invite_sent_y_n = invite_sents[0].text.split("\n")[
        invite_sents[0].text.split("\n").index("Invites sent:") + 1
    ]
    cal = post_status_2[0].text.split("\n")
    jobs_posted = int(cal[0].split()[0])
    rate = int(cal[1].split()[0].rstrip("%")) / 100

    print(
        "Combination properties: \ninvite_sent | cal | jobs_posted | rate \n",
        invite_sent_y_n + " | " + cal + " | " + jobs_posted + " | " + rate,
    )

    ethnicIsOk = int(invite_sent_y_n) < 3 and (
        round(jobs_posted * rate) > 5 or rate > 0.8
    )

    return ethnicIsOk

def check_costIsNegotiable():
    
    hourlyRate = 20
    fixedThreshold = 50
    amountMustSpent = 5_000

    minHourly = None
    maxHourly = None
    hourlyInRange = False
    costCanNegotiable = False
    amountSpent = None
    clientSpentOverMustSpend = False
    fixedCost = None


    print(f"Will checking the hourlyRate in range around {hourlyRate}$ // or the fixedRate is larger than {fixedThreshold}$ and the amount of this client has spent must larger than {amountMustSpent}")


    def parse_compact_currency(text: str):
        cleaned = text.replace("$", "").replace(",", "").strip()
        match = re.search(r"([\d.]+)\s*([KMB])?", cleaned.upper())
        if not match:
            return None

        value = float(match.group(1))
        suffix = match.group(2)
        multipliers = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}
        return value * multipliers.get(suffix, 1)


    costType = (
        "hourly"
        if driver.is_element_present('[data-cy="clock-hourly"]')
        else "fixed"
    )


    if costType == "hourly":
        hourly_amount_elements = driver.find_elements(
            "xpath",
            '//li[.//*[@data-cy="clock-timelog"]]//strong',
        )

        if len(hourly_amount_elements) >= 2:
            amount_text_min = hourly_amount_elements[0].text.strip()
            amount_match_min = re.search(r"\d+(?:\.\d+)?", amount_text_min.replace(",", ""))
            amount_text_max = hourly_amount_elements[1].text.strip()
            amount_match_max = re.search(r"\d+(?:\.\d+)?", amount_text_max.replace(",", ""))

            if amount_match_min and amount_match_max:
                minHourly = float(amount_match_min.group())
                maxHourly = float(amount_match_max.group())
                hourlyInRange = minHourly <= hourlyRate <= maxHourly
        else:
            hourlyInRange = "not mentioned"


        client_spend_elements = driver.find_elements('[data-qa="client-spend"]')
        if client_spend_elements:
            amountSpent = parse_compact_currency(client_spend_elements[0].text)
            clientSpentOverMustSpend = (
                amountSpent is not None and amountSpent > amountMustSpent
            )
            # because this case, the hourlyInRange may not exist dueto someone not mention specificly, if they mention specific then 
        costCanNegotiable = (hourlyInRange or hourlyInRange == "not mentioned") and clientSpentOverMustSpend
        
    else:
        fixed_price_node = driver.find_element('[data-cy="fixed-price"]')
        fixed_container = fixed_price_node.find_element("xpath", "..")
        fixed_price_text = fixed_container.text.strip()

        if fixed_price_text and "$" in fixed_price_text:
            fixed_price_candidates = fixed_container.find_elements("xpath", ".//strong")
            if fixed_price_candidates:
                fixed_price_text = fixed_price_candidates[0].text.strip()

        fixedCost = parse_compact_currency(fixed_price_text)

        client_spend_elements = driver.find_elements('[data-qa="client-spend"]')
        if client_spend_elements:
            amountSpent = parse_compact_currency(client_spend_elements[0].text)
            clientSpentOverMustSpend = (
                amountSpent is not None and amountSpent > amountMustSpent
            )
        costCanNegotiable = fixedCost >= 50 and clientSpentOverMustSpend


    print(f"Cost type: {costType}")
    print(f"The hourly is in range: {hourlyInRange}")
    print(f"Cost can be negotiated: {costCanNegotiable}")
    print(f"Amount spent: {amountSpent}")
    print(f"Client spent over must spend: {clientSpentOverMustSpend}")
    print(f"Fixed cost: {fixedCost}")

    return costCanNegotiable

def checking_request_vs_proposal(upwork_key):

    global count
    # just call above at once, the call the refresh , put these function in a sub_def
    # when run this script automation, it will raise the web driver everytime, how I can work with the current task ?
    #         if content exit or not exit, print the notification
    # os.walk , print the current extracted data into a local file, or store in an list of list, to compare with the later, it there is any not  _> run at remote server, so, no use , where we can find Chromedriver at remote ?
    #     eachtime refresh page, get the newest element from, just capture the first element of that .
    mydata = refresh_page()

    # heree
    # If the website encounters the Cloudflare, will return empty list, don't doanything and waitfor the next time refresh.
    if mydata == ["", "", "", ""]:
        return
    # print(mydata)
    print("Is checking:\n", mydata[3], "----------*---*----------")

    for sub_content in mydata:
        # mydata[0]: header of job
        # mydata[1]: description of job
        # mydata[2]: skill is used in job -> this is used in search already
        # mydata[3]: link of job
        # Match our proposal
        if check_key_word(str(sub_content).lower(), upwork_key):
            if cache == []:
                cache.append(mydata[0])
                # break to make sure there is no more data is append in the same request
                break
            elif cache[0] != mydata[0]:
                driver.open_new_window()
                driver.get(mydata[3])
                # driver.switch_to_window(-1)

                # sections = driver.find_elements(By.CLASS_NAME, "air3-card-sections")
                # for section in sections:
                #     if "VIETNAM" in section.text.upper():
                #         print(f"URGENT: {mydata[3]}")
                #         mydata[4] = "Urgent"
                #         subprocess.run("python phone_calls.py", shell=True)

                try:
                    ethnicIsOk = check_ethnic()
                    costCanNegotiable = check_costIsNegotiable()


                except Exception as e:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    # heree should pass or return -> return
                    return
                if ethnicIsOk and costCanNegotiable:
                    # Only play sound to notify if the proposal is in demand


                    toast(
                        mydata[0],
                        mydata[1],
                        scenario="incomingCall",
                        buttons=[
                            "Dismiss",
                            {
                                "activationType": "protocol",
                                "arguments": mydata[3],
                                "content": "Open",
                            },
                        ],
                    )

                    # update to LIFO : last in first out: to compare later this update status
                    #     update the value of cache[0] - the first index point to first match of Request list. Avoid the next time this condition still match

                    cache[0] = mydata[0]
                #  Return back again the old window
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                pandas.DataFrame(data=mydata).to_csv(
                    path_or_buf="output.csv", mode="a", index=False
                )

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

    wait.until(EC.element_to_be_clickable((By.ID, "login_control_continue"))).click()

    try:
        wait.until(
            lambda current_driver: (
                "upwork.com" in current_driver.current_url.lower()
                and "/ab/account-security/login"
                not in current_driver.current_url.lower()
            )
        )
    except Exception as error:
        raise RuntimeError(
            f"Login did not complete; the browser remained on {driver.current_url}"
        ) from error

    print(f"Login successful. Redirected to: {driver.current_url}")


if __name__ == "__main__":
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

        try:
            cache = list()
            count = 0
            time.sleep(10)
            login(driver, "nguyenanminhthien97@gmail.com", "minhthien97")

            # https://www.upwork.com/nx/s/find-work/

            while 1:
                time.sleep(10)
                driver.get(url)

                checking_request_vs_proposal(upwork_key)
                # Have sleep inside driver.refresh ready
                # time.sleep(60)
        except KeyboardInterrupt:
            pass
# driver.get_cookies()
