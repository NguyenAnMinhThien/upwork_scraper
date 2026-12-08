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

description = "Looking for a freelancer experienced in LinkedIn Boolean Search to identify people in the US who are actively looking for IT job opportunities. The freelancer will research relevant posts, profiles, and job-seeking activity, and collect their names, LinkedIn profile URLs, contact details (Main Need), IT skills, experience, and job preferences in an organized spreadsheet.".casefold()
keywords =  [
    "Twitter",
    "Facebook",
    "Indeed",
    "Airbnb",
    "Walmart",
    "Instagram",
    "eBay",
    "Zillow",
    "Amazon",
    "LinkedIn",
    "Baidu",
    "DuckDuckGo",
    "Pinterest",
    "Shopify",
    "OpenSea",
    "Google Travel",
    "AliExpress",
    "Google Images",
    "Alibaba",
    "Google Maps",
    "ZoomInfo",
    "Amazon ASIN",
    "Google Finance",
    "Tripadvisor",
    "Booking.com",
    "Glassdoor"
  ]
if any(keyword.casefold() in description for keyword in keywords):
    print("hoho")