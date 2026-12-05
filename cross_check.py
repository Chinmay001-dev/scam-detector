"""Offline cross-verification layer.

Extracts every domain mentioned in the posting (sender-like email addresses
and links) and checks whether they agree with each other. A common scam
pattern: the email claims one organization but asks you to register on a
different, lookalike domain.

Everything here is deterministic and offline - no API keys needed.
"""
import re
from difflib import SequenceMatcher

FREE_MAIL = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "rediffmail.com",
    "ymail.com", "live.com", "aol.com", "proton.me", "protonmail.com",
}

# Common two-part suffixes so registered-domain guessing stays sane in India/UK.
TWO_PART_TLDS = {"co.in", "co.uk", "org.in", "ac.in", "net.in", "gov.in", "com.au"}

EMAIL_RX = re.compile(r"[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})")
# Matches a domain at the start of a URL (scheme optional).
URL_RX = re.compile(r"(?:https?://|www\.)((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})", re.I)
# Bare domains not preceded by @ or part of an email, e.g. "register at adaptionlabs.ai".
BARE_DOMAIN_RX = re.compile(r"(?<![@\w.])((?:[A-Za-z0-9-]+\.)+(?:com|in|ai|io|net|org|co|xyz|tech|app|dev))\b", re.I)


def registered_domain(domain):
    """Best-effort registered domain, e.g. careers.example.co.in -> example.co.in."""
    parts = domain.lower().strip(".").split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_PART_TLDS:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else domain.lower()


def second_level(domain):
    """The name part of a registered domain: example.co.in -> example."""
    return registered_domain(domain).split(".")[0]


def extract_domains(text):
    """Return (email_domains, link_domains) as sorted lists of registered domains."""
    text = text or ""
    emails = {registered_domain(m) for m in EMAIL_RX.findall(text)}
    without_emails = EMAIL_RX.sub(" ", text)
    links = {registered_domain(m) for m in URL_RX.findall(without_emails)}
    links |= {registered_domain(m) for m in BARE_DOMAIN_RX.findall(without_emails)}
    links -= emails  # an email's domain is not a link
    return sorted(emails), sorted(links)


def similar(a, b):
    return SequenceMatcher(None, a, b).ratio()


def cross_check(text):
    """Human-readable warnings about domain disagreements in the text."""
    warnings = []
    emails, links = extract_domains(text)

    for sender in emails:
        if sender in FREE_MAIL and links:
            warnings.append(
                f"Sent from a free email address but links to {', '.join(links)} - "
                "a real company mails from its own domain."
            )
        for link in links:
            if link == sender:
                continue
            s, l = second_level(sender), second_level(link)
            if sender not in FREE_MAIL:
                warnings.append(
                    f"Domain mismatch: the sender is {sender} but the posting points to {link}. "
                    "Verify which one is the real organization before applying."
                )
            if s != l and similar(s, l) >= 0.55:
                warnings.append(
                    f"Lookalike domains: {sender} and {link} look similar but are not the same - "
                    "a classic impersonation pattern."
                )

    hyphenated = [d for d in emails + links if d.split(".")[0].count("-") >= 1 and second_level(d).count("-") >= 1]
    for d in sorted(set(hyphenated)):
        warnings.append(f"Hyphenated domain {d} - scammers often insert hyphens to mimic real company domains.")

    # Compare link domains against each other: a message pointing at two
    # different but similar domains is a classic impersonation setup.
    for i, a in enumerate(links):
        for b in links[i + 1:]:
            sa, sb = second_level(a), second_level(b)
            if sa != sb and similar(sa, sb) >= 0.55:
                warnings.append(
                    f"Lookalike domains: the message links to both {a} and {b} - "
                    "similar names, different domains. Verify the official site before registering."
                )
            elif sa != sb:
                warnings.append(
                    f"The message points to two different domains ({a} and {b}). "
                    "Confirm which one actually belongs to the organization."
                )

    # De-duplicate while preserving order.
    seen, out = set(), []
    for w in warnings:
        if w not in seen:
            seen.add(w)
            out.append(w)
    return out
