const DEMO_EMAIL = "demo@example.com";
const DEMO_PASSWORD = "Demo123!";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function authenticateDemo(email, password, config) {
  const normalizedEmail = email.trim().toLowerCase();

  if (!normalizedEmail || !password.trim()) {
    return {
      success: false,
      message: "Email and password are required.",
    };
  }

  if (!EMAIL_PATTERN.test(normalizedEmail)) {
    return {
      success: false,
      message: "Please enter a valid email address.",
    };
  }

  if (normalizedEmail !== DEMO_EMAIL) {
    return {
      success: false,
      message: "Invalid email or password.",
    };
  }

  if (
    !config.relaxedPasswordCheck &&
    password !== DEMO_PASSWORD
  ) {
    return {
      success: false,
      message: "Invalid email or password.",
    };
  }

  return {
    success: true,
    email: normalizedEmail,
    message: "Login successful!",
  };
}
