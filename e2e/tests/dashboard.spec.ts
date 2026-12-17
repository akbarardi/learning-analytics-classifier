import { join } from 'node:path';
import { readFileSync } from 'node:fs';
import { test, expect, root } from '../fixtures/test';
import { DashboardPage } from '../pages/DashboardPage';
import { rows } from '../helpers/predictions';

const names: Record<string, string> = {
  dt: 'Decision Tree', rf: 'Random Forest', lr: 'Logistic Regression', nb: 'Naive Bayes',
};

test('DASH01 compare all metrics and best badge with the experiment', async ({page}) => {
  const home = new DashboardPage(page);
  await home.open();
  const data = rows(join(root, 'results/comparison.csv'));
  expect(data).toHaveLength(12);
  await expect(home.rows).toHaveCount(data.length);
  const maximum = Math.max(...data.map(r => Number(r.test_accuracy)));
  await expect(page.getByText('Terbaik', {exact:true})).toHaveCount(1);
  for (const row of data) {
    const model = names[row.model];
    const result = home.rows.filter({hasText: model}).filter({hasText: row.rasio});
    await expect(result.locator('td')).toHaveText([
      row.rasio, model + (Number(row.test_accuracy) === maximum ? ' Terbaik' : ''),
      ...['test_accuracy','train_accuracy','test_precision','test_recall'].map(k => Number(row[k]).toFixed(4)),
    ]);
  }
  await expect(page.getByText(/Target: Lulus/)).toContainText('Tidak Lulus (Fail + Withdrawn)');
});

test('DASH02 load the original chart and open it in a new tab', async ({page}) => {
  const home = new DashboardPage(page);
  const response = page.waitForResponse(r => r.url().endsWith('/results/comparison.png'));
  await home.open();
  expect((await response).ok()).toBe(true);
  expect((await (await response).body()).equals(readFileSync(join(root, 'results/comparison.png')))).toBe(true);
  const [popup] = await Promise.all([page.waitForEvent('popup'), home.chart.click()]);
  await expect(popup).toHaveURL(/comparison\.png$/);
  await expect.poll(() => popup.locator('img').evaluate((img: HTMLImageElement) => img.naturalWidth)).toBeGreaterThan(0);
});

for (const width of [1280, 390]) {
  test(`DASH03 navigate all pages at width ${width}`, async ({page}) => {
    await page.setViewportSize({width, height: 800});
    const home = new DashboardPage(page);
    await home.open();
    for (const name of ['Training','Testing','Beranda'] as const) {
      await home.navigate(name);
      await expect(page.getByRole('heading',{level:1})).toHaveText(name === 'Beranda' ? 'Perbandingan Model' : name);
      await expect(page.locator('nav a.active')).toHaveText(name);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    }
  });
}
