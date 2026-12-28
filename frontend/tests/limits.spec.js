import { test, expect } from '@playwright/test'

test('oversize file stays local and a stalled upload can be retried', async ({page}) => {
  await page.goto('./')
  const input = page.locator('input[type=file]').first()
  const status = page.locator('.photo-status')
  let sent = 0
  let release
  const wait = new Promise(resolve => { release = resolve })
  await page.route('**/api/recognize', async route => {
    sent++
    await wait
    await route.fulfill({ json: {candidates: [...'CDEHKLLNORST']} })
  })
  await input.evaluate(el => {
    const data = new DataTransfer()
    data.items.add(new File([new Uint8Array(20000001)], 'too-big.jpg', {type:'image/jpeg'}))
    el.files = data.files
    el.dispatchEvent(new Event('change',{bubbles:true}))
  })
  await expect(status).toContainText('20 MB')
  expect(sent).toBe(0)
  await page.clock.install()
  const file = {name:'offline.png',mimeType:'image/png',buffer:Buffer.from('sample')}
  await input.setInputFiles(file)
  await expect.poll(() => sent).toBe(1)
  await page.clock.fastForward(76000)
  await expect(status).toContainText('too long')
  release()
  await input.setInputFiles(file)
  await expect(status).toContainText('Check every letter')
  expect(sent).toBe(2)
  expect(await page.evaluate(() => [localStorage.length,sessionStorage.length,document.cookie]))
    .toEqual([0,0,''])
})
