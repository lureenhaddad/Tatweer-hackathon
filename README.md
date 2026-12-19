<p align="center">
  <img src="assets/thamra_banner.png" alt="Thamra: adopt a palm on a Liwa family farm" width="100%">
</p>

<h1 align="center">Thamra · ثمرة</h1>

<p align="center">
  <b>Adopt a date palm on a Liwa family farm, follow it through the season and receive its dates.</b><br>
  A mobile-friendly web app for Al Dhafra, in Arabic and English.
</p>

<p align="center">
  <a href="https://thamra.streamlit.app/"><b>Open the live app →</b></a>
</p>

<p align="center">
  <a href="https://youtu.be/bWvxySZfTlI">Video</a> ·
  <a href="JUDGES.md">For judges</a> ·
  <a href="#packages">Packages</a> ·
  <a href="#costs">Costs</a> ·
  <a href="#partnership">Partnership</a> ·
  <a href="Thamra_costs.xlsx">Cost model</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/العربية_·_English-RTL-2f5d3a" alt="Arabic and English">
</p>

## About

Thamra (ثمرة, "fruit") is a mobile-friendly web app that turns a single visit to the Liwa Festival into a year-long connection with an Al Dhafra farming family.

## The Problem

The festival takes place in winter; however, the date harvest happens in summer, so visitors leave before there is anything to buy, and farmers miss out on income when their audience is largest.

## Our Solution: Adopt a Palm

Thamra fixes this with *Adopt a Palm*. Each participating farm stall displays a QR code that visitors scan to discover the family's story, their farm, and the date varieties they grow, and then adopt a mature palm for the season. Adoption isn't limited to the festival: **palms can be adopted all year round**, so anyone can join at any time, whether or not they visited Liwa.

## How It Works

Throughout the year, adopters receive photo and video updates from the farm: from pollination and first fruit to ripening and harvest. At harvest, the dates from their own palm are delivered in a box carrying the family's name, and adopters are invited back for a harvest visit or the Liwa Date Festival.

## Explore and Gift

Users can explore participating Al Dhafra farms and browse by date variety, taste, location, and story, whether or not they met the family at the festival. Each farm profile shares the family's story and the dates they grow, so visitors can find a farm that feels right and adopt a palm at any time of year. Palms can also be adopted as gifts for loved ones.
## Why It Matters

Thamra is a partnership with the community: farmers earn income before the harvest and gain loyal customers, visitors connect with the people behind their dates, and Al Dhafra's heritage is shared well beyond the festival grounds.

## What makes Thamra different

*Adopt a tree* platforms already exist around the world, such as *CrowdFarming*, but Thamra doesn't just sell dates. It gives people a family, a farm and a reason to come back. Our connection begins face to face at the Liwa Festival, where a visitor meets the family, hears their story and adopts a palm on the spot, and it fills the gap between the winter festival and the summer harvest, when farmers need income most. Our Legacy package goes further with the *sister palm*: an offshoot of the adopted palm, planted and cared for in the adopter's name, which is exactly how farmers have always grown new date palms. Adopters don't just receive a box, they help plant the next generation of Al Dhafra's palms, while local youth tell the farm's story and every box carries the name of the family who grew it. With Thamra, one festival visit becomes a lasting bond with the land and the people who care for it.

--- 
Team **Thamra**: Gomana Mohamed Saleh, Zein Rizk, Hala Saad, Rukhsana Akther Refah, Lureen Haddad.

> This is a working prototype for testing and the demo. Payment is pretend, and data is saved in small JSON files on the laptop that runs it.

---
## Scalability

Thamra is designed to grow by adding farms, not by overloading the ones we already have. Each farm is capped at 17 adoptions per season, so the workload for any one family (updates, packing, deliveries) stays manageable no matter how many farms join, and the numbers in our budget hold for every new farm. Our costs grow in a predictable way: the AED 8,350 yearly running cost is covered by 14 full farms through our 10% commission, so each farm beyond that adds to Thamra's income while the family keeps its share. Real-world edge cases are built into the model, since tree maintenance is prorated by each adopter's share of the harvest and every adopter takes only 5 or 10 kg of a palm's estimated 60 kg yearly yield, which leaves room for a weaker harvest. Following our ADAFSA engineer's advice, we plan to start with a limited field pilot at a few Al Dhafra farms, then expand once we have seen real costs, participation and adopter satisfaction. Today's prototype stores its data in JSON files, which suits a demo; as users and farms grow, we would move to a hosted database, keeping hosting costs low (about AED 1,200 a year in our estimate).

