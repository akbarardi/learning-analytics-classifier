import { join } from 'node:path';
import { test, expect, root } from '../fixtures/test';
import { ClassificationPage } from '../pages/ClassificationPage';
import { checkPredictions } from '../helpers/predictions';

for (const file of ['test_qa.csv','test_qa.xlsx','test_qa.xls','unlabeled.csv','new_region.csv','one.csv']) {
  test(`TST01 predict and export ${file}`, async ({page,dir}) => {
    const form = new ClassificationPage(page, 'test');
    await form.open();
    const models = ['dt','lr','nb','rf'].flatMap(m => [75,80,90].map(n => m + '_' + n + '.joblib'));
    await expect(form.selector.locator('option')).toHaveText(models);
    await form.submit(join(dir,file), 'dt_90.joblib');
    await checkPredictions(form, join(dir,file.replace(/\.xlsx?$/,'.csv')), 'test_pred_dt_90.csv');
  });
}

test('TST02 reproduce the published decision tree on all held-out rows', async ({page}) => {
  const form = new ClassificationPage(page, 'test');
  await form.open();
  const file = join(root,'splits/test_10.csv');
  await form.submit(file, 'dt_90.joblib');
  await checkPredictions(form, file, 'test_pred_dt_90.csv');
  await expect(page.locator('.metric-value')).toHaveText(['0.9242','0.9017','0.9422']);
});

test('TST03 reject missing features', async ({page,dir}) => {
  const form = new ClassificationPage(page, 'test');
  await form.open();
  await form.submit(join(dir,'missing.csv'), 'dt_90.joblib');
  await form.reject(/region/);
});

test('TST04 reject invalid labels and preserve the last valid export', async ({page,dir,request}) => {
  const form = new ClassificationPage(page, 'test');
  await form.open();
  await form.submit(join(dir,'test_qa.csv'), 'dt_90.joblib');
  await expect(form.success).toBeVisible();
  const href = (await form.download.getAttribute('href'))!;
  const before = await (await request.get(href)).body();
  await form.submit(join(dir,'invalid.csv'), 'dt_90.joblib');
  await expect(form.error).toContainText('tidak dikenal');
  expect.soft(await form.success.count(), 'no contradictory success').toBe(0);
  expect.soft(await page.locator('.alert-info').count(), 'no missing-column message').toBe(0);
  expect.soft(await form.download.count(), 'no invalid download').toBe(0);
  const after = await (await request.get(href)).body();
  expect(after.equals(before), `export bytes before=${before.length}, after=${after.length}`).toBe(true);
});

test('TST05 keep valid exports distinct across browser sessions', async ({page,dir,browser,baseURL}) => {
  const first = new ClassificationPage(page, 'test');
  await first.open();
  await first.submit(join(dir,'test_qa.csv'), 'dt_90.joblib');
  await expect(first.success).toBeVisible();
  const other = await browser.newPage({baseURL});
  try {
    const second = new ClassificationPage(other, 'test');
    await second.open();
    await second.submit(join(dir,'one.csv'), 'dt_90.joblib');
    await expect(second.success).toBeVisible();
    await checkPredictions(first, join(dir,'test_qa.csv'), 'test_pred_dt_90.csv');
  } finally { await other.close(); }
});
