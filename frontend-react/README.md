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
`VITE_MVR_API_BASE_URL`. To call AWS API Gateway directly, point it
at your invoke URL and set `VITE_MVR_UPLOAD_ENDPOINT=/upload-url`.
For local Vite development you can still use `/api`, which is proxied
to `VITE_MVR_API_PROXY_TARGET` or `http://localhost:8000`.

## Environment

Copy `.env.example` to `.env` and set the values you need.

```text
VITE_MVR_API_BASE_URL=https://r75tqj75ec.execute-api.us-east-1.amazonaws.com/dev
VITE_MVR_UPLOAD_ENDPOINT=/upload-url
VITE_MVR_API_PROXY_TARGET=http://localhost:8000
```
