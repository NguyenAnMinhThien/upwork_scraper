import asyncio
import datetime
import json
import os
import re
import time

# import ctypes
import dotenv
# usage: python main_ubuntu;   backup: # file://upwork_detailPage.wacz  # file://upwork_searchJob.wacz

dotenv.load_dotenv(".env")
SCRAPLING_STATE_DIR = os.path.abspath(
    os.path.expanduser(os.getenv("SCRAPLING_STATE_DIR") or ".scrapling_session")
)
os.environ["SCRAPLING_STATE_DIR"] = SCRAPLING_STATE_DIR
os.makedirs(SCRAPLING_STATE_DIR, exist_ok=True)

# import win32gui
# import play_sound
from communicate_telegram2 import send_more
from scrapling.fetchers import AsyncStealthySession
# from win11toast import toast

count = 0
TELEGRAM_MESSAGE_LIMIT = 4000
# SESSION_REFRESH_INTERVAL_SECONDS = 6 * 60 * 60
SESSION_REFRESH_INTERVAL_SECONDS = 80
SESSION_STATE_FILE = "upwork_state.json"


def telegram_text_length(text):
    return len(text.encode("utf-16-le")) // 2


def split_telegram_text(text, max_length):
    chunks = []
    while text:
        chunk_length = 0
        split_at = 0
        last_whitespace = 0
        for index, character in enumerate(text):
            character_length = 2 if ord(character) > 0xFFFF else 1
            if chunk_length + character_length > max_length:
                break
            chunk_length += character_length
            split_at = index + 1
            if character.isspace():
                last_whitespace = split_at

        if split_at < len(text) and last_whitespace:
            split_at = last_whitespace
        if split_at == 0:
            raise ValueError("Telegram chunk limit is too small for the text.")

        chunks.append(text[:split_at])
        text = text[split_at:]
    return chunks


def format_job_messages(title, link, description):
    first_header = (
        "********** New Upwork Job **********\n"
        f"Title:\n{title}\n"
        "----------\n"
        f"Link:\n{link}\n"
        "----------\n"
        "Description:\n"
    )
    continuation_header = "Description (continued):\n"
    first_chunk_size = TELEGRAM_MESSAGE_LIMIT - telegram_text_length(first_header)
    continuation_chunk_size = (
        TELEGRAM_MESSAGE_LIMIT - telegram_text_length(continuation_header)
    )

    if first_chunk_size < 0 or (description and first_chunk_size == 0):
        raise ValueError("Job title and link leave no room for the description.")

    description_chunks = (
        split_telegram_text(description, first_chunk_size) if description else [""]
    )
    messages = [first_header + description_chunks[0]]

    if len(description_chunks) > 1:
        remaining_description = "".join(description_chunks[1:])
        messages.extend(
            continuation_header + chunk
            for chunk in split_telegram_text(
                remaining_description, continuation_chunk_size
            )
        )

    return messages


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
# todo: change the time of waiting between request refresh here
async def refresh_page(session, url):
    page = await session.fetch(
        url,
        wait=10_000,
        wait_selector=".job-tile-title",
        wait_selector_state="visible",
    )
    headers = page.css(".job-tile-title")
    if not headers:
        return ["", "", "", ""]

    descriptions = page.css('[data-test*="JobDescription"]')
    if not descriptions:
        descriptions = page.css(".text-body-sm")
    sub_url = page.css(".job-tile-title a::attr(href)").get()
    if not descriptions or not sub_url:
        return ["", "", "", ""]

    return [
        # because the span and a is inner of h2 so header[0].text won't solve the case
        headers[0].get_all_text(),
        descriptions[0].get_all_text(),
        page.urljoin(sub_url),
        datetime.datetime.now().__str__(),
    ]


def check_key_word(text, upwork_key):
    import re

    with open(upwork_key, "r") as file:
        lines = file.readlines()
        lines = [line.strip() for line in lines if line != ""]
        true_list = [re.search(line, text) != None for line in lines]
        return any(true_list)


