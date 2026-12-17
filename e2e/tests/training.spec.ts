import { join } from 'node:path';
import { existsSync, statSync } from 'node:fs';
import { test, expect } from '../fixtures/test';
import { ClassificationPage } from '../pages/ClassificationPage';
import { checkPredictions } from '../helpers/predictions';

for (const [model, format] of [['dt','csv'],['nb','csv'],['rf','csv'],['lr','csv'],['dt','xlsx'],['dt','xls']]) {
  test(`TRN01 train and reload ${model} with ${format}`, async ({page, dir}) => {
    const training = new ClassificationPage(page, 'train');
    await training.open();
    await expect(training.selector).toHaveValue('rf');
    await expect(training.selector.locator('option')).toHaveText([
      'Naive Bayes','Decision Tree','Random Forest','Logistic Regression',
    ]);
    await training.submit(join(dir, 'train_qa.' + format), model);
    const file = model + '_qa.joblib';
    await expect(training.success).toContainText(file);
    expect(statSync(join(dir, 'models', file)).size).toBeGreaterThan(0);
    await checkPredictions(training, join(dir, 'train_qa.csv'), 'train_pred_' + model + '_qa.csv');
    const testing = new ClassificationPage(page, 'test');
    await testing.open();
    await testing.submit(join(dir, 'test_qa.csv'), file);
    await checkPredictions(testing, join(dir, 'test_qa.csv'), 'test_pred_' + model + '_qa.csv');
  });
}

for (const [file, error] of [
  ['missing.csv', /region/], ['unlabeled.csv', /final_result/], ['invalid.csv', /tidak dikenal/],
  ['single.csv', /at least 2 classes/],
] as const) {
  test(`TRN02 reject ${file} before saving a model`, async ({page,dir}) => {
    const training = new ClassificationPage(page, 'train');
    await training.open();
    await training.submit(join(dir,file), 'lr');
    await training.reject(error);
    await page.goto('/test');
    await expect(page.locator('option')).toHaveCount(12);
  });
}

test('TRN03 reject a fully nonnumeric column before saving a model', async ({page,dir}) => {
  const training = new ClassificationPage(page, 'train');
  await training.open();
  await training.submit(join(dir,'bad_numeric.csv'), 'dt');
  await expect(training.error.or(training.success)).toHaveCount(1);
  expect.soft(await training.error.allTextContents()).toEqual([expect.stringMatching(/total_clicks|numerik|numeric/)]);
  expect.soft(await training.success.count()).toBe(0);
  expect(existsSync(join(dir, 'models/dt_numeric.joblib')), 'model saved from invalid data').toBe(false);
});

test('TRN04 impute missing categorical values', async ({page,dir}) => {
  const training = new ClassificationPage(page, 'train');
  await training.open();
  await training.submit(join(dir,'empty_region.csv'), 'dt');
  await checkPredictions(training, join(dir,'empty_region.csv'), 'train_pred_dt_region.csv');
});
