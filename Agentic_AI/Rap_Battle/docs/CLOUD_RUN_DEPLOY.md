# Cloud Run Deploy Checklist (Rap_Battle)

Stateless container deployment on Google Cloud Run (Free Tier, no database, no auth).

1. Authenticate and select your GCP project:
   ```bash
   gcloud auth login
   gcloud config set project YOUR_PROJECT_ID
   ```

2. Build and deploy from `Agentic_AI/Rap_Battle`:
   ```bash
   gcloud run deploy rap-battle \
     --source . \
     --region us-central1 \
     --allow-unauthenticated \
     --port 8080 \
     --timeout 300 \
     --set-env-vars GEMINI_API_KEY=YOUR_GEMINI_KEY,ELEVENLABS_API_KEY=YOUR_ELEVENLABS_KEY
   ```

3. Verify the deployed service URL serves `GET /` (200 OK) and streams SSE battles cleanly.
