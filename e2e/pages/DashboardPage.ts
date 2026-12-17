import { Page } from '@playwright/test';

export class DashboardPage {
  constructor(readonly page: Page) {}
  get rows() { return this.page.locator('tbody tr'); }
  get chart() { return this.page.getByRole('img', { name: /Bar chart/ }); }
  async open() { await this.page.goto('/'); }
  async navigate(name: 'Beranda' | 'Training' | 'Testing') {
    const menu = this.page.getByRole('button', { name: 'Buka menu' });
    if (await menu.isVisible() && await menu.getAttribute('aria-expanded') === 'false') await menu.click();
    await this.page.getByRole('link', { name, exact: true }).click();
  }
}
