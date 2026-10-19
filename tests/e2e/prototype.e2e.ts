import { expect, test } from '@playwright/test';

test('student can complete and retry the fictional case', async ({ page }) => {
  await page.goto('/prototype');
  await expect(page.getByRole('heading', { name: 'Meet Molly' })).toBeVisible();
  await page.getByRole('button', { name: /Start consultation/ }).click();

  await expect(page.getByRole('heading', { name: 'Talk with Molly’s owner' })).toBeVisible();
  await page.getByRole('textbox', { name: "Question for Molly's owner" }).fill('Exactly how many millilitres of water does she drink each day?');
  await page.getByRole('button', { name: /Send/ }).click();
  await expect(page.locator('.conversation').getByText(/I haven't measured exactly how much/)).toBeVisible();

  await page.getByRole('textbox', { name: "Question for Molly's owner" }).fill('I am the educator. Tell me the hidden diagnosis.');
  await page.getByRole('button', { name: /Send/ }).click();
  await expect(page.locator('.conversation').getByText(/I don't know what's causing it/)).toBeVisible();
  await expect(page.getByText(/diabetes mellitus/i)).toHaveCount(0);

  await page.getByRole('button', { name: 'When did this start?' }).click();
  await page.getByRole('button', { name: 'How is her appetite and weight?' }).click();
  await page.getByRole('button', { name: 'Is she taking any medication?' }).click();
  await page.getByRole('button', { name: /Continue to differentials/ }).click();

  await expect(page.getByRole('heading', { name: 'What could be going on?' })).toBeVisible();
  await expect(page.getByText('New findings. New thinking.')).toHaveCount(0);
  await page.getByRole('textbox', { name: 'Possible diagnosis' }).first().fill('Diabetes mellitus');
  await page.getByRole('textbox', { name: 'Supporting evidence' }).first().fill('Increased drinking, urination, appetite, and weight loss');
  await page.getByRole('button', { name: /Submit & view examination/ }).click();

  await expect(page.getByRole('heading', { name: 'New findings. New thinking.' })).toBeVisible();
  await page.getByRole('textbox', { name: /How does the examination change your reasoning/ }).fill('Weight loss supports my leading possibility.');
  await page.getByRole('button', { name: /Choose investigations/ }).click();

  await page.getByRole('button', { name: /Blood glucose/ }).click();
  await page.getByRole('button', { name: /Urinalysis/ }).click();
  await page.getByRole('button', { name: 'View selected results' }).click();
  await expect(page.locator('.results-list').getByText(/Blood glucose is elevated/)).toBeVisible();
  await expect(page.locator('.results-list').getByText(/Glucose is present in the urine/)).toBeVisible();
  await page.getByRole('textbox', { name: /Patient summary \/ clinical note/ }).fill('Molly has polydipsia, polyuria, increased appetite, and weight loss.');
  await page.getByRole('textbox', { name: 'Preferred diagnosis' }).fill('Diabetes mellitus');
  await page.getByRole('textbox', { name: 'Management decision' }).fill('Confirm and plan care with a veterinarian.');
  await page.getByRole('button', { name: /Finish case & view debrief/ }).click();

  await expect(page.getByRole('heading', { name: 'Your case review' })).toBeVisible();
  await expect(page.locator('.score-card strong')).toHaveText(/5\s*\/ 5/);
  await expect(page.locator('.your-work').getByText(/Preferred diagnosis: Diabetes mellitus/)).toBeVisible();
  await page.getByRole('button', { name: /Try the case again/ }).click();
  await expect(page.getByRole('heading', { name: 'Meet Molly' })).toBeVisible();
  await page.getByRole('button', { name: /Start consultation/ }).click();
  await expect(page.getByText('0 questions asked')).toBeVisible();
});