## Packages
 
Adopters choose a package for themselves or as a gift. The options shown depend on who the palm is for.
 
| Package | For me | As a gift | Dates | Delivery | Price (AED) |
|---|:---:|:---:|:---:|---|---:|
| **5 kg Starter, Self Pickup** | ✅ | | 5 kg | Collect at the farm | 260 |
| **5 kg Starter, Courier Delivery** | ✅ | | 5 kg | Courier to your door | 260 |
| **5 kg Gift Box** | | ✅ | 5 kg | Sent to your loved one in a gift box with a note card | 260 |
| **10 kg Family / Gift Box** ⭐ *Best value* | ✅ | ✅ | 10 kg | Delivered in a gift box | 420 |
| **10 kg Legacy** 🌱 | ✅ | ✅ | 10 kg | Delivered, plus a baby palm planted in your name | 650 |
 
**Certificate:** every adoption comes with a certificate. A digital one is free and arrives right away, and a printed one costs +AED 20 and comes with the dates.
 
Every box carries the family's name, and adopters receive photo and video updates from the farm throughout the season.
 
## Costs
 
Full numbers are in [Thamra_costs.xlsx](Thamra_costs.xlsx) (farmer budget, palm yield and care, and a 1-17 adoption case table).
 
### Farmer budget (current)
 
Each adoption is priced by package: **5 kg Starter/Gift AED 260**, **10 kg Family AED 420** and **10 kg Legacy AED 650** (with a sister palm planted), averaging **AED 370**. From each price we subtract:
 
* the dates (valued at AED 17/kg)
* packaging (AED 16 standard, AED 20 gift)
* tree maintenance (AED 60 per palm per year, shared by harvest: AED 5 for 5 kg, AED 10 for 10 kg)
* harvest and youth media (AED 28)
* courier delivery (AED 15, free for farm pickup)
* a ~3% payment fee
 
At the cap of **17 adoptions per farm** (which keeps updates personal), a farm collects about **AED 6,290** in revenue against **AED 4,084.25** in direct costs (AED 240.25 per adoption on average). That leaves **AED 2,205.75** before Thamra's 10% commission (AED 629), so the family keeps **AED 1,576.75**. They profit from the very first adoption (AED 92.75 after commission). Half of the revenue is paid upfront after the festival, so families have cash before summer, and the rest is paid at harvest.
 
### Thamra running costs (current)
 
Thamra earns a 10% commission on adoption sales, per farm, per season. Yearly running costs are **AED 8,350**: AED 1,200 hosting and database, AED 100 domain, AED 600 emails and notifications, AED 6,000 part-time support and farm onboarding, and AED 450 festival setup and QR sign. A full farm (17 adoptions) generates AED 629 in commission, so Thamra breaks even at **14 full farms** (AED 8,350 ÷ AED 629 ≈ 13.3).
 
### What changed since Milestone 3
 
| | Milestone 3 | Now |
|---|---|---|
| Packages | 3 kg AED 200 / 6 kg AED 450 / 6 kg AED 700 | 5 kg AED 260 / 10 kg AED 420 / 10 kg AED 650 |
| Tree maintenance | Charged in full on every adoption | AED 60 per palm per year, shared by harvest share |
| Avg. direct cost per adoption | AED 293.25 | AED 240.25 |
| Festival setup and QR sign (AED 450) | Paid by the farmer | Paid by Thamra |
| Thamra running costs | AED 7,900 per year | AED 8,350 per year |
| Break-even | 14 full farms | 14 full farms |
| Family keeps per full farm | AED 1,759.15 | AED 1,576.75, but profitable from adoption #1 |
 
## Changes since Milestone 3
 
