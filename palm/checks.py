"""Cross-checks that catch the data-quality hazards found while building the pilot."""


def implied_from_pct(prior_level, pct_change):
    """Level implied by a stated percent change from a prior level."""
    return prior_level * (1.0 + pct_change / 100.0)


def cross_check_first_print(stated, prior_level, pct_change, tol):
    """Compare a stated level with the one implied by the stated percent change.

    All levels in the same unit. Returns (ok, implied, gap).
    Example from the pilot: The Star said September exports were 1.22 Mt, down 12.13 percent
    from 1.29 Mt. Implied is 1.1335, gap 0.0865, so the stated level fails with tol 0.03.
    """
    implied = implied_from_pct(prior_level, pct_change)
    gap = stated - implied
    return abs(gap) <= tol, implied, gap


def shows_render_date_risk(header_date, article_weekday, article_day_of_month, article_month):
    """True if a page header date cannot be the article date (weekday does not match).

    Used on the aggregator pages whose header shows the render date. Pass the weekday and
    day named in the article text; header_date is a datetime.date.
    """
    import datetime
    year = header_date.year
    try:
        d = datetime.date(year, article_month, article_day_of_month)
    except ValueError:
        return True
    return d.strftime("%A").lower() != article_weekday.lower()