def check_ethnic(page, settings):
    inviteSentThreshold = settings.get("inviteSentThreshold", 3)
    jobsPostedMustLarger = settings.get("jobsPostedMustLarger", 5)
    hireRateMustLarger = settings.get("hireRateMustLarger", 0.8)

    print(
        f"Will checking the condition: invite_sent <= {inviteSentThreshold} and jobs_hired (not job_posted) >= {jobsPostedMustLarger} and hire rate must be >= {hireRateMustLarger}"
    )
    invite_sents = page.css("section.air3-card-section.air3-grid-container")
    post_status_2 = page.css('[data-qa*="client-job-posting-stats"]')
    if not invite_sents or not post_status_2:
        return False

    invite_sent_match = re.search(r"Invites sent:\s*(\d+)", invite_sents[0].get_all_text())
    if not invite_sent_match:
        return False
    invite_sentNumber = int(invite_sent_match.group(1))
    post_status_text = post_status_2[0].get_all_text()
    jobs_posted_match = re.search(r"(\d+)\s+jobs? posted", post_status_text, re.I)
    hire_rate_match = re.search(
        r"(\d+(?:\.\d+)?)\s*%\s*hire rate", post_status_text, re.I
    )
    if not jobs_posted_match or not hire_rate_match:
        return False
    jobs_posted = int(jobs_posted_match.group(1))
    rate = float(hire_rate_match.group(1)) / 100

    print(
        "Combination properties: \ninvite_sent | jobs_hired | rate \n",
        f"{invite_sentNumber} | {jobs_posted * rate} | {rate}",
    )

    ethnicIsOk = invite_sentNumber <= inviteSentThreshold and (
        round(jobs_posted * rate) >= jobsPostedMustLarger and rate >= hireRateMustLarger
    )
    print("-----------\nCheck ethnic pass: ",ethnicIsOk,"\n")

    return ethnicIsOk


def check_costIsNegotiable(page, settings):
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
        f"Will checking the hourlyRate in range around {hourlyRate}$ // or the fixedRate is larger than {fixedThreshold}$ and the amount of this client has spent must larger than >= {amountMustSpent}"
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

    costType = "hourly" if page.css('[data-cy="clock-hourly"]') else "fixed"

    if costType == "hourly":
        hourly_amount_elements = page.xpath(
            '//li[.//*[@data-cy="clock-timelog"]]//strong'
        )

        if len(hourly_amount_elements) >= 2:
            amount_text_min = hourly_amount_elements[0].get_all_text().strip()
            amount_match_min = re.search(
                r"\d+(?:\.\d+)?", amount_text_min.replace(",", "")
            )
            amount_text_max = hourly_amount_elements[1].get_all_text().strip()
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

        client_spend_elements = page.css('[data-qa="client-spend"]')
        if client_spend_elements:
            amountSpent = parse_compact_currency(client_spend_elements[0].get_all_text())
            clientSpentOverMustSpend = (
                amountSpent is not None and amountSpent >= amountMustSpent
            )
            # because this case, the hourlyInRange may not exist dueto someone not mention specificly, if they mention specific then
        costCanNegotiable = (
            hourlyInRange or hourlyInRange == "not mentioned"
        ) and (clientSpentOverMustSpend or amountSpent is None) #some client don't want other know his spent so the amountSpent is None in these cases.

    else:
        fixed_containers = page.xpath('//*[@data-cy="fixed-price"]/..')
        if not fixed_containers:
            return False
        fixed_container = fixed_containers[0]
        fixed_price_text = fixed_container.get_all_text().strip()

        if fixed_price_text and "$" in fixed_price_text:
            fixed_price_candidates = page.xpath('//*[@data-cy="fixed-price"]/../strong')
            if fixed_price_candidates:
                fixed_price_text = fixed_price_candidates[0].get_all_text().strip()

        fixedCost = parse_compact_currency(fixed_price_text)

        client_spend_elements = page.css('[data-qa="client-spend"]')
        if client_spend_elements:
            amountSpent = parse_compact_currency(client_spend_elements[0].get_all_text())
            clientSpentOverMustSpend = (
                amountSpent is not None and amountSpent >= amountMustSpent
            )
        costCanNegotiable = (
            fixedCost is not None
            and fixedCost >= fixedThreshold
            and (clientSpentOverMustSpend or amountSpent is None)
        )

    print(f"Cost type: {costType}")
    print(f"The hourly is in range: {hourlyInRange}")
    print(f"Cost can be negotiated: {costCanNegotiable}")
    print(f"Amount spent: {amountSpent}")
    print(f"Client spent over must spend: {clientSpentOverMustSpend}")
    print(f"Fixed cost: {fixedCost}")

    print("-----------\nCheck cost pass: ",costCanNegotiable,"\n")

    return costCanNegotiable