* **ADAFSA engineer feedback:** Validated yield (60 kg/year per mature palm) and care assumptions with an ADAFSA agricultural engineer (see Partnership below), separating tree maintenance onto its own `Palm Yield & Care` tab.
* **Prices & package sizes:** Kept the 17-adoption cap and updated the tiers (5 kg Starter/Gift at AED 260, 10 kg Family at AED 420, 10 kg Legacy at AED 650; avg. AED 370).
* **Prorated tree maintenance:** Added AED 60/year per palm maintenance, prorated by harvest share (AED 5 for 5 kg, AED 10 for 10 kg) instead of double-charging per adoption—lowering avg. direct cost from AED 293.25 to AED 240.25.
* **Farmer-first budget & 1–17 case table:** Moved the AED 450 Liwa festival setup/QR sign cost to Thamra’s running costs (AED 8,350/year; break-even at 14 full farms) and added a `Case Table (1-17)` tab. Farmers now profit from adoption #1 (+AED 92.75 net per adoption; +AED 1,576.75 at 17).

## Partnership
We shared Thamra with Eng. Mamoon Haddadin, an agricultural engineer in the Plant Extension and Health Services Division at the Abu Dhabi Agriculture and Food Safety Authority (ADAFSA). He reviewed our proposal and prototype and replied on 18 December 2026 with written recommendations for farms in Al Dhafra: run a limited field pilot, design realistic and transparent packages, include palm-care updates, photos and videos in the price, and test feasibility before scaling. He also offered technical guidance on our packages and field pilot. 

Proof: [ADAFSA Engineer Feedback Email (18 Dec 2026)](Proof_of_partnership.pdf)
---

## Run it

You need Python 3.10 or newer.

```bash
pip3 install -r requirements.txt
python3 -m streamlit run app.py
```

Try the app: https://thamra.streamlit.app/.

| | |
|---|---|
| <img src="assets/thamra_poster.png" width="250"> | **Scan to try Thamra**<br>Open the camera on your phone and point it at the code.<br><br>[Printable poster (PDF)](assets/thamra_poster.png) |

Watch the video walkthrough of Thamra here: https://www.youtube.com/watch?v=SjKgwKP3pRA.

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

## Signing in

The app works like one you download: it opens with a short intro, then you **create an account** with your own name, username, email and password, and log in with your username (or email) and password.

**Farmers** don't sign up. On the welcome screen tap **I'm a partner farmer** and log in with the farm's account (give these to testers who should try the farmer side; they're also on the Team dashboard):

| Farm | Username | Password |
|---|---|---|
| Al Mansouri Family Farm | mansouri | thamra123 |
| Al Hameli Date Farm | hameli | thamra123 |
| Bin Saeed Oasis Farm | binsaeed | thamra123 |

Two ready-made visitor accounts are also there for the demo video: **hala** and **sara** (password thamra123). Sara already has a palm that Hala gifted her.
Testers stay logged in when they refresh the page (their login is kept in the link).

**How updates reach a visitor:** each palm gets a story of updates through the season, written for that person and matching their package: the name tag with their name, winter care, pollination, the baby palm (Legacy only), dates forming, ripening, harvest, the box packed, and delivery or pickup. In this prototype the visitor taps **Check for new updates** on their palm to receive the next one. Each update also arrives in the **Inbox** (the tab shows a red number). When a farmer posts from the farmer app, or marks a box as Packed or Shipped, it reaches the adopters the same way.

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

## Thamra - User Testing & Feedback Notes

We tested the Thamra prototype (`https://thamra.streamlit.app/`) with three types of real reviewers and updated our pricing, budget model, and roadmap directly based on what we learned.

### 1. ADAFSA Agricultural Engineer (Eng. Mamoon Haddadin)
* **Who:** Agricultural Engineer, Plant Extension & Health Services Division, Abu Dhabi Agriculture and Food Safety Authority (ADAFSA)
* **Date:** 18 December 2026
* **Proof:** Screenshot included in [Evidence_of_testing_with_users/](Evidence_of_testing_with_users/).
* **Key feedback:**
  * Run a limited field pilot with a few Al Dhafra farms before scaling.
  * Design realistic, transparent packages accounting for yield variability, palm care, harvesting, packaging, and delivery.
  * Include regular palm-care updates, photos, and videos inside the package cost and price rather than treating them as free.
  * Clarify financial and operational responsibilities between farmers, the platform, and delivery providers.
