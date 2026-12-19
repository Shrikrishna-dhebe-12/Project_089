const { test, expect } = require("@playwright/test");

const jobs = [
  {
    id: 1,
    title: "Python Backend Developer",
    company: "Acme",
    location: "Pune",
    url: "https://example.com/jobs/1",
    match_score: 9,
    match_reason: "Strong Python and FastAPI match",
  },
  {
    id: 2,
    title: "Frontend Developer",
    company: "Bright Apps",
    location: "Remote",
    url: "https://example.com/jobs/2",
    match_score: 6,
    match_reason: "Some matching skills",
  },
];

test.beforeEach(async ({ page }) => {
  await page.route("**/api/v1/jobs", (route) =>
    route.fulfill({ json: jobs })
  );

  await page.route("**/api/v1/stats", (route) =>
    route.fulfill({
      json: {
        total_jobs: 2,
        strong_matches: 1,
        jobs_today: 2,
      },
    })
  );

  await page.route("**/api/v1/webhook/trigger-scan", (route) =>
    route.fulfill({ status: 200, json: { status: "started" } })
  );

  await page.goto("/");
});

test("shows jobs and dashboard statistics", async ({ page }) => {
  await expect(
    page.getByRole("heading", { name: "Recommended jobs" })
  ).toBeVisible();

  await expect(page.getByText("Python Backend Developer")).toBeVisible();
  await expect(page.getByText("Frontend Developer")).toBeVisible();
  await expect(page.locator("#total-jobs")).toHaveText("2");
  await expect(page.locator("#strong-matches")).toHaveText("1");
});

test("filters jobs by title or company", async ({ page }) => {
  await page.getByRole("searchbox", { name: "Search jobs" }).fill("Acme");

  await expect(page.getByText("Python Backend Developer")).toBeVisible();
  await expect(page.getByText("Frontend Developer")).toHaveCount(0);
});

test("starts a scan when Run scan is clicked", async ({ page }) => {
  const scanRequest = page.waitForRequest(
    (request) =>
      request.method() === "POST" &&
      request.url().includes("/api/v1/webhook/trigger-scan")
  );

  await page.getByRole("button", { name: "Run scan" }).click();
  await scanRequest;

  await expect(page.getByRole("status")).toContainText("Scan started");
});