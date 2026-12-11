import html
import re
import pandas as pd
import numpy as np

def clean_text(text: str) -> str:
    """
    Cleans job posting text:
    - Safely handles None or NaN values by returning "".
    - Decodes HTML entities (html.unescape).
    - Strips HTML tags (<[^>]+>) and URLs (http\\S+|www\\.\\S+).
    - Converts text to lowercase.
    - Collapses repeated whitespace/newlines into a single space and strips leading/trailing spaces.
    """
    if text is None or (isinstance(text, float) and np.isnan(text)) or pd.isna(text):
        return ""
    
    text_str = str(text)

    # 1. Decode HTML entities
    text_str = html.unescape(text_str)

    # 2. Strip HTML tags
    text_str = re.sub(r'<[^>]+>', ' ', text_str)

    # 3. Strip URLs
    text_str = re.sub(r'https?://\S+|www\.\S+', ' ', text_str)

    # 4. Convert to lowercase
    text_str = text_str.lower()

    # 5. Collapse whitespace and newlines into a single space, then strip
    text_str = re.sub(r'\s+', ' ', text_str).strip()

    return text_str

def combine_emscad_fields(df: pd.DataFrame) -> pd.Series:
    """
    Combines 5 core text fields from the EMSCAD dataset:
    title, company_profile, description, requirements, benefits.
    Fills missing values with "", concatenates them with spaces, and applies clean_text().
    """
    text_fields = ['title', 'company_profile', 'description', 'requirements', 'benefits']
    
    # Ensure all required columns exist, fallback to empty string if missing
    for col in text_fields:
        if col not in df.columns:
            df[col] = ""

    # Fill NaN values with empty string and combine
    combined = (
        df['title'].fillna('') + ' ' +
        df['company_profile'].fillna('') + ' ' +
        df['description'].fillna('') + ' ' +
        df['requirements'].fillna('') + ' ' +
        df['benefits'].fillna('')
    )

    return combined.apply(clean_text)

if __name__ == "__main__":
    print("Running Preprocessing & Text Cleaning Verification Tests...\n")

    # Test 1: HTML tags, entities, URLs, uppercase, and newlines
    sample_html_text = """
    <h2><b>Senior Python Developer</b></h2>
    <p>We are hiring &amp; looking for a developer. Visit us at https://example.com/jobs or www.example.com!</p>
    <br/>
    <p>Requirements: 3+ years experience.</p>
    """
    cleaned_sample = clean_text(sample_html_text)
    print(f"Original HTML Text:\n{sample_html_text}")
    print(f"Cleaned Text:\n'{cleaned_sample}'\n")

    expected_cleaned = "senior python developer we are hiring & looking for a developer. visit us at or requirements: 3+ years experience."
    assert cleaned_sample == expected_cleaned, f"Mismatch!\nExpected: '{expected_cleaned}'\nGot:      '{cleaned_sample}'"
    print("Test 1 (HTML, entities, URLs, lowercasing, whitespace collapse): PASSED ✅\n")

    # Test 2: Handling None, NaN, and empty inputs
    none_result = clean_text(None)
    nan_result = clean_text(float('nan'))
    empty_result = clean_text("")

    print(f"None input result: '{none_result}'")
    print(f"NaN input result:  '{nan_result}'")
    print(f"Empty input result: '{empty_result}'")

    assert none_result == "" and nan_result == "" and empty_result == "", "NaN/None handling failed!"
    print("Test 2 (Safe None/NaN/Empty handling): PASSED ✅\n")

    # Test 3: combine_emscad_fields DataFrame test
    mock_df = pd.DataFrame({
        'title': ['<b>Data Scientist</b>', None],
        'company_profile': [None, 'Tech Corp'],
        'description': ['Looking for ML engineers.', 'Python &amp; SQL required.'],
        'requirements': ['Degree in CS', ''],
        'benefits': ['Health insurance', None]
    })

    combined_series = combine_emscad_fields(mock_df)
    print("Combined EMSCAD fields results:")
    for idx, text in enumerate(combined_series):
        print(f"  Row {idx}: '{text}'")

    assert len(combined_series) == 2
    print("Test 3 (combine_emscad_fields): PASSED ✅\n")
    print("All preprocessing verification tests completed successfully!")
