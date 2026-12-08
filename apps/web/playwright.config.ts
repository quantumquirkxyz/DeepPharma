import { defineConfig, devices } from "@playwright/test";

const testPort = process.env.WEB_TEST_PORT ?? "3100";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  reporter: process.env.CI ? [["line"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: `http://127.0.0.1:${testPort}`,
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
      `mkdir -p .next/standalone/.next/static && cp -R .next/static/. .next/standalone/.next/static/ && PORT=${testPort} node .next/standalone/server.js`,
    url: `http://127.0.0.1:${testPort}`,
    reuseExistingServer: false,
  },
});
