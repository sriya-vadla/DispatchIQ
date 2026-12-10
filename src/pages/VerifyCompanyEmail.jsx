import React, { useState } from "react";
import { CheckCircle2, MailCheck, ArrowRight } from "lucide-react";

import { verifyCompanyEmail } from "../services/onboardingService";
import "../styles/Login.css";


export default function VerifyCompanyEmail() {
  const [token, setToken] = useState(() => new URLSearchParams(window.location.search).get("token") || "");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const response = await verifyCompanyEmail(token);
      setMessage(response.message);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dispatch-login">
      <div className="login-glow login-glow-one" /><div className="login-glow login-glow-two" /><div className="login-grid" />
      <header className="login-header"><a href="/" className="login-brand"><img src="/assets/dispatchiq-logo.png" alt="DispatchIQ Intelligent Logistics" className="login-logo" /></a></header>
      <main className="login-main">
        <section className="login-intro"><div className="login-eyebrow"><MailCheck size={15} /> EMAIL VERIFICATION</div><h1>Verify your<br /><span>company email.</span></h1><p className="login-intro-description">Email verification is required before your company can be reviewed for approval.</p></section>
        <section className="login-card">
          {message ? (
            <div className="login-card-heading" style={{ display: "block" }}><CheckCircle2 size={34} color="#22c55e" /><h2 style={{ marginTop: 14 }}>Email verified</h2><p>{message}</p><a href="/login" className="login-submit" style={{ marginTop: 18, textDecoration: "none" }}>Return to sign in <ArrowRight size={18} /></a></div>
          ) : (
            <><div className="login-card-heading"><div className="login-card-icon"><MailCheck size={23} /></div><div><h2>Confirm your email</h2><p>Use the secure token from your verification email.</p></div></div><form onSubmit={submit} className="login-form">{error && <div className="login-error" role="alert">{error}</div>}<div className="login-field"><label htmlFor="token">Verification token</label><input id="token" value={token} onChange={(event) => setToken(event.target.value)} required disabled={loading} autoComplete="off" /></div><button type="submit" className="login-submit" disabled={loading}>{loading ? "Verifying..." : "Verify company email"}</button></form></>
          )}
        </section>
      </main>
    </div>
  );
}
