
import React from "react";
import {
  ShieldCheck,
  Mail,
  ArrowLeft
} from "lucide-react";

import "../App.css";

const cookieSections = [
  {
    title: "1. What Are Cookies?",
    paragraphs: [
      "Cookies are small text files that websites can store on your device when you visit them. They help websites remember certain information about your visit and make it easier to use the services they provide.",
      "Similar technologies, such as browser storage and local storage, can also be used to remember information between visits. This Cookie Policy explains how these technologies may be used by DispatchIQ."
    ]
  },
  {
    title: "2. How DispatchIQ Uses Cookies",
    paragraphs: [
      "DispatchIQ is designed to provide logistics businesses with a convenient platform for managing orders, shipments, deliveries and operational information.",
      "Depending on the features enabled in a particular deployment, cookies or similar technologies may be used to maintain user sessions, remember preferences, improve platform functionality and understand how the application is used.",
      "The current demonstration uses browser-based local storage for certain demo authentication and application data. Local storage is not the same as a cookie. The exact cookies used by a production deployment will depend on its implementation and integrations."
    ]
  },
  {
    title: "3. Types of Cookies",
    paragraphs: [
      "A production version of DispatchIQ may use different categories of cookies depending on the services and features enabled."
    ],
    bullets: [
      "Strictly necessary cookies: Help essential website features work, such as maintaining secure sessions and supporting account access.",
      "Preference cookies: Remember choices such as language, display settings and other user preferences.",
      "Analytics cookies: Help understand how visitors use the platform, which pages are visited and where improvements may be needed.",
      "Functional cookies: Support additional features and improve the overall user experience.",
      "Third-party cookies: May be set by external services integrated into a production deployment, subject to their own privacy practices."
    ]
  },
  {
    title: "4. Essential Cookies and Account Access",
    paragraphs: [
      "Some technologies are necessary for a website or application to function properly. In a production version of DispatchIQ, these may include technologies used to maintain login sessions, protect accounts and remember authentication status.",
      "These technologies help authorised users access the parts of the platform they are permitted to use.",
      "The current demonstration uses local storage for demo authentication. Production authentication and session management will need to be implemented using appropriate security measures."
    ]
  },
  {
    title: "5. Preference and Functional Cookies",
    paragraphs: [
      "Preference technologies help a website remember choices you have made so that you do not need to set them again every time you visit.",
      "Depending on the features available, DispatchIQ may use these technologies to remember display preferences, language choices or other application settings.",
      "These preferences are intended to make the platform easier and more consistent to use."
    ]
  },
  {
    title: "6. Analytics and Performance Cookies",
    paragraphs: [
      "Analytics technologies can help us understand how people interact with DispatchIQ. They may provide information about page visits, navigation patterns, application performance and errors.",
      "This information can help identify problems, improve the user experience and make the platform more reliable.",
      "Analytics tools are not assumed to be active in the current demonstration. Their use in a production deployment will depend on the services integrated and the applicable consent requirements."
    ]
  },
  {
    title: "7. Third-Party Cookies",
    paragraphs: [
      "Some features of a production DispatchIQ deployment may rely on external services, such as mapping tools, communication services, hosting providers or analytics platforms.",
      "Those services may use their own cookies or similar technologies when integrated into the application.",
      "Third-party providers have their own privacy and cookie policies. We encourage users to review those policies before interacting with external services."
    ]
  },
  {
    title: "8. Managing Your Cookie Preferences",
    paragraphs: [
      "Where required by applicable law, users will be given appropriate choices about non-essential cookies before those cookies are placed on their devices.",
      "Depending on the deployment, users may be able to accept or reject non-essential cookies, change their preferences or withdraw consent later.",
      "Strictly necessary technologies may still be used where they are required for the service to operate and are permitted by applicable law."
    ]
  },
  {
    title: "9. Managing Cookies Through Your Browser",
    paragraphs: [
      "Most web browsers allow users to view, block or delete cookies through their settings.",
      "You can usually find these options in your browser's privacy or security settings. The available controls depend on the browser you use.",
      "Blocking certain cookies may affect how some websites function. In particular, disabling essential technologies may prevent some features from working as expected."
    ]
  },
  {
    title: "10. How Long Cookies Are Stored",
    paragraphs: [
      "Some cookies are temporary and are removed when you close your browser. These are commonly known as session cookies.",
      "Other cookies remain on your device for a defined period or until you delete them. These are commonly known as persistent cookies.",
      "The storage period depends on the purpose of the technology and the configuration used by the production service."
    ]
  },
  {
    title: "11. Updates to This Cookie Policy",
    paragraphs: [
      "As DispatchIQ develops and introduces new features or integrations, the technologies used by the platform may change.",
      "We may update this Cookie Policy to reflect those changes. When an updated version is published, the date at the top of this page will be revised.",
      "We encourage users to review this page periodically."
    ]
  },
  {
    title: "12. Contact Us",
    paragraphs: [
      "If you have questions about cookies or similar technologies used by a DispatchIQ deployment, please contact the logistics company or organisation operating that deployment.",
      "The relevant privacy or support contact details should be provided when the production service is launched."
    ]
  }
];

