# Thamra: Judges' guide

Everything you need to check our work. Please check the README for more.

**Live MVP:** https://thamra.streamlit.app/ (opens in any browser, works on phones, English and Arabic)

**Video walkthrough:** [https://www.youtube.com/watch?v=SjKgwKP3pRA](https://youtu.be/bWvxySZfTlI)

**Pitch deck:** [Pitch Deck (PDF)](Thamra.pdf)

**Team Thamra:** Gomana Mohamed Saleh, Zein Rizk, Hala Saad, Rukhsana Akther Refah, Lureen Haddad

**Track 2, Community:** Al Dhafra, from visitors to opportunity

## 1. Try it in 2 minutes

1. Open the live link and watch the short intro, then choose English or Arabic.
2. **As a visitor:** tap *Create an account*, then adopt a palm: pick the dates you like, choose a farm, choose a package, enter details (payment is pretend), and get your certificate. Open **My palms** and tap **Check for new updates** to follow the palm through the season.
3. **As a farmer:** on the welcome screen tap *I'm a partner farmer* and log in as `mansouri` / `thamra123`. You can see the palms that were adopted, message the adopter and post one-tap updates.
4. **Gifting:** adopt a palm as a gift and open the gift link to see what the receiver sees. Demo visitor accounts `hala` and `sara` (password `thamra123`) already have a gifted palm.

If the app was asleep, press the wake-up button on screen and wait a few seconds.

## 2. What is real and what is simulated

| Part | Status |
|---|---|
| Web app, all screens, Arabic and English | **Live and working** |
| Accounts, adoption flow, gifting, certificates (digital and printed layout), QR codes, poster | **Live and working** |
| Farmer app (messages, palm updates, harvest status) | **Live and working** |
| Payment | **Pretend.** No money is taken |
| Season updates | **Prototype:** the update story is pre-written and shown when the adopter taps *Check for new updates*. In real use the farmer posts photos and videos |
| Data | **Sample data.** Three demo farms, saved in small JSON files (`data/`). It resets when the app restarts |
| Courier and delivery | **Not connected.** Shown as a step in the flow only |
| Costs, prices, yield | **Real analysis**, in `Thamra_costs.xlsx`, checked with an ADAFSA agricultural engineer (see the README) |
| Feedback and partnership | **Real.** See `Proof_of_partnership.pdf` and the user testing notes in the README |

## 3. How it works (data flow)

```mermaid
flowchart LR
    V[Visitor scans farm-stall QR / opens link] --> A[Streamlit app app.py]
    A --> W[views/: one file per screen]
    W --> C[core/: accounts, orders, certificates, QR, poster, updates]
    C --> D[(data/*.json: packages, farms, season, liwa, users, orders)]
    F[Farmer app] --> W
    C --> CERT[Certificate and gift link]
    C --> UPD[Season updates to the adopter's palm]
    UPD --> V
    F -->|posts update, message, box status| C
```

* **Structure:** `app.py` is the entry point. Each screen is one file in `views/`. Shared logic is in `core/`. Content (packages, farms, season story, Liwa facts) lives in `data/*.json`, so a farm or package can be changed without touching code.
* **Flow of an adoption:** dates → farm → package → details → certificate → palm page with updates. A farmer's update goes to the adopter of that palm.

## 4. Technical notes

* Python 3.10+, Streamlit. Run locally: `pip3 install -r requirements.txt` then `python3 -m streamlit run app.py`.
* Deployed on Streamlit Community Cloud from the `main` branch. Every push to GitHub updates the live app.
* Certificates, the QR code and the A4 poster are generated in code (`core/certificate.py`, `core/qr.py`, `core/poster.py`).
* The intro film is embedded in the page so it plays on the hosted app (`views/intro.py`).
* Demo data can be reset with `python3 -m core.seed`.
* Costs model: `Thamra_costs.xlsx` (farmer budget, palm yield and care, 1-17 adoption case table).

## 5. What is new

* **From a festival visit to a year-long bond.** The QR code on the farm stall at the Liwa Festival starts the adoption face to face. The palm then connects the visitor to the family all year, covering the gap between the winter festival and the summer harvest.
* **Sister palm (Legacy package).** An offshoot of the adopted palm is planted and cared for in the adopter's name, the way farmers have always grown new palms.
* **Every box carries the family's name.** The dates come from the adopter's own palm, with the family's story.
* **Farmer-first economics.** The family earns from the very first adoption, with half of the money paid upfront after the festival (`Thamra_costs.xlsx`).
* **Bilingual, gift-ready and mobile-first.** Arabic and English, and gifts with a link for the receiver.

## 6. Evidence from real users

* ADAFSA agricultural engineer feedback (18 Dec 2026): `Proof_of_partnership.pdf`. It led to our new package sizes, prices and the maintenance costing.
* Testing notes and screenshots: see the user testing section of the README and `Evidence_of_testing_with_users/`.

## 7. User Testing
We shared the live app with an agricultural engineer at ADAFSA, a Liwa Festival visitor, an online farming community on Reddit, and conducted an online survey to ask how easy it was to use and what we could improve.

### ADAFSA agricultural engineer

 [Read the full email (PDF)](Evidence_of_testing_with_users/Engineer%20feedback.pdf)

### Liwa Festival visitor

<img src="Evidence_of_testing_with_users/Liwa%20festival%20visitor.jpeg" width="400" alt="Feedback from a Liwa Festival visitor">


### Anonymous farmer from Reddit farming community

<img src="Evidence_of_testing_with_users/Reddit%20user.jpeg" width="400" alt="Feedback from a Reddit user">

### User Survey

To keep learning from real users, we created a short bilingual (English and Arabic) feedback survey of 16 questions that takes about three minutes to complete. We sent it to Liwa Festival visitors, UAE residents, friends and an online farming community, along with the link to the live app. The survey asks how easy the app was to use and whether people could complete an adoption, how appealing the idea of adopting a palm is, which features they liked most and what is missing, how they feel about our package prices, what would make them trust paying online, and how likely they are to recommend Thamra. We will use the answers to decide what to improve first, to check our prices against what users consider fair, and to guide our field pilot with a few Al Dhafra farms. THe results are as follows:


<img src="Evidence_of_testing_with_users/Chart_1.jpeg" width="600" alt="Survey result 1: ease of use">

<img src="Evidence_of_testing_with_users/Chart_2.jpeg" width="600" alt="Survey result 2: appeal of the idea">

<img src="Evidence_of_testing_with_users/Chart_3.jpeg" width="600" alt="Survey result 3: price perception">

<img src="Evidence_of_testing_with_users/Chart_4.jpeg" width="600" alt="Survey result 4: gifting and photo updates">

<img src="Evidence_of_testing_with_users/Chart_5.jpeg" width="600" alt="Survey result 5: likelihood to recommend">

<img src="Evidence_of_testing_with_users/Chart_6.jpeg" width="600" alt="Survey result 6: trust when paying online">

**Survey data:** the full anonymous responses (31 answers) are in [Thamra_feedback_survey.csv](Evidence_of_testing_with_users/Thamra_feedback_survey.csv).
