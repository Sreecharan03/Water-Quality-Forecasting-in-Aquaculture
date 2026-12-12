# Chapter 2: Related work (draft, with reading status per source)

**How to use this chapter.** Each source carries a status. **[read]** means the article text was fetched and read (some long sections came back as a machine summary; verify numbers before printing). **[part]** means part was read. **[search]** means only a search summary was seen. **[blocked]** means the publisher required a login. Cite [search] and [blocked] sources only after you have read them yourself.

## 2.1 Forecasting dissolved oxygen in aquaculture
A large number of recent studies apply deep networks (CNN, LSTM, GRU, Transformer and hybrids) to dissolved-oxygen forecasting in ponds and farms [search]. Two that looked closest to our work could not be read: a hybrid deep-learning framework in *Scientific Reports* (2025) [blocked] and a CNN-Transformer hybrid for long-term oxygen prediction (ScienceDirect) [blocked]. Interval (not single-value) oxygen prediction has been proposed with a DeepAR network and signal decomposition (Springer, 2021) [search]; a 2026 process-based mass-balance model also reports prediction bands [search].

## 2.2 The persistence baseline is hard to beat: the closest precedent
Bailiche, Kheddar, Bouhedda and Mazari (2026), *Water* 18, 2558, doi 10.3390/w18202558 [read] forecast pH, temperature and dissolved oxygen in catfish aquaponic ponds (four ponds used, readings subsampled to about 100 seconds, chronological split within each pond). Their proposed Transformer was the best of the *learned* models (MAE 1.39, RMSE 2.11), but **persistence beat it on every overall metric** (MAE 0.80, RMSE 1.38). In their leave-one-pond-out test the mean R² was about −0.08, ranging from 0.70 on one pond to −1.17 on another. No explanation method or prediction interval was reported.

This matches our Chapter 5 finding in a different setting (much shorter horizons, different species and country): trained models can lose to "same as now", and accuracy on new ponds can collapse. Differences to state: their units are aggregated across variables, their horizon is about half an hour, and some of their tables disagree on the persistence error, so quote the numbers with care.

## 2.3 Low-oxygen (hypoxia) forecasting
Cerqueira et al. (2024), *Frontiers in Aquaculture* 3, 1365123, doi 10.3389/faquc.2024.1365123 [part] forecast oxygen in salmon sea cages on 14 farms in eastern Canada with a global LightGBM model, and turn the forecast into a probability of hypoxia (below **7 mg/L**) using a normal distribution. It is tested on the last 40% of each farm's record. The reported trade-off matches ours: high recall came with many false alarms.

Rajasekaran et al. (2026), arXiv 2602.05178 [part], compare BiLSTM, TCN and two Transformers for daily hypoxia (about **2.0 mg/L**) on the Louisiana-Texas shelf. The data are simulated by an ocean model rather than measured by sensors, and no persistence or classical baseline is reported.

**Our difference:** thresholds depend on species and setting (7 mg/L for salmon; we use 2.0 mg/L for warm-water ponds); we compare against three simple warning rules and report false-alarm days.

## 2.4 Explainability
SHAP is already used in this area: for dissolved-oxygen modelling in rivers (*Applied Sciences*, 2025, doi 10.3390/app15031471) [search], for aquaculture water-quality classification (*Water*, 2025, doi 10.3390/w17202993) [search], and a pond oxygen review describes a physics-plus-CatBoost model explained with SHAP [search]. **So using SHAP is not a contribution of this thesis.** What we add, as far as these searches show, is testing the explanations (stability across seeds, ponds and time, and a deletion test) before showing them. Verify this against the literature before claiming it.

## 2.5 Uncertainty
Our searches found no paper applying **conformal** prediction to pond oxygen forecasting. This is a limited search, not proof of a gap. Conformal intervals have been used for water demand (EGU 2024 abstract) [search].

## 2.6 Related directions
- Process-guided learning: Yu et al. (2024), arXiv 2411.12973 [part], add a mass-conservation loss to an LSTM for oxygen in 375 US lakes, with adaptive time steps. No persistence baseline is reported.
- Temporal Fusion Transformer for aquaponics (Springer, doi 10.1007/s11227-023-05389-8) [blocked].
- Time-series foundation models and reinforcement learning for aeration [search]; the latter needs aerator logs that our data lack.

## 2.7 Positioning (safe wording)
"Existing studies commonly compare deep models with one another. Fewer report a persistence or previous-day baseline, test on unseen ponds, or test their explanations. This thesis does those three things under rules fixed in advance." Check each clause against your own reading; do **not** write "first" or "novel".

## 2.8 Still to do
Read the two [blocked] aquaculture papers through your university library; search Scopus and Google Scholar with recorded queries and dates; add a formal reference list in your university's style.
