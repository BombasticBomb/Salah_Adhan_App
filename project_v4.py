import requests
from requests.exceptions import ConnectionError, Timeout
from datetime import datetime, time as dtime, date
import time
import pygame
import threading
import json
import sys

#Interet connection check
def is_connected(url="https://www.google.com/", timeout=3):
    try:
        response = requests.head(url, timeout=timeout)
        return response.status_code == 200
    except (ConnectionError, Timeout):
        return False
    
    
    
# Prayer names (order matters)
prayer_names = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]

def fetch_aladhan_api(LAT, LNG, url, method, school, timezone):
    #Adhan Setup
    params = {
        "latitude": LAT,
        "longitude": LNG,
        "method": method,     
        "school": school,      
        "timezonestring": timezone
    }

    response = requests.get(url, params=params)
    data = response.json()
    timings = data["data"]["timings"]

    

    prayertimes = []
    for name in prayer_names:
        prayertimes.append(datetime.strptime(timings[name], "%H:%M").time())

    return prayertimes

LAT = 32.987937927246094
LNG = -96.77865600585938
url = "https://api.aladhan.com/v1/timings"
method = 2 #Default ISNA, choose method based on geolocation
school = 0 #Choose Maddhab
timezone = "America/Chicago" #CST Timezone

#Fetch data if internet is available, else use json
if is_connected():
    print("Internet Connected! Requesting Adhan data...")
    prayertimes = fetch_aladhan_api(LAT, LNG, url, method, school, timezone)
    print("Adhan data received!")

    #Write to json
    adhan_data = {
        "Date": str(date.today()),
        "Fajr": prayertimes[0].strftime('%H:%M'),
        "Dhuhr": prayertimes[1].strftime('%H:%M'),
        "Asr": prayertimes[2].strftime('%H:%M'),
        "Maghrib": prayertimes[3].strftime('%H:%M'),
        "Isha": prayertimes[4].strftime('%H:%M')
    }
    with open("adhan_data.json", mode="w", encoding="utf-8") as write_file:
        json.dump(adhan_data, write_file, indent=4)
        
else:
    print("Internet Unavailable! Reading from json file!")
    with open("adhan_data.json", mode="r", encoding="utf-8") as read_file:
        loaded_data = json.load(read_file)
        prayertimes = []
        for name in prayer_names:
            prayertimes.append(datetime.strptime(loaded_data[name], "%H:%M").time())


#Adhan setup
# Initialize with a larger buffer to prevent crackling/stuttering
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=4096)
adhan = pygame.mixer.Sound("adhan.mp3")
adhan.stop()
piano = pygame.mixer.Sound("piano.mp3")
piano.stop()
alarm = pygame.mixer.Sound("alarm.mp3")
alarm.stop()

current_hour = 0
current_minute = 0
current_second = 0
al1_hour, al1_minute, al1_second = 23, 11, 0
al2_hour, al2_minute, al2_second = 23, 13, 0

print("\nPrayer Times (24-hour format)")
print("----------------------------")
for name, t in zip(prayer_names, prayertimes):
    print(f"{name:<10}: {t.strftime('%H:%M')}")
print("----------------------------\n")

def adhan_alarm():
        while True:
            now = datetime.now().time()
            current_hour = now.hour
            current_minute = now.minute
            current_second = now.second
            now = now.strftime("%H:%M:%S")
            
            #Alarm 1
            if(current_hour == al1_hour and current_minute == al1_minute and current_second == al1_second):
                   adhan.play()
            if(current_hour == al2_hour and current_minute == al2_minute and current_second == al2_second):
                   adhan.play()
            
            for prayertime in prayertimes:
                if(current_hour == prayertime.hour and current_minute == prayertime.minute and current_second == prayertime.second):
                    print(f"\rTime: {now}", end="")
                    print("\n*****************")
                    print(f"*It's time for Salah!")
                    print("*****************")
                    adhan.play()

                else:
                    print(f"\rTime: {now}", end="")
            time.sleep(1)


#Start timer thread
adhan_alarm_thread = threading.Thread(target=adhan_alarm, daemon=True)
adhan_alarm_thread.start()



#Keep main thread busy
while True:
    try:
        time.sleep(10)
    except KeyboardInterrupt as e:
        print("\nYou quit the program")
        sys.exit()
