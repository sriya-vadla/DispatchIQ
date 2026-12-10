import { fireEvent, render, screen, waitFor } from "@testing-library/react";

import CompanyRegistration from "./CompanyRegistration";
import VerifyCompanyEmail from "./VerifyCompanyEmail";
import { registerCompany, verifyCompanyEmail } from "../services/onboardingService";


jest.mock("../services/onboardingService", () => ({
  registerCompany: jest.fn(),
  verifyCompanyEmail: jest.fn(),
}));


test("submits a company registration", async () => {
  registerCompany.mockResolvedValue({
    registration_code: "ACME-2026",
    message: "Registration received.",
  });
  render(<CompanyRegistration />);

  const fields = {
    company_name: "Acme Logistics",
    registration_code: "ACME-2026",
    business_email: "company@dispatchiq.dev",
    first_name: "Ava",
    last_name: "Admin",
    admin_email: "ava@dispatchiq.dev",
    password: "SafePassword123!",
  };

  Object.entries(fields).forEach(([name, value]) => {
    fireEvent.change(screen.getByLabelText(new RegExp(name.replace("_", " "), "i")), {
      target: { value },
    });
  });
  fireEvent.click(screen.getByRole("button", { name: /register company/i }));

  await waitFor(() => expect(registerCompany).toHaveBeenCalledWith(fields));
  expect(await screen.findByText(/registration received/i)).toBeInTheDocument();
});


test("verifies the token supplied in the email link", async () => {
  window.history.pushState({}, "", "/verify-company-email?token=valid-token-for-test-12345");
  verifyCompanyEmail.mockResolvedValue({ message: "Company email verified." });
  render(<VerifyCompanyEmail />);

  fireEvent.click(screen.getByRole("button", { name: /verify company email/i }));

  await waitFor(() => expect(verifyCompanyEmail).toHaveBeenCalledWith("valid-token-for-test-12345"));
  expect(await screen.findByText(/email verified/i)).toBeInTheDocument();
});
