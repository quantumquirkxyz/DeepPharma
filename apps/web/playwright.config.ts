import { defineConfig, devices } from "@playwright/test";

const testPort = process.env.WEB_TEST_PORT ?? "3100";
const useCompose = process.env.PLAYWRIGHT_USE_COMPOSE === "1";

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
  ...(useCompose
    ? {}
    : {
        webServer: {
          command: `rm -rf .next/standalone/apps/web/.next/static && mkdir -p .next/standalone/apps/web/.next/static && cp -R .next/static/. .next/standalone/apps/web/.next/static/ && PORT=${testPort} node .next/standalone/apps/web/server.js`,
          url: `http://127.0.0.1:${testPort}`,
          reuseExistingServer: false,
        },
      }),
});