* **What we changed:**
  * Moved from draft pricing (3 kg / 6 kg at AED 300–800) to clearer value tiers (5 kg at AED 260, 10 kg Family at AED 420, 10 kg Legacy at AED 650) with a 17-adoption cap per farm.
  * Separated tree maintenance onto its own `Palm Yield & Care` sheet and prorated it by harvest share (AED 5 for 5 kg, AED 10 for 10 kg) alongside AED 28/adoption for harvest labour and youth media updates.
  * Moved the AED 450 Liwa festival setup and QR signage cost off the farmer budget and into Thamra’s operating costs so farmers profit from adoption #1 (+AED 92.75 net per adoption; +AED 1,576.75 at 17).

### 2. WhatsApp Prototype Tester (Liwa / Customer Perspective)
* **Who:** Liwa festival visitor who tested the live Streamlit app and date experience (anonymous).
* **Proof:** Screenshot included in [Evidence_of_testing_with_users/](Evidence_of_testing_with_users/).
* **What they said:**
  * *"The app itself is so easy to use giving a very big advantage for all people to be able to use whether they are up to date in technology or not."*
  * *"The price is the only thing that they might need to reconsider cuz it's a bit higher than all other competing companies..."*
* **What we changed / learned:**
  * Validated that the bilingual UI and gifting/adoption flow are intuitive for non-technical users.
  * Addressed price sensitivity by keeping prices unchanged while **increasing the date quantities** from our earlier draft (3 kg → 5 kg at AED 260, 6 kg → 10 kg at AED 420, Legacy 6 kg → 10 kg at AED 650).

### 3. Reddit Community Reviewer (Business Model & Logistics Critique)
* **Who:** Anonymous reviewer on Reddit (`That-Monk-3225`).
* **Proof:** Screenshot included in [Evidence_of_testing_with_users/](Evidence_of_testing_with_users/).
* **What they said:**
  * Flagged that food logistics/shipping for small quantities per farm is hard—especially internationally—and questioned whether a 10% fee generates enough revenue per farm compared to wholesale date selling (noting low per-farm margin at small scale).
* **What we changed / how we addressed it:**
  * **Domestic-only & pickup-first scope:** Kept delivery strictly within the UAE (AED 15 courier flat estimate) and offered a **Self Pickup** option (AED 0 delivery) at Liwa farms to avoid international food shipping complexity.
  * **Updated unit economics:** Showed exact revenue math in `Thamra_costs_final.xlsx`: at the 17-adoption cap (avg. AED 370), 10% commission equals **AED 629 per farm per season** (not AED 270)—covering Thamra's AED 8,350 yearly operating cost with **14 full farms**.
  * **Positioning:** Thamra is intentionally *not* a wholesale date broker; it turns seasonal festival visits into recurring, year-round community connections and extra income for Al Dhafra farming families.

### 4. User Survey

To keep learning from real users, we created a short bilingual (English and Arabic) feedback survey that takes about three minutes. We sent it with the link to the live app to Liwa Festival visitors, UAE residents, friends and an online farming community. It asks how easy the app was to use, whether people could complete an adoption, how appealing adopting a palm is, how they feel about our prices, what would make them trust paying online, and how likely they are to recommend Thamra.

**So far, 31 people have responded** (22 UAE residents, 5 Liwa Festival visitors, 2 farmers and 2 others). 28 of 31 (90%) completed an adoption from start to finish, ease of use averaged 4.7/5, and the recommend score was 9.0/10 (Net Promoter Score +68). The most common feedback was:
* **Trust when paying online:** a one-time code (OTP) was the top answer (5 mentions), followed by being backed by an organisation and reviews from earlier adopters.
* **Prices:** 21 of 31 found them fair, but 9 found them high, including both farmers, so we will test prices with farms in the field pilot.
* **Photo and video updates:** 28 of 31 said they would make them more likely to adopt.

These are early results from a small group, all collected on 19 December, so we are not treating them as proof of demand. We will use them to decide what to improve first and to guide our field pilot with a few Al Dhafra farms.

[View the charts](assets/survey_charts.png) · [View the responses as a table](Evidence_of_testing_with_users/Thamra_feedback_survey_responses.csv) · [Download the Excel file](Evidence_of_testing_with_users/Thamra_feedback_survey_responses.xlsx)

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
## Use of AI

AI was used to help us paraphrase and structure our written content and to give us feedback on our code. The idea, design, planning, and code were created by our team.
