import { titled } from "@/lib/titled";

export const generateMetadata = titled("nav.login");

export default function Layout({ children }: { children: React.ReactNode }) {
  return children;
}
