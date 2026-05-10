# News Headline Fetcher

fetches top indian headlines from newsapi.org by category — tech, sports, business, entertainment, general. the thing that makes this a bit more interesting than a basic news fetcher is the **dated file archive**: every time you save headlines, they go into a `.txt` file named after today's date inside a `headlines/` folder. run it every day and you end up with a growing archive of headlines over time.

## Features

- fetch top 10 headlines by category (Technology, Sports, Business, Entertainment, India/General)
- clean terminal output — numbered list with source and url
- filter current headlines by keyword (searches both title and description)
- save headlines to `headlines/headlines_YYYY-MM-DD.txt`
- if you fetch and save multiple times in a day, everything appends to the same daily file
- handles api errors, rate limits, and no internet cleanly

## Setup

**1. get a free api key**

go to [newsapi.org](https://newsapi.org) and sign up. free plan gives 100 requests/day.

**2. install dependencies**

```
pip install -r requirements.txt
```

only `requests` is needed — everything else is built into python.

**3. run**

```
python news.py
```

first run asks for your api key. say `y` to save it to `config.json` so you dont have to paste it every time. `config.json` is gitignored so your key never goes on github.

or copy the example file manually:

```
cp config.example.json config.json
```

then paste your key inside.

## How the archive works

every time you save headlines the program checks if a file for today already exists inside `headlines/`. if yes, it appends. if no, it creates a new one. so after a week of use your folder looks like:

```
headlines/
  headlines_2025-05-08.txt
  headlines_2025-05-09.txt
  headlines_2025-05-10.txt
```

each file has everything you fetched that day — different categories, different times — all in one readable file.

## Example output

```
=================================================================
  TECHNOLOGY  |  10 May 2025
=================================================================

1.  India's semiconductor push gets a ₹76,000 crore boost
    source : The Hindu
    url    : https://...

2.  Jio launches AI-powered 5G features across 50 cities
    source : NDTV
    url    : https://...
```

## What i learned building this

- working with newsapi and filtering results by country and category
- handling articles that come back as `[Removed]` — had to filter those out manually
- using append mode in file writing so same-day fetches dont overwrite each other
- `os.makedirs()` to create the headlines folder automatically if it doesnt exist
- keeping api keys out of the code using a separate config file

## What i want to add next

- auto-save after every fetch without asking
- search across saved archive files by keyword
- show how many requests i have left today
