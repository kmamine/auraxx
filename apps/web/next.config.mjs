import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

/** @type {import('next').NextConfig} */
const nextConfig = {
  // Without this, Next.js walks up looking for a workspace root and finds
  // an unrelated package-lock.json in the user's home directory (outside
  // this repo entirely) and infers the wrong root — pin it explicitly.
  outputFileTracingRoot: path.resolve(__dirname, "../.."),

  // Baseline security headers (security audit). No CSP here deliberately:
  // this app self-hosts fonts and runs GSAP/Lenis/MDX client-side, so a
  // correct CSP needs real testing against all of that rather than a
  // guessed policy shipped alongside everything else in this pass.
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          // Clickjacking: this app is never meant to be framed by another
          // site (it handles photo upload + auth).
          { key: "X-Frame-Options", value: "DENY" },
          // Stops the browser from MIME-sniffing a response into an
          // executable type (e.g. an uploaded-looking file served as
          // "text/plain" being interpreted as HTML/JS).
          { key: "X-Content-Type-Options", value: "nosniff" },
          // Don't leak the full referring URL (which can carry a
          // session/analysis-session id in the path) to third-party
          // origins when a link on this site is followed.
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          // No reason for this app to use the camera/mic/geolocation APIs
          // itself, and nothing here should grant them to an embed.
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
        ],
      },
    ];
  },
};

export default nextConfig;
