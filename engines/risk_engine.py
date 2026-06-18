# Risk Weights defined by user specifications
WEIGHTS = {
    "MULTIPLE_FACE": 50,
    "PHONE_DETECTED": 40,
    "BOOK_DETECTED": 20,
    "LOOKING_AWAY": 10,
    "FULLSCREEN_EXIT": 20,
    "TAB_SWITCH": 15,
    "COPY": 10,
    "PASTE": 15,
    "RIGHT_CLICK": 5
}

def calculate_risk_score(active_violations: list) -> int:
    """Calculates cumulative risk score for currently active violations in a frame."""
    score = 0
    for violation in active_violations:
        if violation in WEIGHTS:
            score += WEIGHTS[violation]
    return score

def get_risk_level(score: int) -> str:
    """Classifies risk level based on the computed score.
    0-20: SAFE
    21-50: WARNING
    51+: HIGH RISK
    """
    if score <= 20:
        return "SAFE"
    elif score <= 50:
        return "WARNING"
    else:
        return "HIGH RISK"