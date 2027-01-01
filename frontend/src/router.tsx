import { Navigate, Route, Routes } from "react-router-dom";
import type { Session } from "./api/client";
import Login from "./pages/auth/Login";
import UploadPage from "./pages/operator/UploadPage";

export default function Router({
  session,
  change,
}: {
  session: Session | null;
  change: (s: Session | null) => void;
}) {
  if (!session) return <Login enter={change} />;
  const page = <UploadPage session={session} logout={() => change(null)} />;
  return (
    <Routes>
      <Route path="/" element={page} />
      <Route path="/images/:id" element={page} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
