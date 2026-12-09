import datetime
import json
import os
import re
import time
# import ctypes
import dotenv
# import win32gui
# import play_sound
from seleniumbase import sb_cdp
# from win11toast import toast


# upwork-scraper.dwg
# usage: python main.py #all the settings are inside upwork_key.json that is in the same folder


# --------------*-------*---------------check window msedge in full-screen

# def window_enum_handler(hwnd, result_list):
#     if win32gui.IsWindowVisible(hwnd):
#         window_title = win32gui.GetWindowText(hwnd)
#         if window_title:
#             result_list.append((hwnd, window_title))


# def get_app_list():
#     windows = []
#     win32gui.EnumWindows(window_enum_handler, windows)
#     return windows


# def get_edge_windows():
#     return [
#         (hwnd, title)
#         for hwnd, title in get_app_list()
#         if re.search(r"-\s*Microsoft.*Edge\s*$", title, re.IGNORECASE)
#     ]


# def is_edge_video_fullscreen():
#     user32 = ctypes.windll.user32
#     screen_width = user32.GetSystemMetrics(0)
#     screen_height = user32.GetSystemMetrics(1)

#     for hwnd, _ in get_edge_windows():
#         try:
#             left, top, right, bottom = win32gui.GetWindowRect(hwnd)
#             width = right - left
#             height = bottom - top

#             if width == screen_width and (screen_height - height < 10):
#                 style = win32gui.GetWindowLong(hwnd, -16)  # GWL_STYLE = -16
#                 ws_caption = 0x00C00000
#                 if not (style & ws_caption):
#                     return True
#         except win32gui.error:
#             continue

#     return False


# --------------*-------*---------------scraper
def refresh_page():
    mydata = ["", "", "", ""]
    sb.refresh()
    try:
        sb.sleep(200)
        sb.solve_captcha()
        sb.wait_for_element_visible(".job-tile-title", timeout=20)

        Header = sb.find_element(".job-tile-title")
        description_selector = '[data-test*="JobDescription"]'
        Content = (
            sb.find_element(description_selector)
            if sb.is_element_present(description_selector)
            else sb.find_element(".text-body-sm")  # fallback but no need now
        )
        # Token = sb.find_element(".air3-token-container")
        sub_url = sb.get_attribute(".job-tile-title a", "href")

        # Token_text = ""
        # for hehe in Token.text.split("\n"):
        #     Token_text = Token_text + hehe

        # Only catch the first element that is newest.
        mydata = [
            Header.text,
            Content.text,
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


def check_ethnic(settings):
    inviteSentThreshold = settings.get("inviteSentThreshold", 3)
    jobsPostedMustLarger = settings.get("jobsPostedMustLarger", 5)
    hireRateMustLarger = settings.get("hireRateMustLarger", 0.8)

    print(
        f"Will checking the condition: invite_sent < {inviteSentThreshold} and jobs_posted > {jobsPostedMustLarger} and hire rate must be larger than {hireRateMustLarger}"
    )
    invite_sents = sb.find_elements("section.air3-card-section.air3-grid-container")
    post_status_2 = sb.find_elements('[data-qa*="client-job-posting-stats"]')

    invite_sent_match = re.search(r"Invites sent:\s*(\d+)", invite_sents[0].text)
    if not invite_sent_match:
        return False
    invite_sentNumber = int(invite_sent_match.group(1))
    post_status_text = post_status_2[0].text
    jobs_posted_match = re.search(r"(\d+)\s+jobs posted", post_status_text, re.I)
    hire_rate_match = re.search(
        r"(\d+(?:\.\d+)?)\s*%\s*hire rate", post_status_text, re.I
    )
    if not jobs_posted_match or not hire_rate_match:
        return False
    jobs_posted = int(jobs_posted_match.group(1))
    rate = float(hire_rate_match.group(1)) / 100

    print(
        "Combination properties: \ninvite_sent | jobs_posted | rate \n",
        f"{invite_sentNumber} | {jobs_posted} | {rate}",
    )

    ethnicIsOk = invite_sentNumber < inviteSentThreshold and (
        round(jobs_posted * rate) > jobsPostedMustLarger and rate > hireRateMustLarger
    )

    return ethnicIsOk


def check_costIsNegotiable(settings):
    hourlyRate = settings.get("hourlyRate", 20)
    fixedThreshold = settings.get("fixedThreshold", 50)
    amountMustSpent = settings.get("amountMustSpent", 5000)

    minHourly = None
    maxHourly = None
    hourlyInRange = False
    costCanNegotiable = False
    amountSpent = None
    clientSpentOverMustSpend = False
    fixedCost = None

    print(
        f"Will checking the hourlyRate in range around {hourlyRate}$ // or the fixedRate is larger than {fixedThreshold}$ and the amount of this client has spent must larger than {amountMustSpent}"
    )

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
        "hourly" if sb.is_element_present('[data-cy="clock-hourly"]') else "fixed"
    )

    if costType == "hourly":
        hourly_amount_elements = sb.find_elements(
            '//li[.//*[@data-cy="clock-timelog"]]//strong'
        )

        if len(hourly_amount_elements) >= 2:
            amount_text_min = hourly_amount_elements[0].text.strip()
            amount_match_min = re.search(
                r"\d+(?:\.\d+)?", amount_text_min.replace(",", "")
            )
            amount_text_max = hourly_amount_elements[1].text.strip()
            amount_match_max = re.search(
                r"\d+(?:\.\d+)?", amount_text_max.replace(",", "")
            )

            if amount_match_min and amount_match_max:
                minHourly = float(amount_match_min.group())
                maxHourly = float(amount_match_max.group())
                hourlyInRange = (
                    minHourly <= hourlyRate <= maxHourly or hourlyRate <= minHourly
                )
        else:
            hourlyInRange = "not mentioned"

        client_spend_elements = sb.find_elements('[data-qa="client-spend"]')
        if client_spend_elements:
            amountSpent = parse_compact_currency(client_spend_elements[0].text)
            clientSpentOverMustSpend = (
                amountSpent is not None and amountSpent > amountMustSpent
            )
            # because this case, the hourlyInRange may not exist dueto someone not mention specificly, if they mention specific then
        costCanNegotiable = (
            hourlyInRange or hourlyInRange == "not mentioned"
        ) and clientSpentOverMustSpend

    else:
        fixed_container = sb.find_element('//*[@data-cy="fixed-price"]/..')
        fixed_price_text = fixed_container.text.strip()

        if fixed_price_text and "$" in fixed_price_text:
            fixed_price_candidates = sb.find_elements(
                '//*[@data-cy="fixed-price"]/../strong'
            )
            if fixed_price_candidates:
                fixed_price_text = fixed_price_candidates[0].text.strip()

        fixedCost = parse_compact_currency(fixed_price_text)

        client_spend_elements = sb.find_elements('[data-qa="client-spend"]')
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


