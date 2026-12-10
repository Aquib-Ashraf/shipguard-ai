import HomePage from "./pages/HomePage";
import DemoShop from "./demo/DemoShop";

function App() {
  const pathname = window.location.pathname.replace(
    /\/+$/,
    ""
  ) || "/";

  if (pathname === "/demo/buggy") {
    return <DemoShop key="buggy" version="buggy" />;
  }

  if (pathname === "/demo/fixed") {
    return <DemoShop key="fixed" version="fixed" />;
  }

  return <HomePage />;
}

export default App;
