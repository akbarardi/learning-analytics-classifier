import { Page, expect } from '@playwright/test';

export class ClassificationPage {
  constructor(readonly page: Page, readonly phase: 'train' | 'test') {}
  get file() { return this.page.getByLabel('File data'); }
  get selector() { return this.page.getByLabel(this.phase === 'train' ? 'Algoritma' : 'Model', {exact:true}); }
  get button() { return this.page.getByRole('button', { name: this.phase === 'train' ? 'Latih' : 'Uji' }); }
  get download() { return this.page.getByRole('link', { name: 'Unduh CSV prediksi' }); }
  get matrix() { return this.page.getByRole('img', { name: /Confusion matrix/ }); }
  get error() { return this.page.locator('.alert-danger'); }
  get success() { return this.page.locator('.alert-success'); }
  async open() { await this.page.goto('/' + this.phase); }
  async submit(file: string | { name: string; mimeType: string; buffer: Buffer }, model: string) {
    await this.file.setInputFiles(file);
    await this.selector.selectOption(model);
    await Promise.all([
      this.page.waitForResponse(r => r.request().method() === 'POST' && new URL(r.url()).pathname === '/' + this.phase),
      this.button.click(),
    ]);
    await this.page.waitForLoadState('domcontentloaded');
  }
  async reject(message: RegExp) {
    await expect(this.error).toContainText(message);
    await expect(this.success).toHaveCount(0);
    await expect(this.download).toHaveCount(0);
  }
}