def checking_request_vs_proposal():

    global count
    # just call above at once, the call the refresh , put these function in a sub_def
    # when run this script automation, it will raise a browser every time; how can I work with the current task?
    #         if content exit or not exit, print the notification
    # os.walk, print the extracted data locally, or store it in a list for comparison.
    #     eachtime refresh page, get the newest element from, just capture the first element of that .
    mydata = refresh_page()

    # heree
    # If the website encounters the Cloudflare, will return empty list, don't doanything and waitfor the next time refresh.
    if mydata == ["", "", "", ""]:
        return
    # print(mydata)
    print("--------------*---*----------------\n\n", "Will checking: ", mydata[2])

    # mydata[0]: header of job
    # mydata[1]: description of job
    # mydata[2]: link of job
    # Match our proposal
    if cache == []:
        cache.append(mydata[0])
    elif cache[0] != mydata[0]:
        original_tab = sb.get_active_tab()
        sb.open_new_window()
        sb.goto(mydata[2])

        # sections = sb.find_elements(".air3-card-sections")
        # for section in sections:
        #     if "VIETNAM" in section.text.upper():
        #         print(f"URGENT: {mydata[2]}")
        #         mydata[4] = "Urgent"
        #         subprocess.run("python phone_calls.py", shell=True)

        cache[0] = mydata[0]

        try:
            ethnicIsOk = check_ethnic(settings)
            costCanNegotiable = check_costIsNegotiable(settings)
            if ethnicIsOk and costCanNegotiable:
                # Only play sound to notify if the proposal is in demand
                # print(f"--------------Is waiting to confirm------------\n")

                # if is_edge_video_fullscreen():
                #     print("Playing sound..\n")
                #     play_sound.play_sound("note.mp3")
                # else:
                #     # print("toasting")

                #     toast(
                #         mydata[0],
                #         mydata[1],
                #         scenario="incomingCall",
                #         buttons=[
                #             "Dismiss",
                #             {
                #                 "activationType": "protocol",
                #                 "arguments": mydata[2],
                #                 "content": "Open",
                #             },
                #         ],
                #     )
                print("-------checkPass--------")
                print(mydata[0],"\n",mydata[1],"\n",mydata[2])

            # update to LIFO : last in first out: to compare later this update status
            #     update the value of cache[0] - the first index point to first match of Request list. Avoid the next time this condition still match
            # else:
            #     keywords = settings.get("keywords", [])
            #     description = mydata[1].casefold()
            #     if any(keyword.casefold() in description for keyword in keywords):
            #         # print("hoho")
            #         if is_edge_video_fullscreen():
            #             print("https://apify.com/store?fpr=2tkyk9\n")
            #             # play_sound.play_sound("note.mp3")
            #         else:
            #             # print("toasting")

            #             toast(
            #                 mydata[0],
            #                 mydata[1],
            #                 scenario="incomingCall",
            #                 buttons=[
            #                     "Dismiss",
            #                     {
            #                         "activationType": "protocol",
            #                         "arguments": mydata[2],
            #                         "content": "Open",
            #                     },
            #                 ],
            #                 xml=(
            #                     '<toast activationType="protocol" launch="http:" '
            #                     'scenario="{scenario}" useButtonStyle="true">'
            #                     '<visual><binding template="ToastGeneric"></binding></visual>'
            #                     "</toast>"
            #                 ),
            #             )

        except Exception:
            # heree should pass or return -> return
            return
        finally:
            sb.close_active_tab()
            sb.switch_to_window(original_tab)
        # pandas.DataFrame(data=mydata).to_csv(
        #     path_or_buf="output.csv", mode="a", index=False
        # )

    else:
        count = count + 1


