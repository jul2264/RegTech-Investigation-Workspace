import re

def mask_pii(text: str) -> str:
    """
    Masks potential PII in the text.
    This is a basic implementation. For production, use more robust libraries like Presidio.
    """
    # Mask SSN
    text = re.sub(r'\d{3}-\d{2}-\d{4}', '[REDACTED_SSN]', text)
    # Mask Email
    text = re.sub(r'[\w\.-]+@[\w\.-]+', '[REDACTED_EMAIL]', text)
    # Mask Phone
    text = re.sub(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', '[REDACTED_PHONE]', text)
    return text

def format_currency(amount: float) -> str:
    return "${:,.2f}".format(amount)
