/**
 * src/App.jsx
 */
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Toaster } from "react-hot-toast";
import Navbar from "./components/Layout/Navbar";
import HomePage from "./pages/Home";
import AdminPage from "./pages/Admin";
import ErrorBoundary from "./components/ErrorBoundary";
export default function App() {
  return (
    <BrowserRouter>
      <ErrorBoundary>
        <div className="relative min-h-screen noise">
          <Navbar />
          <main>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/admin" element={<AdminPage />} />
            </Routes>
          </main>
          <Toaster
            position="bottom-right"
            toastOptions={{
              style: {
                background: "#1C1E26",
                color: "#E8EDF5",
                border: "1px solid rgba(255,255,255,0.1)",
                fontFamily: "'Outfit', sans-serif",
                fontSize: "14px",
                borderRadius: "12px",
              },
              success: { iconTheme: { primary: "#6EE7B7", secondary: "#0A0B0F" } },
              error:   { iconTheme: { primary: "#FCA5A1", secondary: "#0A0B0F" } },
              duration: 4000,
            }}
          />
        </div>
      </ErrorBoundary>
    </BrowserRouter>
  );
}