import re
import joblib
from email import message_from_string
from email.utils import parseaddr
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s<>\"']+", re.I)
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd"}
BAD_TLDS = (".xyz", ".top", ".click", ".tk", ".ru", ".icu")
URGENT = ["urgent", "immediately", "suspended", "verify", "confirm", "final notice",
          "within 24 hours", "action required", "password", "expire", "closed"]
BRANDS = ["paypal", "microsoft", "amazon", "apple", "dhl", "netflix", "google", "emiratesnbd"]

try:
    MODEL = joblib.load("model.pkl")
except Exception:
    MODEL = None


def domain_of(address):
    addr = parseaddr(address)[1]
    return addr.split("@")[-1].lower() if "@" in addr else ""


def defang(text):
    return text.replace("http", "hxxp").replace(".", "[.]")


def get_body(msg):
    if msg.is_multipart():
        parts = []
        for p in msg.walk():
            if p.get_content_type() == "text/plain":
                data = p.get_payload(decode=True)
                if data:
                    parts.append(data.decode(errors="ignore"))
        return " ".join(parts)
    return msg.get_payload()


def analyze(raw_email):
    msg = message_from_string(raw_email)
    subject = msg.get("Subject", "")
    sender = msg.get("From", "")
    reply_to = msg.get("Reply-To", "")
    body = get_body(msg)

    findings = []  # list of (description, points)

    from_domain = domain_of(sender)
    reply_domain = domain_of(reply_to)
    display_name = parseaddr(sender)[0].lower().replace(" ", "")

    # 1. Reply-To differs from From
    if reply_domain and reply_domain != from_domain:
        findings.append((f"Reply-To domain ({reply_domain}) differs from sender domain ({from_domain})", 25))

    # 2. Display name pretends to be a known brand
    for brand in BRANDS:
        if brand in display_name and brand not in from_domain:
            findings.append((f"Sender name imitates '{brand}' but the email comes from {from_domain}", 30))
            break

    # 3. Link checks
    urls = [u.rstrip(".,);") for u in URL_RE.findall(subject + " " + body)]
    flagged = set()
    for url in urls:
        host = (urlparse(url).hostname or "").lower()
        if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
            flagged.add(("Link points to a raw IP address instead of a domain name", 25))
        if host in SHORTENERS:
            flagged.add(("Link uses a URL shortener that hides the real destination", 15))
        if host.endswith(BAD_TLDS):
            flagged.add(("Link uses a domain extension often seen in phishing", 15))
        for brand in BRANDS:
            official = host == brand + ".com" or host.endswith("." + brand + ".com")
            if brand in host and not official:
                flagged.add((f"Link domain imitates '{brand}' but is not the official site", 25))
        if url.lower().startswith("http://"):
            flagged.add(("Link uses insecure HTTP", 10))
    findings.extend(sorted(flagged))

    # 4. Urgency / pressure words
    text = (subject + " " + body).lower()
    hits = [w for w in URGENT if w in text]
    if len(hits) >= 4:
        findings.append((f"Heavy pressure language: {', '.join(hits)}", 25))
    elif len(hits) >= 2:
        findings.append((f"Pressure language: {', '.join(hits)}", 15))

    # 5. ML model probability
    ml_prob = None
    if MODEL is not None:
        ml_prob = float(MODEL.predict_proba([subject + " " + body])[0][1])
        findings.append((f"ML model phishing probability: {ml_prob:.0%}", round(ml_prob * 40)))

    score = min(100, sum(p for _, p in findings))
    if score >= 60:
        verdict = "🚨 Likely PHISHING"
    elif score >= 30:
        verdict = "⚠️ SUSPICIOUS"
    else:
        verdict = "✅ Likely legitimate"

    iocs = sorted({defang(u) for u in urls})
    if from_domain:
        iocs.append("sender domain: " + defang(from_domain))

    return {"subject": subject, "sender": sender, "reply_to": reply_to,
            "findings": findings, "score": score, "verdict": verdict,
            "ml_prob": ml_prob, "iocs": iocs}