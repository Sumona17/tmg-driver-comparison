from copy import deepcopy

try:
    from backend.services.mock_guidewire_data import (
        MOCK_GUIDEWIRE_POLICY_RESPONSE,
    )
except ImportError:
    from services.mock_guidewire_data import (
        MOCK_GUIDEWIRE_POLICY_RESPONSE,
    )


def extract_previous_drivers(policy_response):
    business_auto_line = policy_response.get(
        "BusinessAutoLine",
        {}
    )

    return deepcopy(
        business_auto_line.get("Drivers", [])
    )


def fetch_previous_drivers():
    return extract_previous_drivers(
        MOCK_GUIDEWIRE_POLICY_RESPONSE
    )


def fetch_mock_previous_drivers():
    previous_drivers = fetch_previous_drivers()

    return {
        "description": (
            "Mock Guidewire policy response with previous "
            "drivers extracted from BusinessAutoLine.Drivers."
        ),
        "policy_number": MOCK_GUIDEWIRE_POLICY_RESPONSE.get(
            "PolicyNumber"
        ),
        "previous_driver_count": len(previous_drivers),
        "previous_drivers": previous_drivers,
        "guidewire_policy_response": deepcopy(
            MOCK_GUIDEWIRE_POLICY_RESPONSE
        ),
    }
