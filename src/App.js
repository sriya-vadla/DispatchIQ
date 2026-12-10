
import { useState, useEffect } from "react";

import Dashboard from "./pages/Dashboard";
import Login from "./pages/Login";
import Landing from "./pages/Landing";
import PrivacyPolicy from "./pages/privacypolicy";
import CookiePolicy from "./pages/cookiepolicy";
import CookieSettings from "./pages/cookiesettings";
import Terms from "./pages/Terms";
import CompanyRegistration from "./pages/CompanyRegistration";
import VerifyCompanyEmail from "./pages/VerifyCompanyEmail";
import "./App.css";

// A session requires both the JWT and the user profile.
const checkAuthentication = () => {
  const token = sessionStorage.getItem("dispatchiq_access_token");
  const user = localStorage.getItem("user");

  return Boolean(token && user);
};

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(
    checkAuthentication
  );

  const [currentPath, setCurrentPath] = useState(
    window.location.pathname
  );

  // Listen for browser back and forward navigation.
  useEffect(() => {
    const handlePopState = () => {
      setCurrentPath(window.location.pathname);
      setIsAuthenticated(checkAuthentication());
    };

    window.addEventListener("popstate", handlePopState);

    return () => {
      window.removeEventListener("popstate", handlePopState);
    };
  }, []);

  // Custom navigation function.
  const navigate = (path) => {
    window.history.pushState({}, "", path);
    window.dispatchEvent(new PopStateEvent("popstate"));
  };

  // Handle successful login.
  const handleLogin = (user) => {
    const token =
      user.token ||
      sessionStorage.getItem("dispatchiq_access_token");

    if (!token) {
      console.error("Login failed: JWT token is missing.");
      return;
    }

    // Keep the JWT only in sessionStorage.
    sessionStorage.setItem("dispatchiq_access_token", token);

    // Store profile information without duplicating the JWT.
    const { token: ignoredToken, ...userProfile } = user;

    localStorage.setItem("user", JSON.stringify(userProfile));

    setIsAuthenticated(true);
    navigate("/dashboard");
  };

  // Handle logout.
  const handleLogout = () => {
    sessionStorage.removeItem("dispatchiq_access_token");
    localStorage.removeItem("user");
    localStorage.removeItem("is_authenticated");

    setIsAuthenticated(false);
    navigate("/login");
  };

  // Public landing page.
  if (currentPath === "/") {
    return <Landing />;
  }

  // Login page.
  if (currentPath === "/login") {
    if (isAuthenticated) {
      navigate("/dashboard");
      return null;
    }

    return <Login onLogin={handleLogin} />;
  }

  if (currentPath === "/register-company") {
    return <CompanyRegistration />;
  }

  if (currentPath === "/verify-company-email") {
    return <VerifyCompanyEmail />;
  }

  // Privacy Policy page.
  if (currentPath === "/privacy") {
    return <PrivacyPolicy />;
  }

  // Cookie Policy page.
  if (currentPath === "/cookies") {
    return <CookiePolicy />;
  }

  // Cookie Settings page.
  if (currentPath === "/cookie-settings") {
    return <CookieSettings />;
  }

  // Terms page.
  if (currentPath === "/terms") {
    return <Terms />;
  }

  // Dashboard requires a login session.
  if (currentPath === "/dashboard") {
    return isAuthenticated ? (
      <Dashboard onLogout={handleLogout} />
    ) : (
      <Login onLogin={handleLogin} />
    );
  }

  // Unknown route.
  return <Landing />;
}

export default App;
