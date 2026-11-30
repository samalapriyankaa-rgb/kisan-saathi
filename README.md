# Kisan Saathi 🌾
Voice-first, mobile-friendly farmer procurement prototype for the Scaler × Wispr Flow India Runs on Voice hackathon.

## Run with Docker
From the root of the repository:

```sh
docker compose up --build
```

Open http://localhost:8080. The default build requires no secrets, dependency installation, database, or additional setup. Stop using Ctrl+C. Docker itself must already be installed and running. Docker execution has not been verified.

## Run without Docker
With Node.js 20+ installed, run npm start, then open http://localhost:8080. There are no npm dependencies. npm test checks JavaScript syntax.

## Farmer experience
Telugu, English and Hindi; tap the farmer guide to start conversational registration. Confirm answers by tapping the guide or retry with the microphone. Sell produce, find fictional procurement centres, select slots, track and cancel a booking, and view a simulated procurement desk. The prototype stores data locally in the browser. Use fictional information during demonstrations.

## Wispr Flow integration
Use an installed and configured Wispr Flow app to dictate answers into the answer field, then confirm. The website cannot launch the native Flow recorder automatically. Browser speech recognition is a separately labelled fallback.

An optional direct API path is implemented. Copy .env.example to .env and set WISPR_API_KEY locally with your developer API key. Then run docker compose up --build. The API key is kept server-side. Live API access has not been verified. Do not commit your key or enable a paid key in a public deployment without access controls and rate limits.

Official references: https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation and https://api-docs.wisprflow.ai/rest_api_quickstart.

## Replace placeholder assets
Copy your farmer model to public/assets/farmer.glb and replace public/assets/logo.svg with your own logo. A CDN-based model viewer requires internet. The built-in vector illustration is a temporary replacement.

## Limitations
Only three interface languages; browser speech output depends on available voices. The conversational logic is deterministic. Prices, centres, distances, slots and booking statuses are simulated, and data is device-local. There is no real procurement or operator authentication. Docker and live Wispr API execution require verification before submission.
