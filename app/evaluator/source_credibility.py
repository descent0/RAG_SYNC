
from urllib.parse import urlparse


TRUSTED_DOMAINS = {
    "gov": 0.95,
    "edu": 0.95,
    "nature.com": 0.90,
    "science.org": 0.90,
    "ieee.org": 0.90,
    "acm.org": 0.90,
    "reuters.com": 0.80,
    "bbc.com": 0.80,
}


def assess_source(url):

    domain = urlparse(url).hostname

    if not domain:
        return {
            "score": 0.0,
            "level": "LOW"
        }

    domain = domain.lower().removeprefix("www.")

    score = 0.40

    for trusted_domain, trusted_score in TRUSTED_DOMAINS.items():

        if domain == trusted_domain or domain.endswith("." + trusted_domain):
            score = trusted_score
            break

    if score >= 0.85:
        level = "HIGH"
    elif score >= 0.65:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "domain": domain,
        "score": score,
        "level": level
    }
