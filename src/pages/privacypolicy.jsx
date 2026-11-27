
import React from "react";
import {
  ShieldCheck,
  Mail,
  ArrowLeft
} from "lucide-react";

import "../App.css";

const sections = [
  {
    title: "1. About This Privacy Policy",
    paragraphs: [
      "At DispatchIQ, we understand that logistics involves more than moving goods from one place to another. It also involves handling information about businesses, employees, delivery partners and customers. We take the privacy of that information seriously.",
      "This Privacy Policy explains what information may be handled through DispatchIQ, why it is needed, how it may be shared and what choices individuals may have.",
      "DispatchIQ is currently being developed and demonstrated using sample data. This policy also explains how information is intended to be handled when the platform is prepared for real-world use."
    ]
  },
  {
    title: "2. Information We Collect",
    paragraphs: [
      "Depending on the features being used, a production version of DispatchIQ may handle the following types of information:"
    ],
    bullets: [
      "Account information: Names, email addresses, phone numbers and account details.",
      "Business information: Company names, contact details, business profiles and operational settings.",
      "Logistics information: Order numbers, shipment details, pickup and delivery addresses, shipment status and delivery history.",
      "Customer information: Contact details and information needed to arrange and complete deliveries.",
      "Employee and courier information: Names, contact details, work assignments, delivery records and relevant platform activity.",
      "Technical information: Browser and device details, application logs, access times and information needed to maintain the platform."
    ]
  },
  {
    title: "3. How We Use Information",
    paragraphs: [
      "The information handled through DispatchIQ helps logistics businesses coordinate their operations and provide reliable delivery services. Depending on the features being used, information may be used for the following purposes:"
    ],
    bullets: [
      "Account management: To create user accounts, manage access and maintain company profiles.",
      "Order management: To organise orders, shipments, pickups and delivery schedules.",
      "Delivery coordination: To assign deliveries to couriers and help employees monitor their progress.",
      "Customer communication: To provide shipment updates and respond to delivery-related questions.",
      "Business insights: To prepare reports and understand delivery performance and operational trends.",
      "AI-assisted planning: To support dispatch planning, demand analysis and delivery predictions where these features are enabled.",
      "Platform improvement: To identify issues, improve application performance and develop new features.",
      "Security: To protect accounts, investigate suspicious activity and help prevent unauthorised access."
    ]
  },
  {
    title: "4. Account Access and Company Data",
    paragraphs: [
      "DispatchIQ is being developed to support multiple logistics companies through a single platform. Each company will have its own organisational account, allowing its administrators and employees to manage their logistics activities in one place.",
      "Access to information will depend on the user's role and responsibilities. For example:"
    ],
    bullets: [
      "Company administrators: Manage their organisation's account, users and operational information.",
      "Employees: Access the orders, shipments and business information needed for their assigned responsibilities.",
      "Couriers: View their assigned deliveries and update relevant delivery information.",
      "Customers: View shipment details and delivery updates relating to their own orders."
    ],
    paragraphsAfter: [
      "Each company's business information must remain separate from that of other companies. Users should not be able to access another organisation's records unless explicitly authorised.",
      "These access restrictions and company-level data separation must be implemented and tested in the production backend before real customer or business information is processed."
    ]
  },
  {
    title: "5. How Information May Be Shared",
    paragraphs: [
      "Logistics often requires coordination between companies, employees, couriers and customers. For that reason, some information may need to be shared with the people involved in completing a particular service.",
      "For example, a courier may need a delivery address to complete an assigned delivery, while a customer may need shipment details to follow its progress.",
      "Information may also be processed by hosting providers or other technology services when they are integrated into a production deployment. Such providers should only receive information needed to perform their services.",
      "We do not intend to sell personal information. Information may also be disclosed when required by applicable law or a valid legal request."
    ]
  },
  {
    title: "6. Keeping Information Secure",
    paragraphs: [
      "We recognise that delivery addresses, contact details, employee records and business information must be handled carefully.",
      "The production version of DispatchIQ is intended to use appropriate security measures, such as protected account credentials, encrypted connections, role-based permissions, restricted database access and secure backups.",
      "These measures must be implemented, reviewed and tested before real-world deployment. No online platform can promise that information will be completely secure in every circumstance."
    ]
  },
  {
    title: "7. How Long Information Is Kept",
    paragraphs: [
      "Information should only be kept for as long as it is needed to provide the service, maintain business records, resolve disputes, meet legal obligations or protect the platform.",
      "The retention period may differ depending on the type of information and the requirements of the logistics company using DispatchIQ.",
      "When information is no longer required, it should be securely deleted or anonymised, subject to applicable legal and record-keeping requirements."
    ]
  },
  {
    title: "8. Your Privacy Choices and Rights",
    paragraphs: [
      "Your privacy rights depend on the laws that apply to you and the organisation responsible for handling your information.",
      "Where applicable, you may be able to request access to your personal information, ask for incorrect details to be corrected, request deletion or raise a concern about how your information is being used.",
      "If your information is managed by a logistics company using DispatchIQ, you may need to contact that company to make a request. Requests can also be directed to the contact provided by the organisation operating the platform."
    ]
  },
  {
    title: "9. Third-Party Services and External Links",
    paragraphs: [
      "A production version of DispatchIQ may connect with external services for hosting, communication, analytics, maps or other operational needs.",
      "When such integrations are used, the relevant information may be handled according to the privacy practices of those providers. We will aim to use services that provide appropriate privacy and security safeguards.",
      "If DispatchIQ links to an external website or service, that service has its own privacy policy. We encourage you to review it before sharing information."
    ]
  },
  {
    title: "10. Children's Privacy",
    paragraphs: [
      "DispatchIQ is designed for business logistics operations and is not intended for use by children.",
      "The platform is not designed to knowingly collect personal information directly from children. If such information is identified in a production environment, the responsible organisation should take appropriate steps to address it."
    ]
  },
  {
    title: "11. Demo and Real-World Use",
    paragraphs: [
      "The current DispatchIQ application is a demonstration and uses dummy or sample data. It is intended to show how the platform may work; it is not yet a production service for handling real customer, employee or courier information.",
      "Before real-world use, the platform must have its authentication, company-level data separation, access permissions, security controls, backups and data-management processes implemented and tested.",
      "Please do not enter real personal, customer or confidential business information into the current demonstration unless the environment has been specifically prepared and approved for that purpose."
    ]
  },
  {
    title: "12. Changes to This Policy",
    paragraphs: [
      "As DispatchIQ develops, the way the platform works and the information it handles may change. We may therefore update this Privacy Policy from time to time.",
      "When an updated version is published, the date at the top of this page will be changed. We encourage users and organisations to review the policy periodically."
    ]
  }
];

