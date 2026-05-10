# news headline fetcher
# fetches top indian headlines from newsapi.org by category
# the cool part - it saves headlines to a dated txt file every time you run it
# so over time you build up an archive of headlines by date

import requests
import json
import os
from datetime import datetime

CONFIG_FILE = "config.json"
SAVE_FOLDER = "headlines"
API_URL = "https://newsapi.org/v2/top-headlines"

# categories available on newsapi for india
CATEGORIES = {
    "1": ("technology",   "Technology"),
    "2": ("sports",       "Sports"),
    "3": ("general",      "India / General"),
    "4": ("business",     "Business"),
    "5": ("entertainment","Entertainment"),
}


# -------- api key setup --------

def load_config():
    if os.path.exists(CONFIG_FILE):
        f = open(CONFIG_FILE, "r")
        config = json.load(f)
        f.close()
        return config
    return {}


def save_config(config):
    f = open(CONFIG_FILE, "w")
    json.dump(config, f, indent=4)
    f.close()


def get_api_key():
    config = load_config()
    key = config.get("newsapi_key", "")

    if key != "":
        return key

    print("no api key found.")
    print("get a free key at: https://newsapi.org  (free plan: 100 requests/day)")
    print("")

    key = input("paste your api key: ").strip()

    if key == "":
        print("no key entered, cant continue")
        return None

    choice = input("save key for next time? (y/n): ").strip().lower()
    if choice == "y":
        config["newsapi_key"] = key
        save_config(config)
        print("key saved to config.json")

    return key


# -------- fetch --------

def fetch_headlines(api_key, category):
    params = {
        "apiKey": api_key,
        "country": "in",
        "category": category,
        "pageSize": 10
    }

    try:
        print("fetching headlines...")
        response = requests.get(API_URL, params=params, timeout=10)

        if response.status_code == 401:
            print("api key is invalid")
            return []

        if response.status_code == 426:
            print("free plan only supports country filter, upgrade for more")
            return []

        if response.status_code == 429:
            print("rate limit hit, try again later")
            return []

        data = response.json()

        if data.get("status") != "ok":
            print("api error: " + data.get("message", "something went wrong"))
            return []

        articles = data.get("articles", [])

        # sometimes newsapi sends removed articles with [Removed] title
        # filter those out
        clean = []
        for a in articles:
            title = a.get("title", "")
            if title and "[Removed]" not in title:
                clean.append(a)

        return clean

    except requests.exceptions.ConnectionError:
        print("no internet connection")
        return []
    except requests.exceptions.Timeout:
        print("request timed out, try again")
        return []
    except Exception as e:
        print("something went wrong: " + str(e))
        return []


# -------- display --------

def display_headlines(articles, label):
    if len(articles) == 0:
        print("no headlines to show")
        return

    today = datetime.now().strftime("%d %B %Y")

    print("")
    print("=" * 65)
    print("  " + label.upper() + "  |  " + today)
    print("=" * 65)

    for i in range(len(articles)):
        a = articles[i]
        title  = a.get("title", "no title")
        source = a.get("source", {}).get("name", "unknown")
        url    = a.get("url", "")

        print("")
        print(str(i + 1) + ".  " + title)
        print("    source : " + source)
        if url:
            print("    url    : " + url)

    print("")
    print("=" * 65)
    print("")


# -------- keyword filter --------

def filter_by_keyword(articles, keyword):
    keyword = keyword.lower().strip()
    results = []

    for a in articles:
        title = a.get("title", "")
        if title is None:
            title = ""

        desc = a.get("description", "")
        if desc is None:
            desc = ""

        # check in both title and description
        if keyword in title.lower() or keyword in desc.lower():
            results.append(a)

    return results


# -------- save to file --------

def save_to_file(articles, label):
    if len(articles) == 0:
        print("nothing to save")
        return

    # make the headlines folder if it doesnt exist
    if not os.path.exists(SAVE_FOLDER):
        os.makedirs(SAVE_FOLDER)

    today_date = datetime.now().strftime("%Y-%m-%d")
    now_full   = datetime.now().strftime("%d %B %Y, %I:%M %p")

    filename = SAVE_FOLDER + "/headlines_" + today_date + ".txt"

    # append if file exists so multiple fetches on same day stack in one file
    # this is how the archive builds up over time
    mode = "a" if os.path.exists(filename) else "w"

    f = open(filename, mode, encoding="utf-8")
    f.write("\n")
    f.write("=" * 65 + "\n")
    f.write("  " + label + "  |  " + now_full + "\n")
    f.write("=" * 65 + "\n")

    for i in range(len(articles)):
        a = articles[i]
        title  = a.get("title", "no title")
        source = a.get("source", {}).get("name", "unknown")
        url    = a.get("url", "")

        f.write("\n")
        f.write(str(i + 1) + ".  " + title + "\n")
        f.write("    source : " + source + "\n")
        if url:
            f.write("    url    : " + url + "\n")

    f.write("\n")
    f.close()

    print("saved to: " + filename)


# -------- main --------

print("=============================================")
print("      News Headline Fetcher — India          ")
print("=============================================")

api_key = get_api_key()
if api_key is None:
    exit()

current_articles = []
current_label = ""

while True:
    print("\n--- MENU ---")
    print("1. fetch headlines by category")
    print("2. filter current headlines by keyword")
    print("3. save current headlines to file")
    print("4. quit")

    choice = input("\nchoose (1-4): ").strip()

    if choice == "1":
        print("")
        print("pick a category:")
        for k in CATEGORIES:
            print(k + ". " + CATEGORIES[k][1])

        cat_choice = input("\nchoose: ").strip()

        if cat_choice not in CATEGORIES:
            print("invalid choice")
            continue

        slug, label = CATEGORIES[cat_choice]
        current_label = label
        current_articles = fetch_headlines(api_key, slug)
        display_headlines(current_articles, label)

    elif choice == "2":
        if len(current_articles) == 0:
            print("fetch some headlines first using option 1")
            continue

        keyword = input("enter keyword: ").strip()
        if keyword == "":
            print("please type a keyword")
            continue

        filtered = filter_by_keyword(current_articles, keyword)

        if len(filtered) == 0:
            print("no headlines matched: " + keyword)
        else:
            print(str(len(filtered)) + " headline(s) matched")
            display_headlines(filtered, current_label + " – keyword: " + keyword)

    elif choice == "3":
        if len(current_articles) == 0:
            print("nothing to save, fetch headlines first")
            continue

        save_to_file(current_articles, current_label)

    elif choice == "4":
        print("bye!")
        break

    else:
        print("please pick 1, 2, 3 or 4")
