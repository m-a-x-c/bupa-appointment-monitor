import csv
import os
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

url = "https://bmvs.onlineappointmentscheduling.net.au/oasis/Location.aspx"

cookies = {
    "ASP.NET_SessionId": "t5b2jtxyqwqyxbzhsohkw5kp",
    "VisaBookingType": "AU",
    ".ASPXAUTH": "59CC8EF0ECD70B5E460EEBCF03F4863276E90D1A346F370D0BC8637210FC027AD2B198D598E361782A229A7BB62D70AF11AB557C1EF6D5606A8A91109078BB3C8FFE4C58446C87FB4EB54D553FD0E2F24E2D4316C55D67B7805E8B2A35A053743D6AF41DE2F7F790B49F",
    "AWSALB": "62jjJypolekz011b/SU409txwm/mp6oSJUZ7j2JPq1G72u65e67nGeqNBp00EaQrHmbpsI0TJTNicsSnV5cdmxOUu4KoWiQ+QBOWaUAdNtyY/LUwNLHe4w0e0X41",
    "AWSALBCORS": "62jjJypolekz011b/SU409txwm/mp6oSJUZ7j2JPq1G72u65e67nGeqNBp00EaQrHmbpsI0TJTNicsSnV5cdmxOUu4KoWiQ+QBOWaUAdNtyY/LUwNLHe4w0e0X41",
}

base_headers = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "accept-encoding": "gzip, deflate, br, zstd",
    "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
    "sec-ch-ua": '"Google Chrome";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "upgrade-insecure-requests": "1",
}

target_names = ["Perth", "Mount Hawthorn", "Booragoon", "Fremantle", "Bunbury"]
csv_path = os.path.join(os.path.dirname(__file__), "availability.csv")

def check():
    session = requests.Session()
    session.cookies.update(cookies)
    session.headers.update(base_headers)

    get_response = session.get(url, headers={"sec-fetch-dest": "document", "sec-fetch-mode": "navigate", "sec-fetch-site": "none"})
    soup = BeautifulSoup(get_response.text, "html.parser")

    def get_hidden(name):
        el = soup.find("input", {"name": name})
        if el is None:
            raise ValueError(f"Hidden field '{name}' not found — session may have expired")
        return el.get("value", "")

    payload = {
        "__EVENTTARGET": "",
        "__EVENTARGUMENT": "",
        "__VIEWSTATE": get_hidden("__VIEWSTATE"),
        "__VIEWSTATEGENERATOR": get_hidden("__VIEWSTATEGENERATOR"),
        "__EVENTVALIDATION": get_hidden("__EVENTVALIDATION"),
        "ctl00$ContentPlaceHolder1$SelectLocation1$txtSuburb": "6000",
        "ctl00$ContentPlaceHolder1$SelectLocation1$ddlState": "WA",
        "ctl00$ContentPlaceHolder1$SelectLocation1$btnSearch": "search",
        "ctl00$ContentPlaceHolder1$SelectLocation1$hdnSearchCoord": "-31.955,115.855",
        "ctl00$ContentPlaceHolder1$hdnLocationID": "",
    }

    post_response = session.post(url, headers={
        "cache-control": "max-age=0",
        "content-type": "application/x-www-form-urlencoded",
        "origin": "https://bmvs.onlineappointmentscheduling.net.au",
        "referer": url,
        "priority": "u=0, i",
        "sec-fetch-dest": "document",
        "sec-fetch-mode": "navigate",
        "sec-fetch-site": "same-origin",
        "sec-fetch-user": "?1",
    }, data=payload)

    result_soup = BeautifulSoup(post_response.text, "html.parser")
    rows = result_soup.select("tr.trlocation")

    if not rows:
        print("No location rows found — session may have expired.")
        return

    availability_map = {}
    for row in rows:
        name_label = row.select_one("label.tdlocNameTitle")
        name = name_label.get_text(strip=True) if name_label else ""
        if name in target_names:
            avail_span = row.select_one("td.tdloc_availability span")
            availability_map[name] = avail_span.get_text(separator=" ", strip=True) if avail_span else "?"

    parts = [f"{name}: {availability_map.get(name, 'not found')}" for name in target_names]
    print(" | ".join(parts))

    write_header = not os.path.exists(csv_path)
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["timestamp"] + target_names)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S")] + [availability_map.get(n, "not found") for n in target_names])

while True:
    check()
    time.sleep(30)
