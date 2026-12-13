# Thamra 🌴

**Adopt a palm. Meet a family. Stay connected to Al Dhafra all year.**

## About

Thamra (ثمرة, "fruit") is a mobile-friendly web app that turns a single visit to the Liwa Festival into a year-long connection with an Al Dhafra farming family.

## The Problem

The festival takes place in winter; however, the date harvest happens in summer, so visitors leave before there is anything to buy, and farmers miss out on income when their audience is largest.

## Our Solution: Adopt a Palm

Thamra fixes this with *Adopt a Palm*. Each participating farm stall displays a QR code that visitors scan to discover the family's story, their farm, and the date varieties they grow, and then adopt a mature palm for the season. Adoption isn't limited to the festival: **palms can be adopted all year round**, so anyone can join at any time, whether or not they visited Liwa.

## How It Works

Throughout the year, adopters receive photo and video updates from the farm: from pollination and first fruit to ripening and harvest. At harvest, the dates from their own palm are delivered in a box carrying the family's name, and adopters are invited back for a harvest visit or the Liwa Date Festival.

## Explore and Gift

A seasonal calendar shows what is in season in Al Dhafra each month so visitors can keep ordering all year, while those who didn't meet a farm can browse by date variety, taste, location, and story. Palms can also be adopted as gifts for loved ones.

## Why It Matters

Thamra is a partnership with the community: farmers earn income before the harvest and gain loyal customers, visitors connect with the people behind their dates, and Al Dhafra's heritage is shared well beyond the festival grounds.
Team **Thamra**: Gomana Mohamed Saleh, Zein Rizk, Hala Saad, Rukhsana Akther Refah, Lureen Haddad.

> This is a working prototype for testing and the demo. Payment is pretend, and data is saved in small JSON files on the laptop that runs it.

---

## Run it

You need Python 3.10 or newer.

```bash
pip3 install -r requirements.txt
python3 -m streamlit run app.py
```

The app opens at https://thamra.streamlit.app/.

### Put it online (so testers can open it with a link or QR code)

We use **Streamlit Community Cloud** (free).

1. Make sure all these files are in the GitHub repo (with `app.py` at the top level) and pushed.
2. Go to **share.streamlit.io** and sign in with GitHub.
3. Click **Create app** → **Yup, I have an app** → pick the repo, branch `main`, file `app.py`.
4. In **App URL**, type a name such as `thamra` (the link becomes `thamra.streamlit.app`), then **Deploy**.
5. Open the link, log in as **team** (password `ctrlgreen2026`), and on the Team dashboard download the poster with the QR code.

Good to know:
- Everyone who opens the link shares the same app: a farmer's post reaches the testers who adopted that palm.
- The online app goes to sleep after a while with no visitors. Anyone can wake it with the button on the screen.
- When the app restarts, the test data is lost and the demo data comes back. Download feedback from the Team dashboard regularly.
- Every change you push to GitHub updates the online app within a minute.

### Try it on a phone without putting it online

When the app starts, the terminal also shows a **Network URL** such as `http://192.168.1.23:8501`. If the phone is on the **same Wi-Fi** as the laptop, open that address in the phone's browser. Keep the laptop running the whole time.

## Signing in

The app works like one you download: it opens with a short intro, then you **create an account** with your own name, username, email and password, and log in with your username (or email) and password.

**Farmers** don't sign up. On the welcome screen tap **I'm a partner farmer** and log in with the farm's account (give these to testers who should try the farmer side; they're also on the Team dashboard):

| Farm | Username | Password |
|---|---|---|
| Al Mansouri Family Farm | mansouri | thamra123 |
| Al Hameli Date Farm | hameli | thamra123 |
| Bin Saeed Oasis Farm | binsaeed | thamra123 |

Two ready-made visitor accounts are also there for the demo video: **hala** and **sara** (password thamra123). Sara already has a palm that Hala gifted her.

**Team account:** username **team**, password **ctrlgreen2026**. It opens a Team dashboard with the QR code and link for testers, a printable poster, testing numbers, tester feedback (download as CSV), and the reset button. Testers can't reset anything.

Testers stay logged in when they refresh the page (their login is kept in the link).

**How updates reach a visitor:** each palm gets a story of updates through the season, written for that person and matching their package: the name tag with their name, winter care, pollination, the baby palm (Legacy only), dates forming, ripening, harvest, the box packed, and delivery or pickup. In this prototype the visitor taps **Check for new updates** on their palm to receive the next one. Each update also arrives in the **Inbox** (the tab shows a red number). When a farmer posts from the farmer app, or marks a box as Packed or Shipped, it reaches the adopters the same way.