function PrivacyPolicy() {
  const [activeSection, setActiveSection] = React.useState(0);

  const navigate = (path) => {
    window.history.pushState({}, "", path);
    window.dispatchEvent(new PopStateEvent("popstate"));
    window.scrollTo(0, 0);
  };

  const scrollToSection = (index) => {
    const section = document.getElementById(`policy-section-${index}`);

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

          <h1>Privacy Policy</h1>

          <p>
            Your information matters to us. Learn how DispatchIQ is designed
            to handle information across logistics companies, employees,
            couriers and customers.
          </p>

          <span className="policy-updated">
            Last updated: October 31, 2026
          </span>
        </section>

        <div className="policy-notice">
          <ShieldCheck size={22} />

          <p>
            <strong>About the current version:</strong> DispatchIQ is currently
            a demonstration application that uses dummy or sample data.
            The production capabilities described in this policy are planned
            and must be implemented and tested before real personal information
            is processed.
          </p>
        </div>

        <div className="policy-layout">

          {/* LEFT CONTENTS NAVIGATION */}
          <aside className="policy-sidebar">
            <div className="policy-sidebar-inner">

              <h2>On this page</h2>

              <nav aria-label="Privacy Policy sections">
                {sections.map((section, index) => (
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
                <ShieldCheck size={19} />
                <p>
                  We believe privacy information should be clear,
                  accessible and easy to understand.
                </p>
              </div>

            </div>
          </aside>

          {/* RIGHT POLICY CONTENT */}
          <div className="policy-content">

            {sections.map((section, index) => (
              <section
                className="policy-section"
                id={`policy-section-${index}`}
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

                {section.paragraphsAfter?.map((paragraph, paragraphIndex) => (
                  <p key={`after-${paragraphIndex}`}>
                    {paragraph}
                  </p>
                ))}

              </section>
            ))}

            <section className="policy-contact">
              <Mail size={23} />

              <div>
                <h2>Questions about your privacy?</h2>

                <p>
                  If you have a question or request about personal information
                  handled through a DispatchIQ deployment, contact the
                  logistics company or organisation operating that deployment.
                  Its privacy contact details should be provided when the
                  production service is launched.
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

export default PrivacyPolicy;
