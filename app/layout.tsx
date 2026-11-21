import type { Metadata } from "next";
import "@fontsource-variable/dm-sans/wght.css";
import "@fontsource-variable/manrope/wght.css";
import "./styles.css";
import "@/features/entrance/entrance.css";

export const metadata: Metadata = {
  title: "VetTutor — clinical consultation prototype",
  description: "A clickable prototype for veterinary clinical reasoning practice.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
