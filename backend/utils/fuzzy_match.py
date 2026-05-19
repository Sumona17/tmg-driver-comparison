def calculate_match_score(
    driver1,
    driver2
):
    if not driver1["license_no"] or not driver2["license_no"]:
        return 0

    if driver1["state"] != driver2["state"]:
        return 0

    if driver1["license_no"] == driver2["license_no"]:
        return 100

    return 0
