
import React, { useState } from "react";
import {
  Cookie,
  ShieldCheck,
  Settings,
  BarChart3,
  SlidersHorizontal,
  ArrowLeft,
  CheckCircle2,
  RotateCcw
} from "lucide-react";
import "../App.css";

const cookieCategories = [
  {
    id: "essential",
    title: "Essential Cookies",
    description:
      "These are necessary for the website to function securely, maintain navigation and support essential account-related features.",
    required: true,
    icon: ShieldCheck
  },
  {
    id: "functional",
    title: "Functional Cookies",
    description:
      "These may remember your preferences and settings to provide a more convenient experience.",
    required: false,
    icon: Settings
  },
  {
    id: "analytics",
    title: "Analytics Cookies",
    description:
      "These may help understand website usage and performance so that the DispatchIQ experience can be improved.",
    required: false,
    icon: BarChart3
  }
];

export default function CookieSettings() {
  const [preferences, setPreferences] = useState(() => {
    try {
      const saved = localStorage.getItem("dispatchiq_cookie_preferences");
      return saved
        ? JSON.parse(saved)
        : {
            essential: true,
            functional: false,
            analytics: false
          };
    } catch {
      return {
        essential: true,
        functional: false,
        analytics: false
      };
    }
  });

  const [savedMessage, setSavedMessage] = useState(false);

  const updatePreference = (id, checked) => {
    if (id === "essential") return;

    setPreferences((previous) => ({
      ...previous,
      [id]: checked
    }));

    setSavedMessage(false);
  };

  const savePreferences = () => {
    try {
      localStorage.setItem(
        "dispatchiq_cookie_preferences",
        JSON.stringify({
          ...preferences,
          essential: true,
          updatedAt: new Date().toISOString()
        })
      );

      setSavedMessage(true);
    } catch {
      setSavedMessage(false);
      alert("Unable to save preferences in this browser.");
    }
  };

  const acceptAll = () => {
    setPreferences({
      essential: true,
      functional: true,
      analytics: true
    });
    try {
      localStorage.setItem(
        "dispatchiq_cookie_preferences",
        JSON.stringify({
          essential: true,
          functional: true,
          analytics: true,
          updatedAt: new Date().toISOString()
        })
      );
      setSavedMessage(true);
    } catch {
      alert("Unable to save preferences in this browser.");
    }
  };

  const rejectOptional = () => {
    setPreferences({
      essential: true,
      functional: false,
      analytics: false
    });
    try {
      localStorage.setItem(
        "dispatchiq_cookie_preferences",
        JSON.stringify({
          essential: true,
          functional: false,
          analytics: false,
          updatedAt: new Date().toISOString()
        })
      );
      setSavedMessage(true);
    } catch {
      alert("Unable to save preferences in this browser.");
    }
  };

  const goBack = () => {
    window.history.back();
  };

  return (
    <div className="dispatch-policy-page cookie-settings-page">
      
<header className="policy-header">
  <div className="policy-header-inner">

    <button
      type="button"
      className="policy-back-button"
      onClick={() => {
        window.history.pushState({}, "", "/");
        window.dispatchEvent(new PopStateEvent("popstate"));
        window.scrollTo(0, 0);
      }}
    >
      <ArrowLeft size={18} />
      <span>Back to Home</span>
    </button>

    <div className="policy-brand">
      <img
        src="/assets/dispatchiq-logo.png"
        alt="DispatchIQ Intelligent Logistics"
        className="policy-logo"
      />
    </div>

  </div>
</header>


      <main className="cookie-settings-container">
        <div className="cookie-settings-heading">
          <div className="cookie-settings-icon">
            <Cookie size={28} />
          </div>

          <span className="policy-eyebrow">
            PRIVACY PREFERENCES
          </span>

          <h1>Cookie Settings</h1>

          <p>
            Manage how DispatchIQ uses optional cookies and similar
            technologies. You can update your preferences whenever
            you choose.
          </p>
        </div>

        <div className="cookie-settings-notice">
          <ShieldCheck size={21} />
          <div>
            <strong>Your privacy matters</strong>
            <p>
              Essential technologies cannot be disabled because they
              support the basic operation and security of the website.
              Optional categories remain under your control.
            </p>
          </div>
        </div>

        <section className="cookie-preference-card">
          <div className="cookie-preference-header">
            <div>
              <h2>Manage cookie preferences</h2>
              <p>
                Choose which optional categories you want to allow.
              </p>
            </div>

            <SlidersHorizontal size={23} />
          </div>

          <div className="cookie-category-list">
            {cookieCategories.map((category) => {
              const Icon = category.icon;

              return (
                <div className="cookie-category" key={category.id}>
                  <div className="cookie-category-icon">
                    <Icon size={21} />
                  </div>

                  <div className="cookie-category-content">
                    <div className="cookie-category-title">
                      <h3>{category.title}</h3>

                      {category.required && (
                        <span className="cookie-required-badge">
                          Always active
                        </span>
                      )}
                    </div>

                    <p>{category.description}</p>
                  </div>

                  <label className="cookie-toggle">
                    <input
                      type="checkbox"
                      checked={Boolean(preferences[category.id])}
                      disabled={category.required}
                      onChange={(event) =>
                        updatePreference(
                          category.id,
                          event.target.checked
                        )
                      }
                    />
                    <span className="cookie-toggle-slider" />
                  </label>
                </div>
              );
            })}
          </div>

          <div className="cookie-settings-actions">
            <button
              className="cookie-button cookie-button-secondary"
              onClick={rejectOptional}
            >
              Reject Optional
            </button>

            <button
              className="cookie-button cookie-button-secondary"
              onClick={acceptAll}
            >
              Accept All
            </button>

            <button
              className="cookie-button cookie-button-primary"
              onClick={savePreferences}
            >
              Save My Preferences
            </button>
          </div>

          {savedMessage && (
            <div className="cookie-saved-message">
              <CheckCircle2 size={18} />
              Your preferences have been saved successfully.
            </div>
          )}
        </section>

        <section className="cookie-settings-info">
          <h2>About your preferences</h2>

          <p>
            Your choices are stored in this browser using local storage.
            Clearing your browser data may reset these preferences.
          </p>

          <p>
            Saving a preference records your selection. It does not
            activate analytics or other third-party tracking tools
            unless those technologies are separately implemented.
          </p>

          <p>
            For more information, read our{" "}
            <a href="/cookies">Cookie Policy</a> and{" "}
            <a href="/privacy">Privacy Policy</a>.
          </p>
        </section>
      </main>

      <footer className="policy-footer">
        <p>
          © {new Date().getFullYear()} DispatchIQ. All rights reserved.
        </p>
        <a href="/">Back to DispatchIQ</a>
      </footer>
    </div>
  );
}
