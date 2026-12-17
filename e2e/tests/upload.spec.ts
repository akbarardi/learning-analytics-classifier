import { test, expect } from '../fixtures/test';
import { ClassificationPage } from '../pages/ClassificationPage';

for (const phase of ['train','test'] as const) {
  test(`UP01 require a file on ${phase}`, async ({page}) => {
    const form = new ClassificationPage(page, phase);
    await form.open();
    await form.button.click();
    expect(await form.file.evaluate((input: HTMLInputElement) => input.validity.valueMissing)).toBe(true);
    await expect(form.success).toHaveCount(0);
  });
  for (const file of ['wrong.txt','empty.csv','broken.xlsx']) {
    test(`UP02 reject ${file} on ${phase}`, async ({page}) => {
      const form = new ClassificationPage(page, phase);
      await form.open();
      await form.submit({name:file, mimeType:'application/octet-stream', buffer:Buffer.from(file === 'empty.csv' ? '' : 'wrong')},
        phase === 'train' ? 'dt' : 'dt_90.joblib');
      await form.reject(file === 'wrong.txt' ? /tidak didukung/ : /tidak bisa dibaca/);
    });
  }
}

for (const phase of ['train','test'] as const) {
  test(`UP03 disable the ${phase} button during submission`, async ({ page, dir }) => {
    const form = new ClassificationPage(page, phase);
    await form.open();
    // Capture the brief state before the real navigation replaces the DOM.
    await form.button.evaluate(button => {
      const observer = new MutationObserver(() => {
        if (button.hasAttribute('disabled')) sessionStorage.setItem('busy', button.textContent!.trim());
      });
      observer.observe(button, {attributes:true, childList:true, subtree:true});
    });
    await form.submit(dir + '/' + phase + '_qa.csv', phase === 'train' ? 'dt' : 'dt_90.joblib');
    await expect(form.success).toBeVisible();
    expect(await page.evaluate(() => sessionStorage.getItem('busy'))).toContain(
      phase === 'train' ? 'Sedang melatih' : 'Sedang menguji');
    await expect(form.button).toBeEnabled();
  });
}
