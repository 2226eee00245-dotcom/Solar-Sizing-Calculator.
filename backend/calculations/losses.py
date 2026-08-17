"""
System loss model.

Instead of assuming a flat "system efficiency = 80%", the overall performance
ratio (PR) is built up from individually documented loss components:

    PR = product over components of (1 - loss_i)

Loss components (fractions):
    temperature, shading, soiling, inverter, dc_cable, ac_cable,
    mismatch, availability
"""

from utils.constants import DEFAULT_LOSSES


def calculate_performance_ratio(loss_overrides=None):
    """
    Build the overall performance ratio from individual loss components.

    Args:
        loss_overrides: dict of loss percentages (0-90) overriding defaults.
                        Keys match DEFAULT_LOSSES.

    Returns:
        dict with each component (as fraction), the overall PR, and the
        total combined loss percentage.
    """
    components = dict(DEFAULT_LOSSES)
    if loss_overrides:
        for key, pct in loss_overrides.items():
            if key in components:
                components[key] = float(pct) / 100.0

    pr = 1.0
    for loss in components.values():
        pr *= (1.0 - loss)

    return {
        "components": {k: round(v * 100, 2) for k, v in components.items()},
        "performance_ratio": round(pr, 4),
        "total_loss_pct": round((1.0 - pr) * 100, 2),
    }
