import { test, expect } from "@playwright/test";

test.describe("Crash Analysis App", () => {
  test("renders the page title and insight flow", async ({ page }) => {
    await page.goto("/");
    await expect(page.locator("h1")).toHaveText("Monroe County Crash Analysis");
    await expect(page.getByText("Insight Flow")).toBeVisible();
  });

  test("shows all four analysis steps", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("heading", { name: "Data Overview" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Temporal Patterns" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Crash Hotspots" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Infrastructure Recommendations" })).toBeVisible();
  });

  test("opens and closes the chatbot", async ({ page }) => {
    await page.goto("/");
    const toggle = page.getByLabel("Toggle chat");
    await toggle.click();
    await expect(page.getByText("Crash Data Assistant")).toBeVisible();
    await toggle.click();
    await expect(page.getByText("Crash Data Assistant")).not.toBeVisible();
  });

  test("summary analysis calls the API and shows a result", async ({ page }) => {
    // Mock the API response
    await page.route("**/api/analyze/summary", (route) =>
      route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          analysis: "There were 7,000 crashes in Monroe County between 2003 and 2015.",
        }),
      })
    );

    await page.goto("/");
    await page.getByRole("heading", { name: "Data Overview" }).locator("..").locator("..").getByRole("button", { name: "Run Analysis" }).click();
    await expect(page.getByText("There were 7,000 crashes")).toBeVisible({
      timeout: 5000,
    });
  });

  test("chatbot sends a message and displays the reply", async ({ page }) => {
    await page.route("**/api/chat", (route) =>
      route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          reply: "The top factor is failure to yield right of way.",
          session_id: "test-session",
        }),
      })
    );

    await page.goto("/");
    await page.getByLabel("Toggle chat").click();
    await page.getByPlaceholder("Ask about crash data…").fill("What is the top factor?");
    await page.getByRole("button", { name: "Send" }).click();
    await expect(
      page.getByText("The top factor is failure to yield right of way.")
    ).toBeVisible({ timeout: 5000 });
  });
});
