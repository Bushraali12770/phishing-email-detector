# 🎣 Phishing Email Detector & Investigator

A phishing analysis tool that inspects an email the way a SOC analyst does: sender headers, links and wording, combined with a machine-learning classifier into a 0 to 100 risk score, plus defanged IOCs ready for a ticket or blocklist.

### Example 1: Phishing email (DHL parcel scam)
![Phishing email: input and risk score](screenshots/phishing_1.png)
![Phishing email: findings and IOCs](screenshots/phishing_2.png)

### Example 2: Legitimate email
![Legitimate email: low risk score](screenshots/phishing_3.png)

## Features
- Header analysis: Reply-To mismatch, brand impersonation in the sender name
- URL analysis: raw IP links, URL shorteners, suspicious domain extensions, lookalike brand domains, insecure HTTP
- Language analysis: pressure and urgency wording
- ML classifier: TF-IDF + Logistic Regression phishing probability
- Explainable risk score: every point in the score is listed with its reason
- IOC extraction with defanging (hxxp, [.]) for safe sharing

## Tech Stack
Python, scikit-learn, Pandas, Streamlit

## How It Works
Raw email → header checks + URL checks + language checks + ML probability → risk score (0-100) → verdict + IOCs

| Score | Verdict |
|---|---|
| 60-100 | Likely phishing |
| 30-59 | Suspicious |
| 0-29 | Likely legitimate |

## Run Locally
    pip install -r requirements.txt
    python src/generate_data.py
    python src/train_model.py
    streamlit run app.py

## Limitations
The training emails are simulated from templates, so the near-perfect model accuracy does not represent real-world performance. The value of this project is the analysis pipeline and the explainable scoring.

## Future Work
- Train on real phishing corpora
- Replace the classifier with a deep learning model (CNN-BiLSTM)
- Parse real .eml files and check SPF/DKIM/DMARC results
- VirusTotal / URLhaus lookups for extracted IOCs

## Author
Bushra, MSc Applied Cybersecurity, Heriot-Watt University Dubai