
import React from "react";
import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  BrainCircuit,
  CheckCircle2,
  Layers3,
  MapPin,
  Package,
  Route,
  ShieldCheck,
  Truck,
  Workflow,
  Zap,
} from "lucide-react";

import "../styles/Landing.css";

export default function Landing() {
  const navigateToLogin = () => {
    window.location.href = "/login";
  };

  const navigateToRegistration = () => {
    window.location.href = "/register-company";
  };

  const features = [
    {
      icon: <BrainCircuit size={22} />,
      title: "AI Delay Intelligence",
      description:
        "Analyze shipment information and identify potential delivery delays to support faster decisions.",
    },
    {
      icon: <Route size={22} />,
      title: "Smart Dispatch Planning",
      description:
        "Organize dispatch operations and make informed routing decisions using available shipment data.",
    },
    {
      icon: <Package size={22} />,
      title: "Shipment Visibility",
      description:
        "Keep shipment information organized and make delivery progress easier to monitor.",
    },
    {
      icon: <Workflow size={22} />,
      title: "Workflow Automation",
      description:
        "Simplify repetitive dispatch activities through configurable workflow processes.",
    },
    {
      icon: <BarChart3 size={22} />,
      title: "Operational Analytics",
      description:
        "Explore operational data through dashboards, trends and performance insights.",
    },
    {
      icon: <ShieldCheck size={22} />,
      title: "Centralized Management",
      description:
        "Bring customers, shipments and dispatch operations together in one platform.",
    },
  ];

  const steps = [
    {
      number: "01",
      title: "Connect your operations",
      description:
        "Bring relevant shipment, customer and dispatch information into one workspace.",
    },
    {
      number: "02",
      title: "Analyze and plan",
      description:
        "Use operational insights to understand risks and organize dispatch activities.",
    },
    {
      number: "03",
      title: "Monitor progress",
      description:
        "Review shipment progress and operational information from a centralized dashboard.",
    },
  ];

  return (
    <div className="dispatch-landing">

      {/* Navigation */}
      <nav className="landing-nav">
       <a href="/" className="landing-brand">
  <img
    src="/assets/dispatchiq-logo.png"
    alt="DispatchIQ Intelligent Logistics"
    className="landing-logo"
  />
</a>

        <div className="landing-links">
          <a href="#features">Features</a>
          <a href="#how-it-works">How it works</a>
          <a href="#platform">Platform</a>
        </div>

        <div className="landing-actions">
          <button
            className="landing-btn landing-btn-outline"
            onClick={navigateToLogin}
          >
            Log in
          </button>

          <button
            className="landing-btn landing-btn-primary"
            onClick={navigateToRegistration}
          >
            Get started <ArrowUpRight size={16} />
          </button>
        </div>
      </nav>

      <main>

        {/* Hero */}
        <section className="landing-container landing-hero">
          <div className="hero-glow"></div>

          <div className="hero-content">
            <div className="hero-eyebrow">
              <span className="hero-dot"></span>
              INTELLIGENT DISPATCH MANAGEMENT
            </div>

            <h1 className="hero-title">
              Move smarter.
              <br />
              Deliver with
              <br />
              <span className="hero-gradient-text">
                intelligence.
              </span>
            </h1>

            <p className="hero-description">
              DispatchIQ brings shipment visibility, dispatch planning,
              operational analytics and AI-assisted delay insights
              together in one centralized logistics platform.
            </p>

            <div className="hero-buttons">
              <button
                className="landing-btn landing-btn-primary"
                onClick={navigateToLogin}
              >
                Explore the platform
                <ArrowRight size={17} />
              </button>

              <a
                href="#features"
                className="landing-btn landing-btn-outline"
              >
                Discover features
              </a>
            </div>
          </div>

          {/* Network visual */}
          <div className="hero-visual" id="platform">
            <div className="network-card">
              <div className="network-card-header">
                <span>Dispatch Network Overview</span>
                <span className="live-indicator">
                  ● PLATFORM VISUAL
                </span>
              </div>

              <div className="network-map">
                <svg
                  viewBox="0 0 400 280"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                  aria-label="Illustration of connected delivery locations"
                  role="img"
                >
                  <path
                    className="map-route"
                    d="M65 205 C105 165 110 95 175 105 S260 215 330 155"
                  />

                  <path
                    className="map-route"
                    d="M175 105 C190 55 265 45 315 75"
                  />

                  <path
                    className="map-route"
                    d="M65 205 C145 245 240 245 330 155"
                  />

                  <circle className="map-node" cx="65" cy="205" r="9" />
                  <circle className="map-node" cx="175" cy="105" r="9" />
                  <circle className="map-node" cx="315" cy="75" r="9" />
                  <circle className="map-node" cx="330" cy="155" r="9" />

                  <circle
                    className="map-node-center"
                    cx="175"
                    cy="105"
                    r="3"
                  />

                  <circle
                    className="map-node-center"
                    cx="65"
                    cy="205"
                    r="3"
                  />

                  <circle
                    className="map-node-center"
                    cx="330"
                    cy="155"
                    r="3"
                  />
                </svg>

                <div className="floating-status">
                  <small>PLATFORM CAPABILITIES</small>
                  <strong>
                    <Activity
                      size={14}
                      style={{
                        display: "inline",
                        marginRight: "5px",
                      }}
                    />
                    Connected operations
                  </strong>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Features */}
        <section
          className="landing-section"
          id="features"
        >
          <div className="landing-container">
            <div className="section-heading">
              <h2>
                Everything your dispatch
                operations need.
              </h2>

              <p>
                A unified workspace designed to bring
                visibility, intelligence and organization
                to delivery operations.
              </p>
            </div>

            <div className="feature-grid">
              {features.map((feature, index) => (
                <article
                  className="feature-card"
                  key={index}
                >
                  <div className="feature-icon">
                    {feature.icon}
                  </div>

                  <h3>{feature.title}</h3>
                  <p>{feature.description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* How it works */}
        <section
          className="landing-section"
          id="how-it-works"
        >
          <div className="landing-container">
            <div className="section-heading">
              <h2>
                From dispatch data
                to informed decisions.
              </h2>

              <p>
                A simple workflow for managing
                and understanding delivery operations.
              </p>
            </div>

            <div className="steps-grid">
              {steps.map((step) => (
                <article
                  className="step-card"
                  key={step.number}
                >
                  <span className="step-number">
                    {step.number}
                  </span>

                  <h3>{step.title}</h3>
                  <p>{step.description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* CTA */}
        <section className="landing-container">
          <div className="landing-cta">
            <h2>
              Bring your dispatch operations
              into one place.
            </h2>

            <p>
              Explore DispatchIQ and discover a
              more organized approach to delivery management.
            </p>

            <button
              className="landing-btn landing-btn-primary"
              onClick={navigateToLogin}
            >
              Enter DispatchIQ
              <ArrowRight size={17} />
            </button>
          </div>
        </section>

      </main>

      {/* Footer */}
      <footer className="landing-footer">
        <div className="landing-container footer-content">
          <div>
            <a href="/" className="landing-brand">
  <img
    src="/assets/dispatchiq-logo.png"
    alt="DispatchIQ - Intelligent Logistics"
    className="landing-logo"
  />
</a>

            <p className="footer-copy">
              Intelligent dispatch management.
            </p>
          </div>

          <div className="footer-links">
            <a href="/privacy">Privacy Policy</a>
            <a href="/cookies">Cookie Policy</a>
            <a href="/cookie-settings">Cookie Settings</a>
            <a href="/terms">Terms of Service</a>
          </div>

          <p className="footer-copy">
            © {new Date().getFullYear()} DispatchIQ.
            All rights reserved.
          </p>
        </div>
      </footer>

    </div>
  );
}
