import { expect, test } from "@playwright/test";

test("home and navigation pages render safety and core links", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Agentic AI Stock Market Researcher (India)")).toBeVisible();
  await expect(page.getByText("Live Trading: Disabled")).toBeVisible();
  await page.getByRole("link", { name: "Market Scanner" }).click();
  await expect(page).toHaveURL(/\/scanner/);
});
