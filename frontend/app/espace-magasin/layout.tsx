import { titled } from "@/lib/titled";

export const generateMetadata = titled("shop.title");

export default function Layout({ children }: { children: React.ReactNode }) {
  return children;
}
