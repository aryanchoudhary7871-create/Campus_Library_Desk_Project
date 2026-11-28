from datetime import date
FINE_PER_DAY = 2
MAX_FINE = 50

def calculate_fine(due_date: date, return_date: date) -> tuple[int, int]:
    """Return late days and the fine in rupees, capped at Rs. 50 per book."""
    late_days = max(0, (return_date - due_date).days)
    return late_days, min(late_days * FINE_PER_DAY, MAX_FINE)

def current_fine(due_date: date, as_of: date | None = None) -> int:
    """Estimate the fine for an open loan as of the supplied date."""
    _, amount = calculate_fine(due_date, as_of or date.today())
    return amount
