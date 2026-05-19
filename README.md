# Driver Renewal Comparison

This project compares:

- Input 1: previous-driver data from Guidewire PolicyCenter
- Input 2: renewal-driver data from the Excel file uploaded in
  the frontend

For now, Input 1 is mocked in the backend so you can test the
pipeline before the real Guidewire API is available.

The comparison returns:

- added drivers
- deleted drivers
- matched drivers

## Mock Guidewire data

The backend now uses one combined mock Guidewire previous-driver
pool for every comparison. There is no policy number input in the
test flow.

## Mock data endpoints

Start the backend and call these endpoints:

```text
GET /mock-previous-drivers
POST /compare-drivers
```

`GET /mock-previous-drivers` returns the full mocked previous-
driver list used by the comparison service.

## Comparison pipeline

1. Upload the renewal-driver Excel file in the frontend.
2. The frontend reads the Excel and sends those rows as
   `renewal_drivers` to the backend.
3. The backend fetches the full mocked Guidewire previous-driver
   list.
4. The backend runs fuzzy matching and returns added, deleted,
   and matched drivers.

## Renewal Excel columns

Your renewal Excel can use these exact column names:

- `first_name`
- `last_name`
- `license_no`
- `state`

Common header variants are also accepted, including `First Name`,
`Last Name`, `License Number`, and `State`.

If your Excel has a single name column instead of separate first
and last name columns, these are also supported:

- `full_name`
- `Full Name`
- `Name`
- `Driver Name`
