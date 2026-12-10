import random
import string
import pandas as pd

random.seed(42)

brands = ["PayPal", "Microsoft", "Amazon", "Apple", "DHL", "Netflix", "Emirates NBD", "Google"]

phish_subjects = [
    "Urgent: Your {b} account has been suspended",
    "Action required: verify your {b} password",
    "{b} security alert: unusual sign-in detected",
    "Your {b} payment failed - update billing now",
    "Final notice: confirm your {b} identity",
    "Package waiting: confirm delivery with {b}",
]
phish_bodies = [
    "Dear customer, we noticed suspicious activity on your {b} account. Click the link below to verify your details within 24 hours or your account will be closed. {u}",
    "Your {b} password expires today. Confirm your login immediately to avoid losing access: {u}",
    "We could not process your payment. Update your card information now to keep your {b} subscription active: {u}",
    "Congratulations! You have been selected for a reward from {b}. Claim your gift now: {u}",
    "Security warning: someone tried to sign in to your {b} account. Verify your identity here: {u}",
    "Your mailbox is almost full. Click here to upgrade your storage or you will stop receiving emails: {u}",
]
phish_urls = [
    "http://{bl}-secure-login.com/verify",
    "http://192.168.4.{n}/login",
    "http://bit.ly/{r}",
    "http://{bl}.account-update.xyz/confirm",
    "http://verify-{bl}.top/signin",
]

legit_subjects = [
    "Meeting notes from Tuesday", "Project update: week {n}", "Lunch on Friday?",
    "Your invoice for {m}", "Course schedule for next semester",
    "Reminder: team stand-up at 10am", "Re: question about the report",
    "Welcome to the team!", "Your order has shipped",
    "Urgent: server maintenance tonight, no action needed",
    "Please verify your attendance for the workshop",
]
legit_bodies = [
    "Hi team, attached are the notes from our meeting. Please review and send me any comments by Thursday.",
    "Hello, just a reminder that the project report is due next week. Let me know if you need any help.",
    "Hi, thanks for your email. I have reviewed the document and made a few small changes. Talk soon.",
    "Dear student, the timetable for next semester is now available on the university portal. Please check your classes.",
    "Your order number {n} has shipped and will arrive on Friday. You can track it from your account at https://www.{bl}.com/orders",
    "Hi, are you free for lunch on Friday? There is a new place near the office I wanted to try.",
    "Please find the invoice for {m} attached. Payment is due within 30 days. Thank you for your business.",
    "Hi all, there will be planned server maintenance tonight at 11pm. No action is required from you.",
    "Hello, please verify your attendance for the workshop by replying to this email before Wednesday.",
    "Hi, I confirmed the room booking for our presentation. See you there at 2pm.",
]
months = ["January", "February", "March", "April", "May", "June"]


def fill(text, b):
    return text.format(
        b=b,
        bl=b.lower().replace(" ", ""),
        n=random.randint(2, 250),
        m=random.choice(months),
        r="".join(random.choices(string.ascii_letters + string.digits, k=6)),
        u=random.choice(phish_urls).format(
            bl=b.lower().replace(" ", ""),
            n=random.randint(2, 250),
            r="".join(random.choices(string.ascii_letters + string.digits, k=6)),
        ),
    )


rows = []
for _ in range(400):
    b = random.choice(brands)
    rows.append([fill(random.choice(phish_subjects), b), fill(random.choice(phish_bodies), b), 1])
for _ in range(400):
    b = random.choice(brands)
    rows.append([fill(random.choice(legit_subjects), b), fill(random.choice(legit_bodies), b), 0])

df = pd.DataFrame(rows, columns=["subject", "body", "label"]).sample(frac=1, random_state=42)
df.to_csv("data/emails.csv", index=False)
print("Done! Emails created:", len(df))