To put everything back to the start (for example before a new round of testing or before recording the video), log in as **team** and use **Reset the demo data**, or run `python3 -m core.seed`. This also removes accounts made while testing.

## Screens

Visitors have a tab bar at the bottom: **Home, Explore, My palms, Inbox, Profile**.

| Screen | File | What it does |
|---|---|---|
| Welcome | views/login.py | Intro slides, create an account, log in, farmer log in |
| Home | views/home.py | Adopt or gift, your palm, Discover Liwa, Dates of Liwa, the families, how it works |
| Explore | views/explore.py | All farms, with a filter by date type |
| Farm | views/farm_profile.py | Story, palms, season, visiting, news (step 1) |
| Pick your dates | views/dates.py | The farm's date types (step 2) |
| Choose a package | views/packages.py | For me or as a gift, box size, certificate (step 3) |
| Details | views/details.py | Gift details or your name, summary, payment (step 4) |
| It's official | views/certificate.py | Big sister reveal, certificate, gift link (step 5) |
| Gift | views/gift.py | What the person who gets a palm sees |
| My palms | views/my_palms.py | Palms growing for you, and gifts you sent |
| Palm | views/palm.py | The big sister explained, the season and what to look out for, farmer's updates, harvest box, certificate |
| Inbox | views/inbox.py | Messages: farmer updates, harvest box, gifts, new farm stories |
| Farm journal | views/journal.py | Stories the farmers share with everyone, with likes |
| Profile | views/profile.py | Your account and a menu: orders, notifications, invite friends, edit profile, password, help, rate, terms |
| Account screens | views/account.py | The screens behind the Profile menu (orders and receipts, notification settings, QR invite with WhatsApp, FAQ...) |
| Team dashboard | views/team.py | Team only: invite QR and poster, testing numbers, feedback, reset |
| Farmer app | views/farmer.py | Tabs: Overview (with thank-you notes), Share (palm update or farm story), Harvest, Farm |

## How the files fit together

```
app.py                 Login check, which screens each person may open, the tab bar
core/data.py           Reading and saving users, farms, adoptions and updates
core/seed.py           The demo data, the farmer accounts, and the reset
core/ui.py             Shared pieces: tab bar, top bar, cards, icons, timeline
core/art.py            The smiling palm and the farm pictures, drawn with code
core/certificate.py    Draws the certificate (PNG and PDF)
core/qr.py             Makes QR codes (certificate, invite)
core/poster.py         The printable 'Scan to try Thamra' poster
views/                 One file per screen
assets/style.css       Colours, fonts, buttons, cards (the Canva look)
assets/images/         Put real photos here (see below)
data/farms.json        The farms, their stories, big sisters and date types
data/packages.json     Packages and prices (they match our costs sheet)
data/liwa.json         The "Discover Liwa" stories on the Home screen
static/fonts/          Poppins and Lora fonts (free to use)
```

## For the designers

- **Colours:** change them at the top of `assets/style.css` (the `:root` part). Every screen updates.
- **Real photos:** save them in `assets/images/` with these names and the app uses them instead of the drawings:
  - farms: `farm_mansouri.jpg`, `farm_hameli.jpg`, `farm_binsaeed.jpg`
  - Discover Liwa: `liwa_oasis.jpg`, `liwa_festival.jpg`, `liwa_moreeb.jpg`, `liwa_palm.jpg`
  - your own palm artwork: `palm.png`
- **Words:** farm stories are in `data/farms.json`, the Liwa stories in `data/liwa.json`, prices in `data/packages.json`.

## Who commits what

The hackathon rules say every commit must come from a registered team member, so each person commits their own part from their own GitHub account.

| Person | Files |
|---|---|
| Programmer 1 | `app.py`, `core/`, `views/login.py`, `views/home.py`, `views/profile.py`, `views/team.py`, `requirements.txt`, `.streamlit/` |
| Programmer 2 | `views/explore.py`, `views/farm_profile.py`, `views/dates.py`, `views/packages.py`, `views/details.py` |
| Programmer 3 | `views/certificate.py`, `views/gift.py`, `views/my_palms.py`, `views/palm.py`, `views/inbox.py`, `views/journal.py`, `views/farmer.py` |
| Designers | `assets/style.css`, `assets/images/`, the text in `data/*.json` |
