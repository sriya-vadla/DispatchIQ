
import React, { useState } from "react";
import {
  Eye,
  EyeOff,
  AlertCircle,
  ArrowRight,
  ShieldCheck,
  Info,
  Truck,
  LockKeyhole,
} from "lucide-react";
import "../styles/Login.css";

const API_BASE_URL =
  process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

export default function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!email.trim() || !password) {
      setError("Please fill in all fields.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({
          email: email.trim().toLowerCase(),
          password,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setError(
          data.detail || "Invalid email address or password."
        );
        return;
      }

      // Keep the token for the current browser session.
      sessionStorage.setItem("dispatchiq_access_token", data.access_token);

      const authenticatedUser = {
        id: data.user.user_id,
        user_id: data.user.user_id,
        company_id: data.user.company_id,
        firstName: data.user.first_name,
        lastName: data.user.last_name,
        name: `${data.user.first_name} ${data.user.last_name}`,
        email: data.user.email,
        role: data.user.role,
        companyName: data.user.company_name,
        token: data.access_token,
      };

      onLogin(authenticatedUser);
    } catch (err) {
      console.error("Login API error:", err);
      setError(
        "Unable to connect to DispatchIQ server. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  // These are the five actual accounts currently in PostgreSQL.
  // Passwords are intentionally not included.
  const demoAccounts = [
    {
      role: "Admin",
      email: "admin@dispatchiq.com",
    },
    {
      role: "CEO",
      email: "ceo@dispatchiq.com",
    },
    {
      role: "Operations Director",
      email: "sriya@dispatchiq.com",
    },
    {
      role: "Customer Success Manager",
      email: "manager@dispatchiq.com",
    },
    {
      role: "Support Agent",
      email: "agent@dispatchiq.com",
    },
  ];

  return (
    <div className="dispatch-login">
      <div className="login-glow login-glow-one" />
      <div className="login-glow login-glow-two" />
      <div className="login-grid" />

      <header className="login-header">
        <a href="/" className="login-brand">
          <img
            src="/assets/dispatchiq-logo.png"
            alt="DispatchIQ - Intelligent Logistics"
            className="login-logo"
          />
        </a>

        <a href="/" className="login-back-link">
          Back to website
          <ArrowRight size={15} />
        </a>
      </header>

      <main className="login-main">
        <section className="login-intro">
          <div className="login-eyebrow">
            <span className="login-status-dot" />
            INTELLIGENT LOGISTICS PLATFORM
          </div>

          <h1>
            Your operations.
            <br />
            <span>One intelligent</span>
            <br />
            workspace.
          </h1>

          <p className="login-intro-description">
            Access your DispatchIQ workspace to manage dispatch
            operations, understand shipment performance and make
            informed logistics decisions.
          </p>

          <div className="login-benefits">
            <div className="login-benefit">
              <span className="login-benefit-icon">
                <Truck size={19} />
              </span>
              <div>
                <strong>Connected operations</strong>
                <small>Manage dispatch activities centrally</small>
              </div>
            </div>

            <div className="login-benefit">
              <span className="login-benefit-icon">
                <ShieldCheck size={19} />
              </span>
              <div>
                <strong>Role-based workspace</strong>
                <small>Access your assigned work environment</small>
              </div>
            </div>

            <div className="login-benefit">
              <span className="login-benefit-icon">
                <LockKeyhole size={19} />
              </span>
              <div>
                <strong>Centralized access</strong>
                <small>One platform for logistics operations</small>
              </div>
            </div>
          </div>
        </section>

        <section className="login-card">
          <div className="login-card-heading">
            <div className="login-card-icon">
              <LockKeyhole size={23} />
            </div>

            <div>
              <h2>Welcome back</h2>
              <p>Sign in to your DispatchIQ account</p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="login-form">
            {error && (
              <div className="login-error" role="alert">
                <AlertCircle size={17} />
                <span>{error}</span>
              </div>
            )}

            <div className="login-field">
              <label htmlFor="email">Email address</label>
              <input
                type="email"
                id="email"
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                disabled={loading}
                autoComplete="username"
                required
              />
            </div>

            <div className="login-field">
              <label htmlFor="password">Password</label>

              <div className="login-password-wrap">
                <input
                  type={showPassword ? "text" : "password"}
                  id="password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  disabled={loading}
                  autoComplete="current-password"
                  required
                />

                <button
                  type="button"
                  className="login-password-toggle"
                  onClick={() => setShowPassword(!showPassword)}
                  disabled={loading}
                  aria-label={
                    showPassword ? "Hide password" : "Show password"
                  }
                >
                  {showPassword ? (
                    <EyeOff size={18} />
                  ) : (
                    <Eye size={18} />
                  )}
                </button>
              </div>
            </div>

            <button
              type="submit"
              className="login-submit"
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="login-spinner" />
                  Signing in...
                </>
              ) : (
                <>
                  Sign in to workspace
                  <ArrowRight size={18} />
                </>
              )}
            </button>
          </form>

          <div className="login-demo">
            <details>
              <summary>
                <span className="login-demo-title">
                  <Info size={17} />
                  Registered accounts
                </span>
                <span className="login-demo-label">5 accounts</span>
              </summary>

              <div className="login-demo-list">
                {demoAccounts.map((account) => (
                  <div className="login-demo-item" key={account.role}>
                    <div>
                      <strong>{account.role}</strong>
                      <span>{account.email}</span>
                    </div>

                    <button
                      type="button"
                      onClick={() => {
                        setEmail(account.email);
                        setPassword("");
                        setError("");
                      }}
                      disabled={loading}
                    >
                      Use account
                    </button>
                  </div>
                ))}
              </div>
            </details>
          </div>

          <p className="login-security-note">
            <ShieldCheck size={14} />
            Secure DispatchIQ workspace access
          </p>
        </section>
      </main>

      <footer className="login-footer">
        <span>
          © {new Date().getFullYear()} DispatchIQ. All rights reserved.
        </span>
        <span>INTELLIGENT LOGISTICS</span>
      </footer>
    </div>
  );
}
