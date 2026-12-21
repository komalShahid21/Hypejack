<div align="center">

<img src="docs/logo.svg" width="110" alt="Hypejack logo">

# Hypejack

**Type your product. See which YouTubers to approach.**

[![Open the app](https://img.shields.io/badge/Open_the_app-e0175e?style=for-the-badge)](https://komalshahid21.github.io/Hypejack/)
[![Read the notebook](https://img.shields.io/badge/Read_the_notebook-24123a?style=for-the-badge)](YouTuber_Ad_Recommender.ipynb)

<img src="docs/demo.gif" width="800" alt="Searching for perfume, filtering to Pakistan, finding similar channels and comparing a shortlist">

<sub>The prices in this demo are made-up examples, not real quotes from these channels.</sub>

</div>

## Try it now

Click one. The app opens with the search already done.

| I sell... | Everywhere | In Pakistan | In India |
|---|---|---|---|
| Perfume | [Open](https://komalshahid21.github.io/Hypejack/#q=perfume) | [Open](https://komalshahid21.github.io/Hypejack/#q=perfume&country=PK) | [Open](https://komalshahid21.github.io/Hypejack/#q=perfume&country=IN) |
| Shampoo | [Open](https://komalshahid21.github.io/Hypejack/#q=shampoo) | [Open](https://komalshahid21.github.io/Hypejack/#q=shampoo&country=PK) | [Open](https://komalshahid21.github.io/Hypejack/#q=shampoo&country=IN) |
| Sneakers | [Open](https://komalshahid21.github.io/Hypejack/#q=sneakers) | [Open](https://komalshahid21.github.io/Hypejack/#q=sneakers&country=PK) | [Open](https://komalshahid21.github.io/Hypejack/#q=sneakers&country=IN) |
| Laptops | [Open](https://komalshahid21.github.io/Hypejack/#q=laptop) | [Open](https://komalshahid21.github.io/Hypejack/#q=laptop&country=PK) | [Open](https://komalshahid21.github.io/Hypejack/#q=laptop&country=IN) |

## What it does

- **Understands products.** It handles spelling mistakes (`perfum`) and Hindi (`परफ्यूम`), and says so when it does not know a product.
- **Fits the product, not just the category.** Perfume leads to makeup and shopping channels, shampoo to hair channels.
- **Filters strictly by country.** Choosing Pakistan hides channels listed under several countries, unless you ask for them.
- **Ranks by your goal:** biggest audience, best performers, or a balance.
- **Finds similar channels** to one you already like.
- **Writes the first message** in English or Roman Urdu.
- **Keeps a shortlist.** Compare channels side by side, track replies, work out the price per 1,000 views, and download it for Excel.
- **Checks any channel.** Enter subscribers and views to see if the views are good for that size.

<details>
<summary><b>See the screens</b></summary>
<br>

| Results | Shortlist (example prices) |
|---|---|
| <img src="docs/results.png" alt="Results for perfume"> | <img src="docs/shortlist.png" alt="Shortlist with a comparison table"> |

</details>

## How it works

```mermaid
flowchart LR
    A[1,345 rows of data] --> B[Clean: 1,080 channels]
    B --> C[Regression:<br>expected views]
    B --> D[Topic and<br>country rules]
    P([Your product]) --> M[Match to a category]
    M --> R[Rank channels]
    C --> R
    D --> R
    R --> S([Shortlist])
```

Python prepares the data in the notebook. The app is one HTML file, so it needs no server, account or API key. Your shortlist stays in your own browser.

<details>
<summary><b>Which models were tested, and which won?</b></summary>
<br>

| Task | Models tried | Chosen | Result on unseen channels |
|---|---|---|---|
| Expected views | 9 | Multiple Linear Regression | R² 0.92 |
| Category from the channel name | 3 | Logistic Regression | 96% accuracy |
| Category from numbers only | 8 | None, too weak | Macro F1 about 0.26 (cross-validation) |
| Groups of channels | K-Means, k = 2 to 8 | k = 3 | Silhouette 0.36 (no unseen test) |

The app uses the regression. It compares a channel's real views with the views expected for its size. The 96% is helped by the many channels that have their category in their name, and the notebook tests that too.

</details>

<details>
<summary><b>How is the score calculated?</b></summary>
<br>

**Reach** (audience size) and **Performance** (views against what is expected) both run from 0 to 100 within a category.

| Goal | Reach | Performance |
|---|---|---|
| Balanced | 60% | 40% |
| Biggest audience | 90% | 10% |
| Best performers | 25% | 75% |

A channel whose topic fits the product gets 20 extra points. These weights are a choice, not learned from past ad results.

</details>

## How it compares

Similar tools exist, and the paid ones cover far more channels. Hypejack is a small, free project you can read and change. Checked in December 2026:

| Tool | What it is | Cost |
|---|---|---|
| [Channel Crawler](https://channelcrawler.com) | Search over 40M+ YouTube channels | From $59 a month, billed yearly |
| [Modash](https://www.modash.io/pricing) | Creator search and campaign tools | From $199 a month |
| [Heepsy](https://www.heepsy.com/pricing) | Instagram, TikTok and YouTube search | Free plan, then from $69 a month, billed yearly |
| [Walee](https://walee.pk) | Campaigns with creators in Pakistan and the Middle East | Contact them |
| **Hypejack** | Product to YouTuber, over 1,009 channels | Free, with the code here |

## Run it yourself

**Just the app:** download [`Hypejack.html`](Hypejack.html) and double-click it.

**The notebook:**

```bash
git clone https://github.com/komalShahid21/Hypejack.git
cd Hypejack
pip install -r requirements.txt
jupyter notebook YouTuber_Ad_Recommender.ipynb
```

Choose **Run All**. The last code cell rebuilds `Hypejack.html` and opens it.

| File | What it is |
|---|---|
| `Hypejack.html` | The app |
| `YouTuber_Ad_Recommender.ipynb` | Cleaning, charts, models and the code that builds the app |
| `youtubers_data.csv` | The data, collected with the YouTube Data API |
| `youtube_ad_recommender_all_in_one.py` | The first version of the project |

## Good to know

- The data has **no emails or phone numbers**. A button opens the channel's About section on YouTube, where some owners list one.
- Only **48 channels** were checked by hand. The rest are judged by name and listed country, which can be wrong.
- Pakistan has few channels here. Perfume finds only two small beauty channels.
- Subscriber and view counts are a snapshot, so check recent videos before you pay anyone.
- It ranks who to approach. It does not predict sales.

## Where the data comes from

I collected it myself with the [YouTube Data API](https://developers.google.com/youtube/v3), using a Google Cloud project. The file has 1,345 rows: channel name, link, subscribers, total views, category and the country it was listed under. Cleaning leaves 1,080 channels, and the app uses 1,009 of them. This project is not affiliated with YouTube or Google.

**Next idea:** collect more channels, their real country and their recent views.
