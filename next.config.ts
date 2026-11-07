import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  distDir: process.env.VETSIM_NEXT_DIST_DIR || ".next",
  async rewrites() {
    return [{ source: "/api/:path*", destination: `http://127.0.0.1:${process.env.VETSIM_API_PORT ?? "8000"}/api/:path*` }];
  },
};

export default nextConfig;
