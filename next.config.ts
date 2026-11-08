import type { NextConfig } from "next";

const apiOrigin = new URL(
  process.env.VETSIM_API_ORIGIN ?? "http://127.0.0.1:" + (process.env.VETSIM_API_PORT ?? "8000"),
);
if (!["http:", "https:"].includes(apiOrigin.protocol) || apiOrigin.username || apiOrigin.password ||
    apiOrigin.pathname !== "/" || apiOrigin.search || apiOrigin.hash) {
  throw new Error("VETSIM_API_ORIGIN must be an HTTP(S) origin without credentials, paths or query parameters.");
}

const nextConfig: NextConfig = {
  distDir: process.env.VETSIM_NEXT_DIST_DIR || ".next",
  async rewrites() {
    return [{ source: "/api/:path*", destination: apiOrigin.origin + "/api/:path*" }];
  },
};

export default nextConfig;
