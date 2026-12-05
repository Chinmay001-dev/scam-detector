# Internship Scam Detector

Paste an internship email or job posting, get a fraud probability plus the
exact red flags that make it risky (fee demands, free-mail senders, stipend
lures, urgency pressure, requests for sensitive documents) - and a
cross-verification layer that compares the sender's domain with the links in
the message, flagging mismatches and lookalike domains. All offline, no API
keys.

## Setup (about 10 minutes)

1. Install Python 3.10+ if you don't have it, then in this folder:

   ```bash
   pip install -r requirements.txt
   ```

2. Download the dataset:
   - Open https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction
   - Sign in (a free Kaggle account works) and click **Download**.
   - Unzip it and put `fake_job_postings.csv` in this folder.

3. Train the model (prints accuracy, saves `model.pkl`):

   ```bash
   python train.py
   ```

4. Run the app:

   ```bash
   streamlit run app.py
   ```

   It opens in your browser. Paste a posting and hit **Check this posting**.

## Recording the demo video (under 3 minutes)

1. Paste a real scam email you received (one with a fee demand or urgency
   pressure works best) and show the high fraud score and red flags.
2. Paste a genuine posting from a real company's careers page and show the
   low score.
3. Say one line about how it works: TF-IDF turns the text into numbers,
   logistic regression scores it, and the rule overlay explains the result.

## Files

- `train.py` - trains and saves the model (`model.pkl`).
- `app.py` - the Streamlit web app.
- `flags.py` - the red-flag rules the app explains its verdicts with.
- `cross_check.py` - offline domain cross-verification (sender vs links,
  lookalike domains).
- `requirements.txt` - dependencies.

## Notes

- A low score is not a guarantee; the app says so on screen on purpose.
- Cross-verification is offline in v1. The next step is live web checks:
  search for the company and compare against its official careers page.
- To retrain with your own scam examples, add rows to the CSV with
  `fraudulent = 1` and rerun `train.py`.
