"""Synthetic DEMO grievance dataset generator (NOT real government data).

Usage: python dataset/scripts/generate_dataset.py [--n 1500] [--seed 42]
Outputs: dataset/raw/synthetic_grievances.csv, dataset/evaluation/labeled_test_data.csv
"""
import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATEGORIES = {
    "water_supply": "Public Health Engineering",
    "streetlight": "Municipal Electrical Wing",
    "road_damage": "Public Works Department",
    "garbage_collection": "Municipal Sanitation",
    "drainage": "Urban Drainage Wing",
    "electricity": "Electricity Distribution",
    "document_delay": "Revenue & Certificates",
}
# (category, cause_profile) -> {lang: [templates]}; {loc} = aggregated ward label
T = {
    ("water_supply", "leak"): {
        "en": ["Water pipe leaking on the main road near {loc}, supply is very weak",
               "Pipeline leakage in {loc}, water wasted and no proper supply",
               "Broken pipe leaking for days in {loc}, tap water is muddy"],
        "hi": ["{loc} में पाइपलाइन लीक हो रही है, पानी की सप्लाई बहुत कम है",
               "{loc} में पाइप फटा हुआ है, लीकेज से पानी बर्बाद हो रहा है"],
        "hing": ["{loc} me pipeline leak ho rahi hai, paani ki supply kam hai",
                 "Pipe leakage ki wajah se {loc} me paani nahi aa raha"]},
    ("water_supply", "pressure"): {
        "en": ["Water pressure is extremely low in {loc}",
               "Very low water pressure in {loc}, tank does not fill",
               "Water reaches {loc} with almost no pressure in the morning"],
        "hi": ["{loc} में पानी का दबाव बहुत कम है", "{loc} में नल में पानी का प्रेशर नहीं आता"],
        "hing": ["{loc} me paani ka pressure bahut kam hai",
                 "Nal me pressure kam aata hai {loc} me, tanki nahi bharti"]},
    ("water_supply", "none"): {
        "en": ["No water supply in my area {loc} since three days",
               "Water not coming in {loc}, supply timing is irregular",
               "No tap water supply in {loc}"],
        "hi": ["{loc} में तीन दिन से पानी नहीं आ रहा", "{loc} में नल में पानी की सप्लाई बंद है"],
        "hing": ["Paani nahi aa raha {loc} me teen din se",
                 "{loc} me paani ki supply band hai, timing bhi fix nahi"]},
    ("streetlight", "fuse"): {
        "en": ["Streetlight not working in {loc}, area is dark at night",
               "Street light off for a week near {loc}, bulb or fuse issue",
               "Streetlights keep going off at night in {loc}"],
        "hi": ["{loc} में स्ट्रीट लाइट बंद है, रात में अंधेरा रहता है",
               "{loc} में बल्ब फ्यूज है, लाइट नहीं जल रही"],
        "hing": ["{loc} me street light band hai, raat ko andhera rehta hai",
                 "Street light baar baar band ho jaati hai {loc} me"]},
    ("road_damage", "pothole"): {
        "en": ["Large potholes on the road in {loc}, dangerous for two-wheelers",
               "Road damaged with potholes near {loc} after rain",
               "Broken road in {loc}, repair patch came off again"],
        "hi": ["{loc} में सड़क पर बड़े गड्ढे हैं, दोपहिया वाहनों के लिए खतरनाक",
               "{loc} में सड़क टूटी हुई है, गड्ढे भरे नहीं गए"],
        "hing": ["{loc} me road par bade gadde hain, accident ka darr hai",
                 "Sadak tuti hui hai {loc} me, gadde dobara ban gaye"]},
    ("garbage_collection", "missed"): {
        "en": ["Garbage not collected in {loc} for several days",
               "Garbage van does not come to {loc}, waste piling up",
               "Overflowing dustbins near {loc}, collection missed again"],
        "hi": ["{loc} में कई दिनों से कचरा नहीं उठाया गया",
               "{loc} में कचरा गाड़ी नहीं आती, कचरा जमा है"],
        "hing": ["{loc} me kachra gadi nahi aa rahi, kachra jama hai",
                 "Kuda kai din se nahi uthaya gaya {loc} me"]},
    ("drainage", "blocked"): {
        "en": ["Drain blocked in {loc}, sewage overflowing on the street",
               "Drainage choked near {loc}, dirty water on road",
               "Sewer line overflow in {loc} again after cleaning"],
        "hi": ["{loc} में नाली जाम है, गंदा पानी सड़क पर बह रहा है",
               "{loc} में सीवर ओवरफ्लो हो रहा है"],
        "hing": ["{loc} me nali jam hai, ganda paani road par aa raha hai",
                 "Sewer overflow ho raha hai {loc} me, safai ke baad bhi"]},
    ("electricity", "outage"): {
        "en": ["Frequent power cuts in {loc}, voltage fluctuation damages appliances",
               "No electricity in {loc} for hours daily",
               "Transformer tripping repeatedly near {loc}"],
        "hi": ["{loc} में बार-बार बिजली कट रही है, वोल्टेज कम-ज्यादा होता है",
               "{loc} में ट्रांसफार्मर बार बार ट्रिप हो रहा है"],
        "hing": ["{loc} me bijli baar baar jaati hai, voltage fluctuation hai",
                 "Transformer trip ho raha hai {loc} me, bijli nahi hai"]},
    ("document_delay", "pending"): {
        "en": ["Certificate application pending for over 30 days in {loc}",
               "Income certificate not issued yet, application stuck",
               "Document verification delayed, no update on my application"],
        "hi": ["{loc} से जमा प्रमाण पत्र आवेदन 30 दिन से लंबित है",
               "आय प्रमाण पत्र अभी तक जारी नहीं हुआ"],
        "hing": ["Certificate ka application 30 din se pending hai, update nahi mila",
                 "Document verification me deri ho rahi hai {loc} me"]},
}
TEMP = {"water_supply": "Tanker supplied temporarily", "streetlight": "Bulb replaced",
        "road_damage": "Pothole patched", "garbage_collection": "Special pickup done",
        "drainage": "Drain cleaned manually", "electricity": "Fuse replaced",
        "document_delay": "Application forwarded"}
