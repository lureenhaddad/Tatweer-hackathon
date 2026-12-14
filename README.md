# Thamra · ثمرة

**Adopt a date palm on a Liwa family farm.** Thamra is our project for the Tatweer Hackathon (Track 2: From visitors to opportunity).

Visitors to Al Dhafra can adopt a date palm on a small Liwa family farm, or gift one to someone they love. Every adopter gets **their own palm** with a name tag, like "Sara · Nakhla #12". They get weekly updates from the farmer all season, an adoption certificate (English or Arabic), and a box of the palm's dates at harvest. The Legacy package also plants a baby palm next to their palm, in their name. Farmers have their own app: messages from adopters come first, then every adopted palm grouped by date type, with one-tap updates.

The whole app works in **Arabic and English** (Arabic is right to left).

Team **Ctrl + Green**: Gomana Mohamed Saleh (leader), Zein Rizk, Hala Saad, Rukhsana Akther Refah, Lureen Haddad.

> Payment is in test mode (nobody is charged), and data is saved in small JSON files on the computer that runs the app.

---

## Run it

You need Python 3.10 or newer.

```bash
pip3 install -r requirements.txt
python3 -m streamlit run app.py
```

The app opens at http://localhost:8501.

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

When the app opens it plays the short intro film over the whole screen (21 seconds, with Gulf-style oud and drum music, a sound button and a Skip button; there is no pause or seek), then asks for the language (العربية or English), then shows the log in page. People **create an account** with their name, username, email and password (the app checks the username is free, the email looks right, and shows how strong the password is). They log in with their username or email. **Forgot password?** gives a 6-digit code to set a new password (shown on screen, marked TEST MODE). After 5 wrong passwords, log in is paused for a minute.

New people get a short **tour** that lights up each part of the app. They can watch it again from Profile → Help → Show the tour again. Farmers get their own tour too.

**Farmers** don't sign up. On the log in page tap **I'm a partner farmer** and log in with the farm's account (give these to testers who should try the farmer side; they're also on the Team dashboard):

| Farm | Username | Password |
|---|---|---|
| Al Mansouri Family Farm | mansouri | thamra123 |
| Al Hameli Date Farm | hameli | thamra123 |
| Bin Saeed Oasis Farm | binsaeed | thamra123 |

