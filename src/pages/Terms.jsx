
import React from "react";
import {
  ShieldCheck,
  FileText,
  Users,
  Building2,
  Truck,
  BrainCircuit,
  Lock,
  Globe,
  AlertTriangle,
  Mail,
  ArrowLeft
} from "lucide-react";

import "../App.css";

const termsSections = [
  {
    title: "1. Introduction and Acceptance of Terms",
    paragraphs: [
      "Welcome to DispatchIQ. These Terms of Service govern access to and use of the DispatchIQ platform, website and associated features.",
      "By accessing or using DispatchIQ, you acknowledge that you have read and understood these Terms. If you are accessing the platform on behalf of a company or organisation, you confirm that you are authorised to act on its behalf.",
      "If you do not agree with these Terms, you should not access or use the platform."
    ]
  },
  {
    title: "2. About DispatchIQ",
    paragraphs: [
      "DispatchIQ is a logistics and dispatch management platform being developed to help delivery businesses organise and monitor their operational activities.",
      "The intended platform may include shipment management, order tracking, employee management, delivery coordination, operational analytics, reporting and AI-assisted planning features.",
      "The availability of individual features depends on the version and configuration of the platform."
    ]
  },
  {
    title: "3. Eligibility and User Accounts",
    paragraphs: [
      "Users must provide accurate and complete information when creating an account.",
      "Users are responsible for maintaining the confidentiality of their login credentials and for activities carried out through their accounts.",
      "Users should notify the relevant company administrator or platform operator if they suspect unauthorised access, account compromise or suspicious activity.",
      "Account creation, email verification and administrator approval requirements may apply depending on the platform configuration."
    ]
  },
  {
    title: "4. Company Registration and Organisation Accounts",
    paragraphs: [
      "DispatchIQ is intended to support multiple logistics companies through separate organisational accounts.",
      "A company may be required to provide its business details and complete an approval process before using the production platform.",
      "Company administrators are responsible for managing their organisation's employees, access permissions and operational information.",
      "Each organisation must use its own authorised registration credentials and must not attempt to access another organisation's account or information without permission."
    ]
  },
  {
    title: "5. User Roles and Responsibilities",
    paragraphs: [
      "Access to DispatchIQ features is intended to depend on the user's assigned role and permissions.",
      "Different roles may include platform administrators, company administrators, operations directors, managers, support agents, employees and other authorised users.",
      "Users must only access information and perform actions that fall within their authorised responsibilities.",
      "Company administrators are responsible for reviewing employee access and ensuring that permissions remain appropriate."
    ]
  },
  {
    title: "6. Acceptable Use Policy",
    paragraphs: [
      "Users agree to use DispatchIQ lawfully and responsibly.",
      "Users must not:"
    ],
    bullets: [
      "Attempt to access accounts, systems or information without authorisation.",
      "Share login credentials or misuse another person's account.",
      "Upload malicious software, harmful code or unauthorised content.",
      "Interfere with platform availability, security or normal operation.",
      "Use the platform to commit fraud or violate applicable laws.",
      "Copy, reverse engineer, modify or redistribute platform components without permission, except where permitted by law.",
      "Attempt to bypass role restrictions, company boundaries or security controls."
    ]
  },
  {
    title: "7. Orders, Shipments and Delivery Information",
    paragraphs: [
      "DispatchIQ is intended to help organisations manage order, shipment and delivery-related information.",
      "Companies using the platform remain responsible for the accuracy and completeness of the information they enter, including delivery addresses, contact details, order information and shipment status.",
      "DispatchIQ may provide tools to organise, monitor and analyse delivery operations. The platform does not itself guarantee that a shipment will be collected, transported or delivered within a particular period.",
      "Actual delivery services remain subject to the agreements, processes and responsibilities of the relevant logistics company and delivery partners."
    ]
  },
  {
    title: "8. AI-Assisted Features and Predictions",
    paragraphs: [
      "Certain versions of DispatchIQ may include AI-assisted tools for operational analysis, dispatch planning, delivery predictions and recommendations.",
      "These features may use available operational data to generate estimates, suggestions or analytical outputs.",
      "AI-generated outputs are informational and should not be treated as guaranteed outcomes or substitutes for appropriate human judgement.",
      "Users and organisations remain responsible for reviewing recommendations and making operational decisions.",
      "Prediction accuracy may vary depending on data quality, availability, model performance and changing real-world conditions."
    ]
  },
  {
    title: "9. Data Ownership and Intellectual Property",
    paragraphs: [
      "Companies retain responsibility for the business information and operational records they provide to DispatchIQ, subject to applicable agreements and laws.",
      "The DispatchIQ name, branding, design, software, documentation and associated platform components are intended to remain the intellectual property of their respective owners.",
      "Users are granted only the limited access and usage rights necessary to use the platform for its intended purposes.",
      "Users must not reproduce, distribute or commercially exploit DispatchIQ intellectual property without appropriate authorisation."
    ]
  },
  {
    title: "10. Privacy and Data Protection",
    paragraphs: [
      "The handling of personal and business information through DispatchIQ is described in the Privacy Policy.",
      "Companies using the platform are responsible for ensuring that the information they submit is collected and processed lawfully.",
      "Users should not upload information that they are not authorised to provide.",
      "The production platform must implement appropriate security, access control, data protection and retention measures before being used to process real personal or confidential business information."
    ]
  },
  {
    title: "11. Service Availability and Maintenance",
    paragraphs: [
      "DispatchIQ is under development, and features, functionality and availability may change as the platform evolves.",
      "The platform may occasionally be unavailable due to maintenance, updates, technical issues, infrastructure problems or circumstances outside the operator's reasonable control.",
      "No uninterrupted or error-free availability is guaranteed under these demonstration Terms.",
      "Any production service availability commitments will be governed by the applicable commercial agreement, if one is provided."
    ]
  },
  {
    title: "12. Third-Party Services and Integrations",
    paragraphs: [
      "DispatchIQ may support integrations with external services such as mapping providers, communication tools, hosting services and other business applications.",
      "Third-party services may have separate terms, conditions and privacy policies.",
      "DispatchIQ is not responsible for the independent operation or availability of third-party services.",
      "Use of an external service may require acceptance of that provider's own terms."
    ]
  },
  {
    title: "13. Fees, Subscriptions and Payments",
    paragraphs: [
      "The current demonstration version of DispatchIQ does not establish any subscription, payment or pricing commitment.",
      "If commercial subscription plans, paid features or other charges are introduced, their applicable prices, billing periods, payment methods and cancellation conditions will be communicated separately.",
      "Any commercial payment obligations will be governed by the applicable subscription agreement or order form."
    ]
  },
  {
    title: "14. Suspension and Account Termination",
    paragraphs: [
      "Access to a DispatchIQ account may be suspended or terminated where necessary to protect platform security, enforce these Terms or comply with applicable laws.",
      "Examples may include suspected unauthorised access, fraudulent activity, misuse of the platform or violation of company access policies.",
      "Company administrators may also manage employee access within their organisation, subject to applicable agreements and legal requirements.",
      "Where reasonably possible, users or organisations will be informed of significant account restrictions."
    ]
  },
  {
    title: "15. Disclaimers and Limitation of Liability",
    paragraphs: [
      "The current DispatchIQ demonstration is provided for evaluation and demonstration purposes. It is not a production logistics service and should not be relied upon for real delivery operations.",
      "To the extent permitted by applicable law, the demonstration is provided on an as-available basis without guarantees that all features will operate without errors or interruptions.",
      "DispatchIQ does not guarantee delivery outcomes, AI prediction accuracy, uninterrupted availability or the suitability of demonstration outputs for commercial decisions.",
      "Any limitations of liability applicable to a future commercial service must be clearly specified in the relevant production agreement and must comply with applicable law."
    ]
  },
  {
    title: "16. Indemnification",
    paragraphs: [
      "Users and organisations are responsible for their own use of DispatchIQ and for ensuring that the information they submit is accurate and authorised.",
      "Any indemnification obligations applicable to a future commercial deployment will be specified in the relevant agreement.",
      "Nothing in these Terms excludes rights or obligations that cannot lawfully be excluded under applicable law."
    ]
  },
  {
    title: "17. Changes to These Terms",
    paragraphs: [
      "DispatchIQ may update these Terms as the platform develops, new features are introduced or legal requirements change.",
      "The updated version will be published on this page with a revised update date.",
      "Users and organisations should review the Terms periodically to remain informed about the conditions governing platform use."
    ]
  },
  {
    title: "18. Governing Law and Dispute Resolution",
    paragraphs: [
      "The governing law and dispute resolution arrangements for a commercial DispatchIQ service will be specified in the applicable agreement.",
      "Any such arrangements must comply with the laws applicable to the parties and the relevant service.",
      "Until a production agreement is established, these demonstration Terms should not be treated as a substitute for a negotiated commercial contract."
    ]
  },
  {
    title: "19. Contact Information",
    paragraphs: [
      "For questions about these Terms or the DispatchIQ platform, users should contact the organisation operating the relevant DispatchIQ deployment.",
      "Official business contact details and support channels should be published before the production service is launched."
    ]
  }
];