def login(sb, username, password):
    sb.wait_for_element_visible("#username_username", timeout=20)
    sb.type("#username_username", username)
    sb.click("#username_password_continue")

    sb.wait_for_element_visible("#login_password", timeout=20)
    sb.type("#login_password", password)
    sb.click("#login_control_continue")

    # deadline = time.monotonic() + 20
    # current_url = sb.get_current_url()
    # while time.monotonic() < deadline:
    #     current_url = sb.get_current_url()
    #     if (
    #         "upwork.com" in current_url.lower()
    #         and "/ab/account-security/login" not in current_url.lower()
    #     ):
    #         break
    #     time.sleep(0.5)
    # else:
    #     raise RuntimeError(
    #         f"Login did not complete; the browser remained on {current_url}"
    #     )

    sb.sleep(20)
    current_url = sb.get_current_url()
    if (
        "upwork.com" in current_url.lower()
        and "/ab/account-security/login" not in current_url.lower()
    ):
        print(f"Login successful. Redirected to: {current_url}")
    else:
        raise RuntimeError(
            f"Login did not complete; the browser remained on {current_url}"
        )


if __name__ == "__main__":
    # currently, the script only capture the newest job post, because the upwork_key is the same with key in upwork browser.
    # "web scraping" OR "data mining" OR "data extraction" OR "data scraping" OR "python" AND "Automation"

    # fixed_user_agent = (
    #     "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    #     "AppleWebKit/537.36 (KHTML, like Gecko) "
    #     "Chrome/156.0.0.0 Safari/537.36"
    # )

    #     fixed_user_agent = (
    #     "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) "
    #     "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    #     "Version/17.0 Safari/605.1.15"
    # )

    # fixed_user_agent = (
    #     "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:132.0) "
    #     "Gecko/20100101 Firefox/132.0"
    # )

    dotenv.load_dotenv(".env")
    username = os.getenv("UPWORK_USERNAME")
    password = os.getenv("UPWORK_PASSWORD")
    if not username or not password:
        raise RuntimeError("Set UPWORK_USERNAME and UPWORK_PASSWORD in .env")

    with open("upwork_key.json", "r", encoding="utf-8") as settings_file:
        settings = json.load(settings_file)

    url = settings.get("url")

    # sb = sb_cdp.Chrome(headed=True, agent=fixed_user_agent)
    sb = sb_cdp.Chrome(headed=False, browser_executable_path="/home/nguyenanminhthien_bda/code/upwork_scraper/venv/lib/python3.13/site-packages/seleniumbase/drivers/chromedriver")
    try:
        sb.goto("https://www.upwork.com/ab/account-security/login")
        sb.sleep(3)
        sb.solve_captcha()

        cache = []
        count = 0
        # login(sb, "nguyenanminhthien97@gmail.com", "minhthien97")
        login(sb, username, password)

        # https://www.upwork.com/nx/s/find-work/

        while True:
            # time.sleep(10)
            sb.goto(url)

            checking_request_vs_proposal()
            # Have sleep inside sb.refresh ready
            # time.sleep(60)
    except KeyboardInterrupt:
        pass
    finally:
        sb.quit()
