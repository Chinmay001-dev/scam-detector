"""Rule-based red-flag overlay.

The ML model gives a score; these rules explain it in plain language by
surfacing the patterns students should learn to spot themselves.
"""
import re

RULES = [
    (
        "Asks for money (fee, deposit or registration charge). No genuine internship asks for payment.",
        re.compile(
            r"\b(fee|fees|deposit|registration charge|security (amount|deposit)|advance payment|"
            r"pay\b.*\b(to join|to register|to confirm)|refundable)\b",
            re.I,
        ),
    ),
    (
        "Unrealistic stipend or salary lure.",
        re.compile(
            r"(stipend upto|stipend up to|earn up to|upto\s*(?:rs\.?|₹|inr)\s*[\d,]+|"
            r"guaranteed (stipend|income|job|placement))",
            re.I,
        ),
    ),
    (
        "Urgency pressure (limited slots, apply now, offer expires).",
        re.compile(
            r"\b(limited (slots|seats)|only \d+ (slots|seats|positions)( left)?|apply (immediately|now|today)|"
            r"hurry|last chance|offer expires|filling fast)\b",
            re.I,
        ),
    ),
    (
        "Free email address instead of an official company domain.",
        re.compile(r"@(gmail|yahoo|hotmail|outlook|rediffmail)\.com", re.I),
    ),
    (
        "Asks for sensitive personal documents or bank details up front.",
        re.compile(r"\b(aadhaar|aadhar|pan card|bank details|account number|otp|passport copy)\b", re.I),
    ),
    (
        "Claims selection without an interview.",
        re.compile(r"\b(no interview|without (an )?interview|directly (selected|shortlisted)|instant selection)\b", re.I),
    ),
]


def find_red_flags(text):
    """Return the list of human-readable warnings that match the text."""
    return [label for label, rx in RULES if rx.search(text or "")]