async def checking_request_vs_proposal(session, url, settings, cache):

    global count
    # just call above at once, the call the refresh , put these function in a sub_def
    # when run this script automation, it will raise a browser every time; how can I work with the current task?
    #         if content exit or not exit, print the notification
    # os.walk, print the extracted data locally, or store it in a list for comparison.
    #     eachtime refresh page, get the newest element from, just capture the first element of that .
    mydata = await refresh_page(session, url)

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
        detail_page = await session.fetch(mydata[2])

        cache[0] = mydata[0]

        ethnicIsOk = check_ethnic(detail_page, settings)
        costCanNegotiable = check_costIsNegotiable(detail_page, settings)
        if ethnicIsOk and costCanNegotiable:
            # if is_edge_video_fullscreen():
            #     print("Playing sound..\n")
            #     play_sound.play_sound("note.mp3")
            # else:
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
            messages = format_job_messages(mydata[0], mydata[2], mydata[1])
            for message in messages:
                await send_more("5675222390", message)
        # pandas.DataFrame(data=mydata).to_csv(
        #     path_or_buf="output.csv", mode="a", index=False
        # )

    else:
        count = count + 1


async def login(session, username, password, state_path=SESSION_STATE_FILE):
    login_url = "https://www.upwork.com/ab/account-security/login"
    state_file_path = os.path.join(SCRAPLING_STATE_DIR, state_path)

    if os.path.isfile(state_file_path):
        await session.load_state(state_path)
        page = await session.fetch(login_url, solve_cloudflare=True)
        current_url = page.url
        if (
            "upwork.com" in current_url.lower()
            and "/ab/account-security/login" not in current_url.lower()
        ):
            print(f"Restored login state. Redirected to: {current_url}")
            await session.save_state(state_path)
            return

    async def enter_credentials(page):
        # todo: try to change timeout in ubuntu to wait_for the cloudFlare is bypassed in managed + embeded mode
        await page.locator("#username_username").wait_for(
            state="visible", timeout=20_000
        )
        await page.locator("#username_username").fill(username)
        await page.locator("#username_password_continue").click()
        await page.locator("#login_password").wait_for(
            state="visible", timeout=20_000
        )
        await page.locator("#login_password").fill(password)
        await page.locator("#login_control_continue").click()
        await page.wait_for_timeout(20_000)

    page = await session.fetch(
        login_url,
        page_action=enter_credentials,
        solve_cloudflare=True,
    )
    current_url = page.url
    if (
        "upwork.com" in current_url.lower()
        and "/ab/account-security/login" not in current_url.lower()
    ):
        print(f"Login successful. Redirected to: {current_url}")
    else:
        raise RuntimeError(
            f"Login did not complete; the browser remained on {current_url}"
        )
    await session.save_state(state_path)


def load_search_settings(path):
    with open(path, "r", encoding="utf-8") as settings_file:
        settings = json.load(settings_file)

    if isinstance(settings, dict):
        settings = [settings]
    if not isinstance(settings, list) or not settings:
        raise ValueError("upwork_key.json must contain one or more search settings.")

    for index, setting in enumerate(settings, start=1):
        if not isinstance(setting, dict):
            raise ValueError(f"Search setting {index} must be a JSON object.")
        if not isinstance(setting.get("url"), str) or not setting["url"].strip():
            raise ValueError(f"Search setting {index} must have a non-empty url.")

    return settings


async def monitor_search(session, settings, session_expires_at):
    cache = []
    while time.monotonic() < session_expires_at:
        await checking_request_vs_proposal(
            session, settings["url"], settings, cache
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

    async def main():
        username = os.getenv("UPWORK_USERNAME")
        password = os.getenv("UPWORK_PASSWORD")
        if not username or not password:
            raise RuntimeError("Set UPWORK_USERNAME and UPWORK_PASSWORD in .env")

        search_settings = load_search_settings("upwork_key.json")
        while True:
            async with AsyncStealthySession(
                headless=False,
                solve_cloudflare=True,
                max_pages=len(search_settings),
                # disable_resources=True,
                timeout=60_000,
                # extra_args=[
                #     "--disable-gpu",
                #     "--disable-software-rasterizer",
                #     "--disable-dev-shm-usage",
                #     "--no-zygote",
                #     "--single-process",
                #     "--renderer-process-limit=1",
                # ],
            ) as session:
                await login(session, username, password)
                session_expires_at = (
                    time.monotonic() + SESSION_REFRESH_INTERVAL_SECONDS
                )
                # when asyncio.create_task then it already creates 2 tabs here
                monitors = [
                    asyncio.create_task(
                        monitor_search(session, settings, session_expires_at)
                    )
                    for settings in search_settings
                ]
                try:
                    await asyncio.gather(*monitors)
                finally:
                    for monitor in monitors:
                        if not monitor.done():
                            monitor.cancel()
                    await asyncio.gather(*monitors, return_exceptions=True)

                await session.save_state(SESSION_STATE_FILE)
                print(
                    "Refreshing StealthySession after "
                    f"{SESSION_REFRESH_INTERVAL_SECONDS} seconds."
                )

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