function Terms() {
  const [activeSection, setActiveSection] = React.useState(0);

  const navigate = (path) => {
    window.history.pushState({}, "", path);
    window.dispatchEvent(new PopStateEvent("popstate"));
    window.scrollTo(0, 0);
  };

  const scrollToSection = (index) => {
    const section = document.getElementById(`terms-section-${index}`);

    if (section) {
      section.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    }
  };

  return (
    <div className="dispatch-policy-page terms-page">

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

        {/* INTRODUCTION */}
        <section className="policy-intro">
          <div className="policy-eyebrow">
            LEGAL &amp; TRANSPARENCY
          </div>

          <h1>Terms of Service</h1>

          <p>
            Please read these Terms carefully before accessing or
            using DispatchIQ. They explain the conditions governing
            the use of our logistics and dispatch management platform.
          </p>

          <span className="policy-updated">
            Last updated: November 1, 2026
          </span>
        </section>

        {/* DEMO NOTICE */}
        <div className="policy-notice">
          <ShieldCheck size={22} />

          <p>
            <strong>Important demonstration notice:</strong> DispatchIQ is
            currently a demonstration application using dummy or sample
            data. These Terms describe intended platform usage and do
            not establish a commercial service, subscription or delivery
            guarantee. Production services will require applicable
            commercial agreements and implemented security controls.
          </p>
        </div>

        <div className="policy-layout">

          {/* LEFT CONTENTS NAVIGATION */}
          <aside className="policy-sidebar">
            <div className="policy-sidebar-inner">

              <h2>On this page</h2>

              <nav aria-label="Terms of Service sections">
                {termsSections.map((section, index) => (
                  <button
                    key={index}
                    type="button"
                    className={`policy-nav-link ${
                      activeSection === index ? "active" : ""
                    }`}
                    onClick={() => {
                      setActiveSection(index);
                      scrollToSection(index);
                    }}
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
                <FileText size={19} />
                <p>
                  Clear terms help build trust and responsible
                  use of the platform.
                </p>
              </div>

            </div>
          </aside>

          {/* RIGHT TERMS CONTENT */}
          <div className="policy-content">

            {termsSections.map((section, index) => (
              <section
                className="policy-section"
                id={`terms-section-${index}`}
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

            {/* CONTACT SECTION */}
            <section className="policy-contact">
              <Mail size={23} />

              <div>
                <h2>Questions about these Terms?</h2>

                <p>
                  For questions about these Terms of Service, contact
                  the organisation operating your DispatchIQ deployment.
                  Official contact details should be made available
                  when the production service is launched.
                </p>
              </div>
            </section>

          </div>
        </div>

      </main>

      {/* FOOTER */}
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

export default Terms;
