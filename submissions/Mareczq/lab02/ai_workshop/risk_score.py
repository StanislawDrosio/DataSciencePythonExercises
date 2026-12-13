def calculate_risk_score(age, cholesterol, max_heart_rate):
    # Komunikat mówi "positive", więc wszystkie trzy wartości muszą być > 0.
    if age <= 0 or cholesterol <= 0 or max_heart_rate <= 0:
        raise ValueError("All parameters must be positive.")
    return round(age * 0.2 + cholesterol * 0.05 - max_heart_rate * 0.03, 2)
