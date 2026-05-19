# Frontend React

This Vite app is the shell for the project UI.

## Routes

- `/lossrun`: native React loss run flow
- `/mvr`: native React MVR driver comparison flow

## Local setup

1. Start the backend API on `http://localhost:8000`.
2. In `frontend-react`, start the React app:

```powershell
npm run dev
```

The `/mvr` route calls the backend upload endpoint at
`VITE_MVR_API_BASE_URL`. For local Vite development it now defaults
to `/api`, which is proxied to `VITE_MVR_API_PROXY_TARGET`
or `http://localhost:8000`.

## Environment

Copy `.env.example` to `.env` and set the values you need.

```text
VITE_MVR_API_BASE_URL=/api
VITE_MVR_API_PROXY_TARGET=http://localhost:8000
```
