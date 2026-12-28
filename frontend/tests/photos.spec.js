import { test, expect } from '@playwright/test'

const file = {name:'sample.heic', mimeType:'image/heic', buffer:Buffer.from('offline fixture')}
const picker = page => page.locator('input[type=file]').first()
const solve = page => page.getByRole('button',{name:'Solve',exact:true})
const roll = 'CDEHKLLNORST'
const route = '**/api/recognize'
const status = page => page.locator('.photo-status')
const tile = (page,i) => page.getByRole('textbox',{name:'Letter '+i,exact:true})

test.beforeEach(async ({page}) => {
  await page.goto('./')
  await expect(page.getByRole('button',{name:'Choose photo'})).toBeVisible()
})

test('partial, retake, explicit solve and reset', async ({page}) => {
  await page.setViewportSize({width:390,height:850})
  let reads = 0
  let solves = 0
  page.on('request', req => { if(req.url().endsWith('/api/solve')) solves++ })
  await page.route(route, async r => {
    reads++
    expect(r.request().postDataBuffer()).toEqual(file.buffer)
    const candidates = [...roll]
    if(reads === 1) candidates[6] = null
    await r.fulfill({json:{candidates,warnings:[]}})
  })
  const camera = page.locator('input[capture=environment]')
  const chooser = page.waitForEvent('filechooser')
  await page.getByRole('button',{name:'Take photo'}).click()
  await (await chooser).setFiles(file)
  await expect(status(page)).toContainText('missing')
  await expect(camera).toHaveValue('')
  await expect(tile(page,7)).toBeFocused()
  await expect(solve(page)).toBeDisabled()
  await tile(page,7).fill('l')
  await expect(solve(page)).toBeEnabled()
  await expect(page.getByRole('button',{name:'Retake'})).toBeVisible()
  await picker(page).setInputFiles(file)
  await expect(status(page)).toContainText('Check every')
  await expect(picker(page)).toHaveValue('')
  await picker(page).setInputFiles(file)
  await expect.poll(() => reads).toBe(3)
  await expect(solve(page)).toBeEnabled()
  expect(solves).toBe(0)
  await solve(page).click()
  await expect(page.locator('.grid span')).toHaveCount(12)
  expect(solves).toBe(1)
  await page.getByRole('button',{name:'Reset'}).click()
  await expect(tile(page,1)).toHaveValue('')
  await expect(status(page)).toBeEmpty()
})

for(const width of [320, 1200]) test('keep all candidates at '+width, async ({page}) => {
  await page.setViewportSize({width,height:900})
  await page.screenshot({path:'test-results/start'+width+'.png',fullPage:true})
  let candidates = [...roll.slice(0,11)]
  await page.route(route,r => r.fulfill({json:{candidates,warnings:[]}}))
  await picker(page).setInputFiles(file)
  await expect(tile(page,12)).toHaveValue('')
  await expect(status(page)).toContainText('missing')
  await tile(page,12).fill('T')
  await expect(solve(page)).toBeEnabled()
  candidates = ['P',...roll]
  await picker(page).setInputFiles(file)
  await expect(tile(page,13)).toHaveValue('T')
  await expect(solve(page)).toBeDisabled()
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  await page.screenshot({path:'test-results/extra'+width+'.png',fullPage:true})
  await page.getByRole('button',{name:'Remove tile 1',exact:true}).click()
  await expect(tile(page,1)).toHaveValue('C')
  await expect(solve(page)).toBeEnabled()
  candidates = []
  await picker(page).setInputFiles(file)
  await expect(status(page)).toContainText('Could not read')
  await expect(tile(page,1)).toHaveValue('C')
  await expect(solve(page)).toBeEnabled()
})

test('cancel, edit and reset ignore late reads', async ({page}) => {
  let release
  const gate = new Promise(resolve => { release = resolve })
  await page.route(route,async r => {
    await gate
    await r.fulfill({json:{candidates:[...roll]}})
  })
  await tile(page,1).fill('M')
  await picker(page).setInputFiles([])
  await expect(tile(page,1)).toHaveValue('M')
  for(const action of ['Use manual entry','edit','Reset']) {
    await picker(page).setInputFiles(file)
    await expect(status(page)).toContainText('Reading')
    await expect(solve(page)).toBeDisabled()
    await expect(page.getByRole('button',{name:'Choose photo'})).toBeDisabled()
    if(action === 'edit') await tile(page,1).fill('N')
    else await page.getByRole('button',{name:action}).click()
    await expect(status(page)).toBeEmpty()
    await expect(tile(page,1)).toHaveValue(action === 'edit'?'N':action === 'Reset'?'':'M')
  }
  release()
  await tile(page,1).fill('Z')
  await expect(tile(page,2)).toBeFocused()
  await expect(tile(page,1)).toHaveValue('Z')
})

test('unavailable API, budget and read failures preserve manual roll', async ({page}) => {
  await tile(page,1).focus()
  await page.keyboard.type(roll)
  await picker(page).setInputFiles(file)
  await expect(status(page)).toContainText('unavailable')
  for(const [code,text] of [['budget','paused'],['limited','Try again in 30'],['deadline','too long'],
      ['unreadable','open'],['format','HEIC'],['size','20 MB'],['pixels','50 megapixels']]) {
    await page.route(route,r => r.fulfill({status:code==='limited'?429:503,
      headers:code==='limited'?{'Retry-After':'30'}:{},json:{error:{code}}}),{times:1})
    await picker(page).setInputFiles(file)
    await expect(status(page)).toContainText(text)
    await expect(solve(page)).toBeEnabled()
  }
  await solve(page).click()
  await expect(page.locator('.grid span')).toHaveCount(12)
})
