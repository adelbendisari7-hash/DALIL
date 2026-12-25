import { titled } from "@/lib/titled";

export const generateMetadata = titled("mechanic.title");

export default function Layout({ children }: { children: React.ReactNode }) {
  return children;
}
