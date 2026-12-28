import { test, expect } from '@playwright/test'
import path from 'node:path'

test('five external HEICs reach editable confirmation through offline decoder', async ({page}) => {
  test.setTimeout(100000)
  await page.goto('./')
  const input = page.locator('input[type=file]').first()
  for (let i=378; i<=382; ++i) {
    await page.getByRole('button',{name:'Reset'}).click()
    const response = page.waitForResponse('**/api/recognize')
    await input.setInputFiles(path.join(process.env.QLESS_SAMPLE_DIR, 'IMG_0'+i+'.HEIC'))
    if (i===380) {
      const solve = await page.request.post('./api/solve',{data:{letters:[...'CDEHKLLNORST']}})
      expect((await solve.json()).status).toBe('solved')
    }
    expect((await response).status()).toBe(200)
    await expect(page.locator('.photo-status')).toContainText('Check every')
    await expect(page.getByRole('button',{name:'Solve',exact:true})).toBeEnabled()
    await expect(input).toHaveValue('')
    await expect(page.locator('.grid')).toHaveCount(0)
  }
})
