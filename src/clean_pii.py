import re

def anonymize_text(text: str) -> str:
    """
    Anonymizes sensitive PII in job postings and text descriptions from Pakistani sources.
    Replaces:
    - Pakistani phone numbers (+92..., 03XX-...)
    - Email addresses
    - WhatsApp links (wa.me/..., chat.whatsapp.com/...)
    - CNIC numbers (XXXXX-XXXXXXX-X)
    with [REDACTED].
    """
    if not isinstance(text, str):
        return str(text)

    # 1. WhatsApp links (must precede general URLs/phones if needed, or matched specifically)
    # Matches wa.me/923XXXXXXXXX, chat.whatsapp.com/ABC..., etc.
    whatsapp_pattern = re.compile(
        r'(?:https?://)?(?:www\.)?(?:wa\.me/\d+|chat\.whatsapp\.com/[A-Za-z0-9]+)',
        re.IGNORECASE
    )
    text = whatsapp_pattern.sub('[REDACTED]', text)

    # 2. Email addresses
    email_pattern = re.compile(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    )
    text = email_pattern.sub('[REDACTED]', text)

    # 3. Pakistani CNIC numbers (e.g., 35202-1234567-1 or 3520212345671)
    cnic_pattern = re.compile(
        r'\b\d{5}-\d{7}-\d\b|\b\d{13}\b'
    )
    text = cnic_pattern.sub('[REDACTED]', text)

    # 4. Pakistani phone numbers (+92XXXXXXXXXX, 03XXXXXXXXX, with optional hyphens/spaces)
    # Matches +92 3XX XXXXXXX, 03XX-XXXXXXX, 03XXXXXXXXX, +923XXXXXXXXX
    phone_pattern = re.compile(
        r'(?:\+92|0)?3\d{2}[-\s]?\d{7}\b|(?:\+92)\d{10}\b'
    )
    text = phone_pattern.sub('[REDACTED]', text)

    return text

if __name__ == "__main__":
    print("Running PII Anonymization Verification Tests...")
    
    test_cases = [
        ("Contact us at hr@company.pk or call 0300-1234567.", "Contact us at [REDACTED] or call [REDACTED]."),
        ("Send WhatsApp message to https://wa.me/923001234567 or join https://chat.whatsapp.com/AbC123XyZ.", "Send WhatsApp message to [REDACTED] or join [REDACTED]."),
        ("My CNIC is 35202-1234567-1 and phone is +923219876543.", "My CNIC is [REDACTED] and phone is [REDACTED]."),
        ("Alternative phone format: 0321 9876543 and email test.user@gmail.com.", "Alternative phone format: [REDACTED] and email [REDACTED].")
    ]

    passed = True
    for idx, (input_str, expected) in enumerate(test_cases, 1):
        result = anonymize_text(input_str)
        print(f"\nTest {idx}:")
        print(f"  Input:    {input_str}")
        print(f"  Output:   {result}")
        print(f"  Expected: {expected}")
        if result != expected:
            print(f"  STATUS: FAILED ❌")
            passed = False
        else:
            print(f"  STATUS: PASSED ✅")

    if passed:
        print("\nAll PII anonymization tests passed successfully!")
    else:
        print("\nSome PII anonymization tests failed.")
