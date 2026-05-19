
import re

FIELD_ALIASES = {
    "full_name": [
        "full_name",
        "full name",
        "name",
        "driver_name",
        "driver name",
        "employee_name",
        "employee name",
    ],
    "first_name": [
        "first_name",
        "first name",
        "firstname",
        "firstName",
        "driver_first_name",
    ],
    "last_name": [
        "last_name",
        "last name",
        "lastname",
        "lastName",
        "driver_last_name",
    ],
    "license_no": [
        "license_no",
        "license number",
        "driver license number",
        "license_no.",
        "license #",
        "license",
        "license_number",
        "licenseNumber",
        "driver_license_no",
    ],
    "state": [
        "state",
        "issuing state",
        "license_state",
        "driver_state",
    ],
}


def split_full_name(full_name):
    normalized_name = normalize_text(full_name)

    if not normalized_name:
        return "", ""

    name_parts = normalized_name.split()

    if len(name_parts) == 1:
        return name_parts[0], ""

    return name_parts[0], " ".join(name_parts[1:])


def split_display_name(full_name):
    display_name = display_text(full_name)

    if not display_name:
        return "", ""

    name_parts = display_name.split()

    if len(name_parts) == 1:
        return name_parts[0], ""

    return name_parts[0], " ".join(name_parts[1:])


def normalize_key(value):
    return re.sub(
        r'[^a-z0-9]',
        '',
        normalize_text(value)
    )


def normalize_text(value):

    if value is None:
        return ""

    return str(value).strip().lower()


def display_text(value):
    if value is None:
        return ""

    return str(value).strip()

def clean_license(license_no):

    return re.sub(
        r'[^a-zA-Z0-9]',
        '',
        normalize_text(license_no)
    )


def get_driver_field(driver, field_name):
    normalized_driver = {
        normalize_key(key): value
        for key, value in driver.items()
    }

    for alias in FIELD_ALIASES[field_name]:
        alias_key = normalize_key(alias)

        if alias_key in normalized_driver:
            return normalized_driver[alias_key]

    return None


def format_driver_for_display(driver):
    full_name = get_driver_field(driver, "full_name")

    parsed_first_name, parsed_last_name = (
        split_display_name(full_name)
    )

    first_name = display_text(
        get_driver_field(driver, "first_name")
    ) or parsed_first_name

    last_name = display_text(
        get_driver_field(driver, "last_name")
    ) or parsed_last_name

    return {
        "first_name": first_name,
        "last_name": last_name,
        "license_no": display_text(
            get_driver_field(driver, "license_no")
        ),
        "state": display_text(
            get_driver_field(driver, "state")
        ),
    }


def normalize_driver(driver):
    full_name = get_driver_field(driver, "full_name")

    parsed_first_name, parsed_last_name = split_full_name(
        full_name
    )

    first_name = normalize_text(
        get_driver_field(driver, "first_name")
    ) or parsed_first_name

    last_name = normalize_text(
        get_driver_field(driver, "last_name")
    ) or parsed_last_name


    return {
        "first_name": first_name,

        "last_name": last_name,

        "license_no":
            clean_license(
                get_driver_field(
                    driver,
                    "license_no"
                )
            ),

        "state":
            normalize_text(
                get_driver_field(
                    driver,
                    "state"
                )
            )
    }
