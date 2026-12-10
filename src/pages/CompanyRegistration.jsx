import React, { useState } from "react";
import { ArrowRight, Building2, CheckCircle2, ShieldCheck } from "lucide-react";

import { registerCompany } from "../services/onboardingService";
import "../styles/Login.css";


const initialForm = {
  company_name: "",
  registration_code: "",
  business_email: "",
  first_name: "",
  last_name: "",
  admin_email: "",
  password: "",
};


export default function CompanyRegistration() {
  const [form, setForm] = useState(initialForm);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const updateField = (event) => {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  };

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await registerCompany(form);
      setResult(response);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dispatch-login">
      <div className="login-glow login-glow-one" />
      <div className="login-glow login-glow-two" />
      <div className="login-grid" />
      <header className="login-header">
        <a href="/" className="login-brand">
          <img src="/assets/dispatchiq-logo.png" alt="DispatchIQ Intelligent Logistics" className="login-logo" />
        </a>
        <a href="/login" className="login-back-link">Already registered? Sign in <ArrowRight size={15} /></a>
      </header>

      <main className="login-main">
        <section className="login-intro">
          <div className="login-eyebrow"><Building2 size={15} /> COMPANY ONBOARDING</div>
          <h1>Build your<br /><span>DispatchIQ workspace.</span></h1>
          <p className="login-intro-description">
            Register your company, verify its business email, and await platform approval before activating operations.
          </p>
        </section>

        <section className="login-card">
          {result ? (
            <div className="login-card-heading" style={{ display: "block" }}>
              <CheckCircle2 size={34} color="#22c55e" />
              <h2 style={{ marginTop: 14 }}>Registration received</h2>
              <p>{result.message}</p>
              <p className="login-security-note" style={{ marginTop: 20 }}>
                <ShieldCheck size={14} /> Registration reference: {result.registration_code}
              </p>
              <a href="/login" className="login-submit" style={{ marginTop: 18, textDecoration: "none" }}>Return to sign in</a>
            </div>
          ) : (
            <>
              <div className="login-card-heading">
                <div className="login-card-icon"><Building2 size={23} /></div>
                <div><h2>Register your company</h2><p>Create the initial Company Admin account.</p></div>
              </div>
              <form onSubmit={submit} className="login-form">
                {error && <div className="login-error" role="alert">{error}</div>}
                <div className="login-field"><label htmlFor="company_name">Company name</label><input id="company_name" name="company_name" value={form.company_name} onChange={updateField} required disabled={loading} /></div>
                <div className="login-field"><label htmlFor="registration_code">Registration code</label><input id="registration_code" name="registration_code" value={form.registration_code} onChange={updateField} placeholder="ACME-2026" required disabled={loading} /></div>
                <div className="login-field"><label htmlFor="business_email">Business email</label><input id="business_email" name="business_email" type="email" value={form.business_email} onChange={updateField} required disabled={loading} /></div>
                <div className="login-field"><label htmlFor="first_name">Administrator first name</label><input id="first_name" name="first_name" value={form.first_name} onChange={updateField} required disabled={loading} /></div>
                <div className="login-field"><label htmlFor="last_name">Administrator last name</label><input id="last_name" name="last_name" value={form.last_name} onChange={updateField} required disabled={loading} /></div>
                <div className="login-field"><label htmlFor="admin_email">Administrator email</label><input id="admin_email" name="admin_email" type="email" value={form.admin_email} onChange={updateField} required disabled={loading} /></div>
                <div className="login-field"><label htmlFor="password">Password</label><input id="password" name="password" type="password" minLength="12" value={form.password} onChange={updateField} required disabled={loading} autoComplete="new-password" /></div>
                <button type="submit" className="login-submit" disabled={loading}>{loading ? "Registering..." : <>Register company <ArrowRight size={18} /></>}</button>
              </form>
            </>
          )}
        </section>
      </main>
    </div>
  );
}
