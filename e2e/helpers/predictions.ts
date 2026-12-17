import { expect } from '@playwright/test';
import { parse } from 'csv-parse/sync';
import { readFileSync } from 'node:fs';
import { ClassificationPage } from '../pages/ClassificationPage';

type Row = Record<string, string>;
export function rows(path: string): Row[] {
  return parse(readFileSync(path), {columns: true, skip_empty_lines: true});
}

export async function checkPredictions(form: ClassificationPage, source: string, output: string) {
  const expected = rows(source);
  await expect(form.success).toContainText(expected.length.toLocaleString('en-US'));
  const [download] = await Promise.all([form.page.waitForEvent('download'), form.download.click()]);
  expect(download.suggestedFilename()).toBe(output);
  const actual = rows(await download.path());
  expect(actual).toHaveLength(expected.length);
  expect(Object.keys(actual[0])).toEqual([...Object.keys(expected[0]), 'prediksi']);
  const predictions = actual.map(r => r.prediksi);
  expect(predictions.every(p => ['Lulus','Tidak Lulus'].includes(p))).toBe(true);
  // Excel can represent integer-valued floats without a trailing .0.
  const mismatched = actual.findIndex((row, i) => Object.keys(expected[i]).some(k =>
    row[k] !== expected[i][k] && !(row[k] && expected[i][k] && Number(row[k]) === Number(expected[i][k]))));
  expect(mismatched, 'first altered input row').toBe(-1);
  await expect(form.page.locator('tbody tr td:first-child')).toHaveText(predictions.slice(0, 100));
  const metrics = form.page.locator('.metric-value');
  if (!('final_result' in expected[0])) {
    await expect(metrics).toHaveCount(0);
    await expect(form.matrix).toHaveCount(0);
    await expect(form.page.locator('.alert-info')).toContainText('tidak punya kolom');
    return;
  }
  let positives = 0, predicted = 0, tp = 0, correct = 0;
  expected.forEach((r,i) => {
    const label = ['Pass','Distinction'].includes(r.final_result);
    const yes = predictions[i] === 'Lulus';
    positives += +label; predicted += +yes; tp += +(label && yes); correct += +(label === yes);
  });
  const values = [correct / expected.length, tp / (predicted || 1), tp / (positives || 1)];
  await expect(metrics).toHaveCount(3);
  (await metrics.allTextContents()).forEach((s,i) => {
    expect(s).toMatch(/^0\.\d{4}$|^1\.0000$/);
    expect(Math.abs(Number(s)-values[i])).toBeLessThanOrEqual(0.0000500001);
  });
  await expect(form.matrix).toBeVisible();
  await expect.poll(() => form.matrix.evaluate((img: HTMLImageElement) => img.naturalWidth)).toBeGreaterThan(0);
}
