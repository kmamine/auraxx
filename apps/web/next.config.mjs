import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

/** @type {import('next').NextConfig} */
const nextConfig = {
  // Without this, Next.js walks up looking for a workspace root and finds
  // an unrelated package-lock.json in the user's home directory (outside
  // this repo entirely) and infers the wrong root — pin it explicitly.
  outputFileTracingRoot: path.resolve(__dirname, "../.."),
};

export default nextConfig;
