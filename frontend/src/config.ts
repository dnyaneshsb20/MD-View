const LOCAL_API_URL = "/api";
const HOSTED_API_URL = "https://your-hosted-backend-url.com";

// Change this one flag: false = local development, true = hosted presentation
const USE_HOSTED = false;

export const API_BASE_URL = (
  USE_HOSTED ? HOSTED_API_URL : LOCAL_API_URL
).replace(/\/+$/, "");
