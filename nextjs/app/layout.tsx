export const metadata = {
  title: "Curri ICP Engine",
  description:
    "AI-native account scoring + outreach pipeline for Curri's GTM team. Built by Michael Blasche.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body
        style={{
          margin: 0,
          fontFamily:
            "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
          background: "#0a0a0a",
          color: "#e5e7eb",
          minHeight: "100vh",
        }}
      >
        {children}
      </body>
    </html>
  );
}
