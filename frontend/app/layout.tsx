import "./globals.css";

export const metadata = {
  title: "ThesisFlow AI",
  description: "SEC 공시 근거로 답하는 리서치 채팅 (데모 모드는 네트워크 없이)",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}
