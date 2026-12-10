const API_BASE_URL =
  process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

async function request(path, options) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
      ...options.headers,
    },
    ...options,
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.detail || "Unable to complete the onboarding request.");
  }

  return payload;
}

export function registerCompany(data) {
  return request("/companies/register", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function verifyCompanyEmail(token) {
  return request("/companies/verify-email", {
    method: "POST",
    body: JSON.stringify({ token }),
  });
}

export function resendCompanyVerification(data) {
  return request("/companies/resend-verification", {
    method: "POST",
    body: JSON.stringify(data),
  });
}
