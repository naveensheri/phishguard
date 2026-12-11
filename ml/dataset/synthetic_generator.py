"""
Generates a small SYNTHETIC URL dataset so the training pipeline runs out of the box. It is NOT real phishing
data. For a credible model supply a real dataset (PhishTank, UCI Phishing Websites, OpenPhish) as a CSV with
columns: url,label  (1 = phishing, 0 = legitimate).
"""
import csv
import random
from pathlib import Path

random.seed(42)
LEGIT = ["google.com", "wikipedia.org", "github.com", "amazon.com", "nytimes.com", "microsoft.com", "apple.com",
         "spotify.com", "linkedin.com", "reddit.com", "stackoverflow.com", "mozilla.org", "bbc.com", "python.org"]
PATHS = ["", "/about", "/products", "/blog/2024/updates", "/help/faq", "/docs/api", "/search?q=news"]
PATTERNS = [
    "http://{ip}/{brand}/login/verify", "http://{brand}-secure-login.{tld}/account/update",
    "http://{brand}.{sub}.{tld}/wp-login/confirm.php?id={n}", "http://verify-{brand}-account.{tld}/signin",
    "http://{brand}support.{tld}/{path}", "http://{n}.{tld}/{brand}/reset-password?token={h}",
]
BRANDS = ["paypal", "microsoft", "apple", "netflix", "chase", "amazon", "coinbase"]
TLDS = ["xyz", "top", "gq", "tk", "ml", "click", "win"]


def generate(n_legit=150, n_phish=150):
    rows = [(f"https://www.{random.choice(LEGIT)}{random.choice(PATHS)}", 0) for _ in range(n_legit)]
    for _ in range(n_phish):
        h = "".join(random.choice("abcdef0123456789") for _ in range(8))
        rows.append((random.choice(PATTERNS).format(
            ip=".".join(str(random.randint(1, 254)) for _ in range(4)), brand=random.choice(BRANDS),
            tld=random.choice(TLDS), sub="-".join(random.choice(BRANDS) for _ in range(random.randint(1, 3))),
            n=random.randint(1000, 99999), h=h, path="account-verify-" + h[:4]), 1))
    random.shuffle(rows)
    return rows


def write_csv(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["url", "label"])
        w.writerows(rows)
