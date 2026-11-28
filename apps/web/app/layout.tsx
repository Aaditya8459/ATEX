import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ATEX | Trading Operations & Intelligence",
  description: "Unified trading operations and intelligence workspace."
};

const themeBootstrap = `try { var t = localStorage.getItem('atex-theme'); document.documentElement.dataset.theme = (t === 'golden-black' || t === 'golden-cream') ? t : 'golden-cream'; } catch (e) { document.documentElement.dataset.theme = 'golden-cream'; }`;

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en" data-theme="golden-cream"><head><script dangerouslySetInnerHTML={{ __html: themeBootstrap }} /></head><body>{children}</body></html>;
}
