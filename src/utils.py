# utils.py

def parse_float(value_str):
    """
    Konwertuje string na float, obsługując zarówno kropkę jak i przecinek.
    Zwraca None, jeśli konwersja się nie uda (puste pole lub tekst).
    """
    if not value_str:
        return None
    try:
        # Zamiana przecinka na kropkę
        cleaned_val = value_str.replace(',', '.')
        return float(cleaned_val)
    except ValueError:
        return None