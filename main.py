import webbrowser
import sys
import subprocess
import selenium
import time
import pandas
from selenium.webdriver import Keys, ActionChains
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.by import By
from selenium import webdriver
import schedule
import play_sound
import concurrent.futures
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# upwork-scraper.dwg
# The link to scrape
# The number of repeated time if use
# time.sleep(3)
# The list to store previous value and current value.
# uusage: python main.py http
def move_next_range(driver, select):

    ActionChains(driver) \
        .move_to_element(select) \
        .click_and_hold() \
        .key_down(Keys.ARROW_DOWN) \
        .key_down(Keys.ENTER) \
        .pause(2) \
        .perform()
    ActionBuilder(driver).clear_actions()
def refresh_page(driver,url):
    # driver.refresh()
    driver.get(url)
    WebDriverWait(driver, 60).until(EC.presence_of_element_located((By.CLASS_NAME, "job-tile-title")))

    Header = driver.find_element(By.CLASS_NAME, "job-tile-title")
    Content = driver.find_element(By.CLASS_NAME, "text-body-sm")
    Token = driver.find_element(By.CLASS_NAME, "air3-token-container")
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
    mydata = [Header.text,Content.text,Token_text]
    return mydata
def check_key_word(text):
    import re
    with open("upwork_key.txt","r") as file:
        lines = file.readlines()
        lines = [line.strip() for line in lines if line != ""]
        true_list = [re.search(line, text) != None for line in lines ]
        return any(true_list)



cache = list()
count = 0
def checking_request_vs_proposal(driver,url):
    global cache
    global count
    # just call above at once, the call the refresh , put these function in a sub_def
    # when run this script automation, it will raise the web driver everytime, how I can work with the current task ?
    #         if content exit or not exit, print the notification
    # os.walk , print the current extracted data into a local file, or store in an list of list, to compare with the later, it there is any not  _> run at remote server, so, no use , where we can find Chromedriver at remote ?
    #     eachtime refresh page, get the newest element from, just capture the first element of that .
    mydata = refresh_page(driver,url)
    for sub_content in mydata:
        # Match our proposal
        if check_key_word(str(sub_content).lower()):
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
                cache.append(mydata[0])
                # break to make sure there is no more data is append in the same request
                break
            elif cache[0] != mydata[0]:
                if sys.argv[1] == "pc":
                    play_sound.play_sound("note.mp3")
                else:
                    subprocess.run("python phone_calls.py", shell = True)

            #     update the value of cache[0] - the first index point to first match of Request list. Avoid the next time this condition still match
                cache[0] = mydata[0]
                break
            else:
                count = count + 1
                print(f"\nHeree {count}\n")

def call_back(url):
    # requests = get_member_urls()
    # time.sleep(120)
    # requests2 = get_member_urls()
    #     get intersection between the request and request2
    # output a new list the content the update request from Upwork.
    # Call the function check the request is valid or not, then notify,
    try:
        # Why the schedule package can not work ?
        # schedule.every(60).seconds.do(checking_request_vs_proposal,url)
        while (1):
            driver = webdriver.Chrome()
            checking_request_vs_proposal(driver,url)
            time.sleep(120)
            driver.quit()
    except KeyboardInterrupt:
        pass



if __name__ == '__main__':
    # the thread running the playsound get the whole process make the time.sleep() can not reach -> work around: use a small mp3 file.
    url = "https://www.upwork.com/nx/search/jobs/?amount=0-99&contractor_tier=1,2&nbs=1&q=web%20scraping&sort=recency&t=0,1"
    # "web scraping" OR "data mining" OR "data extraction" OR "data scraping" OR "python" AND "Automation"
    call_back(url)
