import requests, asyncio
import tkinter as tk

def check_actual_version():
    actual_version = requests.get("https://raw.github.com/booksya29/BobSnailRelease/main/version.txt").text.strip()
    with open("version.txt", 'rt') as f:
        current_version = f.read() 
    if actual_version != current_version:
        return False
    else:
        return True

async def set_new_addr():
    update_b = check_actual_version()
    if update_b:
        print("Встановлена актуальна версія програми")
        return True
    url = "https://github.com/booksya29/BobSnailRelease/raw/refs/heads/main/BobSnailParser.exe"
    new_exe = requests.get(url)
    with open("BobSnailParser.exe", 'wb') as f:
        f.write(url)
    print("Встановлена актуальна версія")