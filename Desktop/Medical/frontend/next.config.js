/** @type {import('next').NextConfig} */
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const nextConfig = {
  reactStrictMode: true,
  // Evita que Turbopack infiera la raíz del workspace (hay lockfiles en el directorio superior).
  turbopack: { root: __dirname },
};

export default nextConfig;