function CookiePolicy() {
  const navigate = (path) => {
    window.history.pushState({}, "", path);
    window.dispatchEvent(new PopStateEvent("popstate"));
    window.scrollTo(0, 0);
  };

  const scrollToSection = (index) => {
    const section = document.getElementById(`cookie-section-${index}`);

    if (section) {
      section.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    }
  };

  return (
    <div className="dispatch-policy-page">

      {/* HEADER */}
      <header className="policy-header">
        <div className="policy-header-inner">

          <button
            type="button"
            className="policy-back-button"
            onClick={() => navigate("/")}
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

      <main className="policy-main">

        <section className="policy-intro">
          <div className="policy-eyebrow">
            LEGAL &amp; TRANSPARENCY
          </div>

          <h1>Cookie Policy</h1>

          <p>
            Learn how DispatchIQ uses cookies and similar technologies
            to support website functionality, remember preferences
            and improve the platform experience.
          </p>

          <span className="policy-updated">
            Last updated: October 31, 2026
          </span>
        </section>

        <div className="policy-notice">
          <ShieldCheck size={22} />

          <p>
            <strong>About the current version:</strong> DispatchIQ is currently
            a demonstration application. It uses browser-based local storage
            for certain demo features. This is different from cookies.
            The cookies used in a future production deployment will depend
            on the technologies and services actually implemented.
          </p>
        </div>

        <div className="policy-layout">

          {/* LEFT CONTENTS NAVIGATION */}
          <aside className="policy-sidebar">
            <div className="policy-sidebar-inner">

              <h2>On this page</h2>

              <nav aria-label="Cookie Policy sections">
                {cookieSections.map((section, index) => (
                  <button
                    key={index}
                    type="button"
                    className="policy-nav-link"
                    onClick={() => scrollToSection(index)}
                  >
                    <span className="policy-nav-number">
                      {String(index + 1).padStart(2, "0")}
                    </span>

                    <span>
                      {section.title.replace(/^\d+\.\s*/, "")}
                    </span>
                  </button>
                ))}
              </nav>

              <div className="policy-sidebar-note">
                <ShieldCheck size={19} />
                <p>
                  Your choices and preferences matter to us.
                </p>
              </div>

            </div>
          </aside>

          {/* RIGHT POLICY CONTENT */}
          <div className="policy-content">

            {cookieSections.map((section, index) => (
              <section
                className="policy-section"
                id={`cookie-section-${index}`}
                key={index}
              >

                <div className="policy-section-heading">
                  <span className="policy-section-number">
                    {String(index + 1).padStart(2, "0")}
                  </span>

                  <h2>
                    {section.title.replace(/^\d+\.\s*/, "")}
                  </h2>
                </div>

                {section.paragraphs?.map((paragraph, paragraphIndex) => (
                  <p key={paragraphIndex}>
                    {paragraph}
                  </p>
                ))}

                {section.bullets && (
                  <ul>
                    {section.bullets.map((item, itemIndex) => (
                      <li key={itemIndex}>{item}</li>
                    ))}
                  </ul>
                )}

              </section>
            ))}

            <section className="policy-contact">
              <Mail size={23} />

              <div>
                <h2>Questions about cookies?</h2>

                <p>
                  Contact the organisation operating your DispatchIQ
                  deployment for questions about cookies, preferences
                  or similar technologies.
                </p>
              </div>
            </section>

          </div>
        </div>

      </main>

      <footer className="policy-footer">
        <span>© 2026 DispatchIQ. All rights reserved.</span>

        <div className="policy-footer-links">
          <button onClick={() => navigate("/")}>
            Return to DispatchIQ
          </button>
        </div>
      </footer>

    </div>
  );
}

export default CookiePolicy;