Two ready-made visitor accounts are also there for the demo video: **hala** and **sara** (password thamra123). Sara already has a palm that Hala gifted her (Nakhla #12).

**Team account:** username **team**, password **ctrlgreen2026**. It opens a Team dashboard with the QR code and link for testers, a printable poster, testing numbers, tester feedback (download as CSV), and the reset button. Testers can't reset anything.

Testers stay logged in when they refresh the page (their login is kept in the link).

**How updates reach a visitor:** each palm gets about **28 weekly updates** through the season (they are in `data/season.json`, in English and Arabic): big moments (the name tag, first flowers, pollination, dates forming, ripening, harvest, the box), care (watering, trimming, compost, checks) and farm life (rain, the festival, a storm). They are written for that person and match their package (the baby palm only for Legacy, delivery or pickup). Each palm page shows a **palm check** card: the week of the season, last watered, what is happening now, the next big moment and the days to harvest. Tapping **Check for new updates** moves the palm one week forward. On top of that, the farmer can send **one-tap updates** (💧 Watered, ✂️ Trimmed, 🌼 Pollinated...) or their own photo and message, to one person or to all palms of a date type. Every update also arrives in the **Inbox** (the tab shows a red number).

**Gifts:** after paying, the sender gets a gift link to send (copy it, or share it on WhatsApp). The link opens the same intro film, then a page saying who sent the palm, then "Create my account" (their email is already filled in). After that they see confetti, their message and certificate, and the app opens with their palm and the tour.

To put everything back to the start (for example before a new round of testing or before recording the video), log in as **team** and use **Reset the demo data**, or run `python3 -m core.seed`. This also removes accounts made while testing.

## Screens

Visitors have a tab bar at the bottom: **Home, Explore, My palms, Inbox, Profile**.

| Screen | File | What it does |
|---|---|---|
| Intro | views/intro.py | The intro film, then choose Arabic or English |
| Log in | views/login.py | Log in, create an account, forgot password, farmer log in |
| Home | views/home.py | Adopt or gift, your palm, Discover Liwa, farm journal, Dates of Liwa, the families, the tour |
| Explore | views/explore.py | All farms, with a filter by date type |
| Farm | views/farm_profile.py | The family's story, their dates, visiting, journal; adopt or gift from this farm |
| Which dates? | views/dates.py | Step 1: pick the dates you love (or "Not sure") |
| Choose a farm | views/pick_farm.py | Step 2: the farms that grow those dates |
| Choose a package | views/packages.py | Step 3: package, certificate (digital or printed) and its language |
| Details | views/details.py | Step 4: name on the tag or gift details, address, summary, payment |
| It's official | views/certificate.py | Step 5: confetti, the certificate, the gift link to send |
| Gift | views/gift.py | What the person who gets a palm sees |
| My palms | views/my_palms.py | Palms growing for you, and gifts you sent |
| Palm | views/palm.py | Palm check, weekly updates, message the farmer, harvest box, certificate |
| Inbox | views/inbox.py | Farmer updates, harvest box, gifts, new farm stories |
| Farm journal | views/journal.py | Stories the farmers share with everyone, with likes |
| Profile | views/profile.py | Orders, notifications, invite friends, language, edit profile, password, tour, help, rate, terms |
| Account screens | views/account.py | The screens behind the Profile menu |
| Team dashboard | views/team.py | Team only: invite QR and poster, testing numbers, feedback, reset |
| Farmer app | views/farmer.py | Tabs: Home (messages first, then palms by date type), Share, Harvest, Farm |
| Farmer palm | views/farmer_palm.py | One palm: owner, their messages, one-tap updates, photo and message, box status |

The back button always returns to the screen you came from.

## How the files fit together

```
app.py                 Login check, which screens each person may open, the tab bar
core/data.py           Reading and saving users, farms, adoptions and updates
core/seed.py           The demo data, the farmer accounts, and the reset
core/ui.py             Shared pieces: language, back button, tab bar, tour, confetti, cards, icons
core/art.py            The palm and the farm pictures, drawn with code
core/certificate.py    Draws the certificate in English or Arabic (PNG and PDF)
core/qr.py             Makes QR codes (certificate, invite)
core/poster.py         The printable 'Scan to try Thamra' poster
views/                 One file per screen
assets/style.css       Colours, fonts, buttons, cards (the Canva look)
assets/images/         Put real photos here (see below)
data/farms.json        The farms, their stories and date types (English and Arabic)
data/packages.json     Packages and prices (they match our costs sheet)
data/season.json       The weekly updates of a season, and the farmer's one-tap updates
data/liwa.json         The "Discover Liwa" stories on the Home screen
static/intro.mp4       The intro film with its music
static/fonts/          Poppins, Lora and Tajawal (Arabic) fonts (free to use)
```

## For the designers

- **Colours:** change them at the top of `assets/style.css` (the `:root` part). Every screen updates.
- **Real photos:** save them in `assets/images/` with these names and the app uses them instead of the drawings:
  - farms: `farm_mansouri.jpg`, `farm_hameli.jpg`, `farm_binsaeed.jpg`
  - Discover Liwa: `liwa_oasis.jpg`, `liwa_festival.jpg`, `liwa_moreeb.jpg`, `liwa_palm.jpg`
  - your own palm artwork: `palm.png`
- **Words:** farm stories are in `data/farms.json`, the Liwa stories in `data/liwa.json`, the weekly updates in `data/season.json`, prices in `data/packages.json`. Each text has an English version and an Arabic one (the field ending in `_ar`).

## Example numbers

The numbers in the app are **examples** that match our cost sheet:

- Each farm takes **15 adoptions per season**. We chose 15 so a family can look after every adopted palm properly and send real weekly updates. A farm can take more or fewer: change `cap` for that farm in `data/farms.json`.
- Prices: AED 300 for the 3 kg packages, AED 550 for the 6 kg Family Box, AED 800 for Legacy, and AED 20 for a printed certificate (`data/packages.json`).
- Half of each payment goes to the family straight away, the other half at harvest.

## Who commits what

The hackathon rules say every commit must come from a registered team member, so each person commits their own part from their own GitHub account.

| Person | Files |
|---|---|
| Programmer 1 | `app.py`, `core/`, `views/intro.py`, `views/login.py`, `views/home.py`, `views/profile.py`, `views/account.py`, `views/team.py`, `requirements.txt`, `.streamlit/config.toml` |
| Programmer 2 | `views/explore.py`, `views/farm_profile.py`, `views/dates.py`, `views/pick_farm.py`, `views/packages.py`, `views/details.py` |
| Programmer 3 | `views/certificate.py`, `views/gift.py`, `views/my_palms.py`, `views/palm.py`, `views/inbox.py`, `views/journal.py`, `views/farmer.py`, `views/farmer_palm.py` |
| Designers | `assets/style.css`, `assets/images/`, the text in `data/*.json` |

## AI tools used

Claude (Anthropic) helped plan the screens, write and review the code, translate the app into Arabic, and draw the illustrations, the intro film and the certificate. The team designed the idea, the user flow, the Canva designs and the cost model, and tested the app.
