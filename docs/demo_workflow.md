# Demo workflow (judges, ~5 min)
1. **Dataset page** -> *Load demo data & analyze* (or upload the CSV). Mention: synthetic data.
2. **Overview** -> live KPIs, repeat rate, alerts; try the district filter.
3. **Grievance Explorer** -> *New complaint*: type `Paani nahi aa raha hai`; show predicted category, urgency, similar complaints in other languages, near-duplicates, similarity disclaimer. Correct a category.
4. **Root-Cause Intelligence** -> open a high-risk cluster; show hypothesis, confidence, evidence, example complaints; *Generate AI explanation* (works with or without API key). Open one cluster showing "Insufficient evidence".
5. **Repeat Complaints** -> expand a row to show the transparent scoring rules; stress "no officer blame".
6. **Preventive Actions** -> recommendation card -> *Record intervention*.
7. **Intervention Impact** -> *View impact* on the seeded demo intervention: 30/60-day comparison and the correlation-not-causation note.
8. **Overview -> AI Grievance Hotspot Map** (after `python -m scripts.fetch_geo_data`): India choropleth -> click Madhya Pradesh -> click Bhopal -> hotspot panel with probable cause (hypothesis), evidence, confidence, recommended action; change filters and show the map update. Mention ward boundaries are optional.
9. **Dataset page** -> *Run evaluation*; explain measured vs placeholder metrics.
Offline venue tip: pre-install deps, pre-download the embedding model, record a backup video.
