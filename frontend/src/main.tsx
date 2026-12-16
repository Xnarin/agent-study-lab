import { createRoot } from "react-dom/client";
import { Review } from "./Review";
createRoot(document.getElementById("root")!).render(
  location.hash === "#review" ? <Review /> : <h1>Agent Study Lab</h1>,
);
