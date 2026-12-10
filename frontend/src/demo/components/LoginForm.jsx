import { useState } from "react";
import { authenticateDemo } from "../utils/auth";

export default function LoginForm({
  config,
  user,
  onLogin,
  onLogout,
}) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  function handleSubmit(event) {
    event.preventDefault();

    const result = authenticateDemo(
      email,
      password,
      config
    );

    if (!result.success) {
      setError(result.message);
      return;
    }

    setError("");
    setPassword("");
    onLogin(result.email);
  }

  function handleLogout() {
    setEmail("");
    setPassword("");
    setError("");
    onLogout();
  }

  return (
    <section
      aria-labelledby="account-heading"
      className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
    >
      <h2
        id="account-heading"
        className="mb-2 text-xl font-semibold"
      >
        Your account
      </h2>

      {user ? (
        <div className="space-y-4">
          <p
            role="status"
            data-testid="login-success"
            className="rounded-lg bg-green-50 p-3 text-sm font-medium text-green-700"
          >
            Login successful!
          </p>

          <p className="break-all text-sm text-slate-600">
            Signed in as {user}
          </p>

          <button
            type="button"
            data-testid="logout-button"
            onClick={handleLogout}
            className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium hover:bg-slate-100"
          >
            Logout
          </button>
        </div>
      ) : (
        <>
          <p className="mb-5 text-sm text-slate-600">
            Sign in to your DemoShop account.
          </p>

          <form
            noValidate
            onSubmit={handleSubmit}
            className="space-y-4"
          >
            <div>
              <label
                htmlFor="demo-email"
                className="mb-1 block text-sm font-medium"
              >
                Email
              </label>

              <input
                id="demo-email"
                data-testid="email-input"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(event) => {
                  setEmail(event.target.value);
                  setError("");
                }}
                placeholder="you@example.com"
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>

            <div>
              <label
                htmlFor="demo-password"
                className="mb-1 block text-sm font-medium"
              >
                Password
              </label>

              <input
                id="demo-password"
                data-testid="password-input"
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(event) => {
                  setPassword(event.target.value);
                  setError("");
                }}
                placeholder="Enter your password"
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>

            {error && (
              <p
                role="alert"
                data-testid="login-error"
                className="rounded-lg bg-red-50 p-3 text-sm text-red-700"
              >
                {error}
              </p>
            )}

            <button
              type="submit"
              data-testid="login-button"
              className="w-full rounded-lg bg-blue-600 px-4 py-2.5 font-medium text-white hover:bg-blue-700"
            >
              Login
            </button>
          </form>
        </>
      )}
    </section>
  );
}