PERM = {"water_supply": "Pipeline section replaced", "streetlight": "Wiring and controller replaced",
        "road_damage": "Road relaid", "garbage_collection": "Route and schedule revised",
        "drainage": "Drain line upgraded", "electricity": "Transformer upgraded",
        "document_delay": "Process backlog cleared"}
# Synthetic DEMO geography: real state/district names, synthetic ward labels ("Ward N" = aggregated locality).
STATE_DISTRICTS = {
    "Madhya Pradesh": ["Bhopal", "Indore", "Gwalior", "Jabalpur", "Ujjain", "Sagar"],
    "Maharashtra": ["Pune", "Nagpur", "Nashik"],
    "Rajasthan": ["Jaipur", "Jodhpur"],
    "Uttar Pradesh": ["Lucknow", "Varanasi"],
    "Gujarat": ["Ahmedabad", "Surat"],
}
PLACES = [(s, d) for s, ds in STATE_DISTRICTS.items() for d in ds]
PLACE_WEIGHTS = [3 if s == "Madhya Pradesh" else 1 for s, _ in PLACES]


def pick_place(rnd):
    return rnd.choices(PLACES, PLACE_WEIGHTS)[0]
START, END = date(2026, 3, 1), date(2026, 11, 25)
LANG_LABEL = {"en": "English", "hi": "Hindi", "hing": "Hinglish"}


def build(n, seed):
    rnd = random.Random(seed)
    profiles = list(T.keys())
    hotspots = []
    for i in range(14):  # intentionally recurring hotspots
        cat, cause = profiles[i] if i < len(profiles) else rnd.choice(profiles)
        st, dist = pick_place(rnd)
        hotspots.append(dict(cat=cat, cause=cause, state=st, district=dist,
                             ward=f"Ward {rnd.randint(1, 20)}",
                             start=START + timedelta(days=rnd.randint(0, 150)),
                             perm_after=rnd.choice([None, None, 30, 60, 100]), n=rnd.randint(25, 75),
                             reopen_p=rnd.choice([0.08, 0.15, 0.3, 0.4]), temp_p=rnd.choice([0.5, 0.7, 0.9])))

    def make(cat, cause, state, district, ward, d, hot):
        lang = rnd.choices(["en", "hi", "hing"], [0.4, 0.3, 0.3])[0]
        text = rnd.choice(T[(cat, cause)][lang]).format(loc=ward)
        status = rnd.choices(["Resolved", "Open"], [0.72, 0.28])[0]
        reopen, res_date, action = 0, None, ""
        if status == "Resolved":
            res_date = d + timedelta(days=rnd.randint(2, 14))
            if res_date > END:
                status, res_date = "Open", None
        if status == "Resolved":
            permanent = bool(hot and hot["perm_after"] and (d - hot["start"]).days > hot["perm_after"])
            temp_p = hot["temp_p"] if hot else 0.35
            action = PERM[cat] if (permanent or rnd.random() > temp_p) else TEMP[cat]
            if action == TEMP[cat] and rnd.random() < (hot["reopen_p"] if hot else 0.06) * 1.6:
                status, reopen = "Reopened", rnd.randint(1, 3)
        return dict(description=text, language=LANG_LABEL[lang], department=CATEGORIES[cat], category=cat,
                    state=state, district=district, ward=ward, complaint_date=d.isoformat(), status=status,
                    resolution_date=res_date.isoformat() if res_date else "", resolution_action=action,
                    reopen_count=reopen, is_synthetic="true", hotspot_cause=cause if hot else "")

    rows = []
    for h in hotspots:
        span = rnd.randint(70, 170)
        for _ in range(h["n"]):
            d = h["start"] + timedelta(days=min(int(rnd.betavariate(1.2, 1.8) * span), span))
            rows.append(make(h["cat"], h["cause"], h["state"], h["district"], h["ward"], min(d, END), h))
    while len(rows) < n:
        cat, cause = rnd.choice(profiles)
        d = START + timedelta(days=rnd.randint(0, (END - START).days))
        st, dist = pick_place(rnd)
        rows.append(make(cat, cause, st, dist, f"Ward {rnd.randint(1, 20)}", d, None))
    rows.sort(key=lambda x: (x["complaint_date"], x["description"]))
    for i, r in enumerate(rows, 1):
        r["complaint_id"] = f"DEMO-{i:05d}"
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    rows = build(a.n, a.seed)
    cols = ["complaint_id", "description", "language", "department", "category", "state", "district", "ward",
            "complaint_date", "status", "resolution_date", "resolution_action", "reopen_count", "is_synthetic"]
    (ROOT / "dataset/raw").mkdir(parents=True, exist_ok=True)
    (ROOT / "dataset/evaluation").mkdir(parents=True, exist_ok=True)
    with open(ROOT / "dataset/raw/synthetic_grievances.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    ev = build(600, a.seed + 1)  # separate draw => held-out evaluation set
    with open(ROOT / "dataset/evaluation/labeled_test_data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["complaint_id", "description", "language", "category", "hotspot_cause"],
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(ev)
    print(f"wrote {len(rows)} demo complaints + {len(ev)} evaluation rows (all synthetic)")


if __name__ == "__main__":
    main()
