try:
    from backend.utils.normalization import (
        format_driver_for_display,
        normalize_driver,
    )
    from backend.utils.fuzzy_match import (
        calculate_match_score,
    )
except ImportError:
    from utils.normalization import (
        format_driver_for_display,
        normalize_driver,
    )
    from utils.fuzzy_match import calculate_match_score

MATCH_THRESHOLD = 100

def compare_driver_lists(
    previous_drivers,
    renewal_drivers
):
    normalized_previous_drivers = [
        normalize_driver(d)
        for d in previous_drivers
    ]

    normalized_renewal_drivers = [
        normalize_driver(d)
        for d in renewal_drivers
    ]

    display_previous_drivers = [
        format_driver_for_display(d)
        for d in previous_drivers
    ]

    display_renewal_drivers = [
        format_driver_for_display(d)
        for d in renewal_drivers
    ]

    matched_previous = set()

    added_drivers = []
    matched_drivers = []

    for renewal_index, renewal in enumerate(
        normalized_renewal_drivers
    ):

        best_score = 0
        best_match_index = None

        for idx, previous in enumerate(
            normalized_previous_drivers
        ):

            if idx in matched_previous:
                continue

            score = calculate_match_score(
                renewal,
                previous
            )

            if score > best_score:
                best_score = score
                best_match_index = idx

        if best_score >= MATCH_THRESHOLD:

            matched_previous.add(best_match_index)

            matched_drivers.append({
                **display_renewal_drivers[renewal_index],
                "matching_score": best_score,
            })

        else:
            added_drivers.append(
                display_renewal_drivers[renewal_index]
            )

    deleted_drivers = []

    for idx, previous in enumerate(
        normalized_previous_drivers
    ):

        if idx not in matched_previous:
            deleted_drivers.append(
                display_previous_drivers[idx]
            )

    return {
        "added_drivers": added_drivers,
        "deleted_drivers": deleted_drivers,
        "matched_drivers": matched_drivers
    }
