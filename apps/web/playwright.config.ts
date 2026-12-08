import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  reporter: process.env.CI ? [["line"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: "http://127.0.0.1:3000",
    trace: "retain-on-failure",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: {
    command:
      "mkdir -p .next/standalone/.next/static && cp -R .next/static/. .next/standalone/.next/static/ && node .next/standalone/server.js",
    url: "http://127.0.0.1:3000",
    reuseExistingServer: false,
  },
});
