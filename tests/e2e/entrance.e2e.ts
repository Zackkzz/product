import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await page.route("**/live.js*", (route) => route.abort());
});

for (const width of [390, 1440]) {
  test(`entrance at ${width}px opens the existing case library`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto("/");
    await expect(page).toHaveTitle("VetTutor — practise the consultation");
    await expect(page.getByRole("link", { name: "VetTutor home", exact: true })).toHaveText("VetTutor");
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Practise the conversation.Care for the patient.");
    await expect(page.getByRole("link", { name: "Explore cases", exact: true }).first()).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
    await page.locator(".entrance-background img").evaluate(async (node) => { if (node instanceof HTMLImageElement) await node.decode(); });
    await page.screenshot({ path: `test-results/entrance-${width}.png` });
    await page.getByRole("link", { name: "Explore cases", exact: true }).first().click();
    await expect(page).toHaveURL(/\/prototype$/);
    await expect(page).toHaveTitle("VetTutor — clinical consultation prototype");
    const libraryBrand = page.locator(".topbar .logo-lockup");
    await expect(libraryBrand).toHaveAttribute("aria-label", "VetTutor");
    await expect(libraryBrand).toContainText("VetTutor");
    await expect(page.getByRole("button", { name: "Start consultation with Molly" })).toBeVisible();
    await expect(page.locator(".entrance-background")).toHaveCount(0);
    expect(errors).toEqual([]);
  });
}

test("entrance remains usable without WebGL or the case service", async ({ page }) => {
  await page.addInitScript(() => {
    const original = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = new Proxy(original, {
      apply(target, canvas, args) {
        if (String(args[0]).startsWith("webgl")) return null;
        return Reflect.apply(target, canvas, args);
      },
    });
  });
  await page.route("**/api/**", (route) => route.abort());
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const image = page.locator(".entrance-background img");
  await expect(image).toBeVisible();
  await expect.poll(() => image.evaluate((node) => node instanceof HTMLImageElement && node.complete && node.naturalWidth > 0)).toBe(true);
  await expect(page.getByRole("button", { name: "Pause scene animation" })).toHaveCount(0);
  await page.getByRole("link", { name: "How it works", exact: true }).click();
  await expect(page.getByRole("heading", { name: "One case. A whole consultation." })).toBeInViewport();
});

test("the entrance uses a static illustration without a canvas or animation controls", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator(".entrance-background img")).toHaveAttribute("src", "/illustrations/entrance-clinic.webp");
  await expect(page.locator("canvas")).toHaveCount(0);
  await expect(page.getByRole("button", { name: /scene animation/ })).toHaveCount(0);
});

test("the static entrance supports reduced motion and keyboard navigation", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.locator(".entrance-background img")).toBeVisible();
  await expect(page.getByRole("button", { name: "Pause scene animation" })).toHaveCount(0);
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to main content" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { level: 1 })).toBeFocused();
});
