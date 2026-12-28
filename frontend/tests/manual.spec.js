import { test, expect } from '@playwright/test'

const roll = 'cdehkllnorst'
const route = '**/api/solve'
const tile = (page, n) => page.getByRole('textbox', { name: 'Letter ' + n, exact: true })
const solve = page => page.getByRole('button', { name: 'Solve', exact: true })
const reset = page => page.getByRole('button', { name: 'Reset' })
const paste = (page, text) => tile(page, 1).evaluate((el, value) => {
  const data = new DataTransfer()
  data.setData('text/plain', value)
  el.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true }))
}, text)

test.beforeEach(async ({ page }) => {
  await page.goto('./')
  await expect(tile(page, 1)).toBeVisible()
})

test('entry, replacement, invalid input and confirmation', async ({ page }) => {
  const requests = []
  page.on('request', req => requests.push(req.url()))
  await tile(page, 1).focus()
  await page.keyboard.type(roll.slice(0, 11))
  await expect(solve(page)).toBeDisabled()
  await page.keyboard.type('t')
  await expect(solve(page)).toBeEnabled()
  await expect(tile(page, 6)).toHaveValue('L')
  await expect(tile(page, 7)).toHaveValue('L')
  await page.keyboard.type('X')
  await expect(solve(page)).toBeDisabled()
  await expect(tile(page, 12)).toHaveValue('T')
  await tile(page,12).click()
  await page.keyboard.type('t')
  await expect(solve(page)).toBeEnabled()
  await tile(page, 2).click()
  await page.keyboard.type('b')
  await expect(tile(page, 2)).toHaveValue('B')
  await page.keyboard.press('Backspace')
  await page.keyboard.press('Backspace')
  await expect(tile(page, 2)).toHaveValue('')
  for (const bad of [roll+'x', 'ſ', 'abc!']) {
    await paste(page, bad)
    await expect(page.getByRole('alert')).toBeVisible()
    await expect(solve(page)).toBeDisabled()
    await expect(tile(page, 2)).toHaveValue('')
  }
  await tile(page, 2).fill('AA')
  await expect(page.getByRole('alert')).toBeVisible()
  await paste(page, roll)
  await expect(solve(page)).toBeEnabled()
  expect(requests).toHaveLength(0)
})

test('real solve, network, privacy, reload, exhaustion', async ({ page, baseURL }) => {
  const requests = []
  page.on('request', r => requests.push(r.url()))
  await paste(page, roll)
  const response = page.waitForResponse(route)
  const start = Date.now()
  await page.keyboard.press('Tab')
  await expect(solve(page)).toBeFocused()
  await page.keyboard.press('Enter')
  const res = await response
  expect(res.status()).toBe(200)
  expect(res.headers()['cache-control']).toBe('no-store')
  const {board, seconds} = await res.json()
  console.log('Request ms', Date.now()-start, 'search ms', Math.round(seconds*1000))
  await expect(page.locator('.grid span')).toHaveCount(12)
  const rendered = await page.locator('.grid span').evaluateAll(nodes =>
    nodes.map(n => [Number(n.style.gridRow)-1, Number(n.style.gridColumn)-1, n.textContent]))
  expect(rendered).toEqual(board.cells)
  expect(await page.locator('li').evaluateAll(nodes => nodes.map(n => n.firstChild.textContent)))
    .toEqual(board.words.map(w => w.text))
  expect(requests).toEqual([baseURL + 'api/solve'])
  expect(await page.evaluate(() => [localStorage.length, sessionStorage.length, document.cookie])).toEqual([0,0,''])
  await page.screenshot({ path: 'test-results/desktop.png', fullPage: true })
  await page.reload()
  await expect(tile(page, 1)).toHaveValue('')
  await expect(page.locator('.grid')).toHaveCount(0)
  await paste(page, 'Z'.repeat(12))
  await solve(page).click()
  await expect(page.getByRole('status')).toContainText('No solution exists in this dictionary (ESDB')
  await tile(page, 1).fill('A')
  await expect(page.getByRole('status')).toBeEmpty()
})

test('browser deadline preserves the roll and permits retry', async ({page}) => {
  await page.clock.install()
  let release
  const gate = new Promise(resolve => { release = resolve })
  await page.route(route, async r => {
    await gate
    await r.fulfill({json:layouts.photo})
  })
  await paste(page, roll)
  await solve(page).click()
  await expect(page.getByRole('status')).toContainText('Solving')
  await page.clock.fastForward(23000)
  await expect(page.getByRole('status')).toContainText('Could not get a result')
  await expect(tile(page,12)).toHaveValue('T')
  release()
  await solve(page).click()
  await expect(page.locator('.grid')).toBeVisible()
})

const meta = { dictionary: 'fixture', seconds: 0.1 }
const word = (text,row,column,direction='across') => ({text,row,column,direction})
function fixture(lines, words) {
  const cells = lines.flatMap((line,r) => [...line].flatMap((ch,c) => ch === '.' ? [] : [[r,c,ch]]))
  return { ...meta, status: 'solved', board: { rows: lines.length, columns: lines[0].length, cells, words } }
}
const long = 'CONVERSATION'
const layouts = {
  photo: fixture(['..T..D.','SHOCKER','..L..N.','..L....'],
    [word('SHOCKER',1,0),word('TOLL',0,2,'down'),word('DEN',0,5,'down')]),
  wide: fixture([long], [word(long,0,0)]),
  tall: fixture([...long], [word(long,0,0,'down')]),
  repeat: fixture(['CAT..','A....','TABLE','....A','....S','....E'],
    [word('CAT',0,0),word('TABLE',2,0),word('CAT',0,0,'down'),word('EASE',2,4,'down')]),
}

for (const width of [320,390,1200]) test('responsive grid at ' + width, async ({page}) => {
  await page.setViewportSize({width, height: 850})
  let json
  await page.route(route, r => r.fulfill({json}))
  for (const [name, body] of Object.entries(layouts)) {
    json = body
    await reset(page).click()
    await paste(page, body.board.cells.map(cell => cell[2]).join(''))
    await solve(page).click()
    const squares = page.locator('.grid span')
    await expect(squares).toHaveCount(12)
    const stats = await squares.evaluateAll(nodes => nodes.map(n => {
      const b = n.getBoundingClientRect()
      return [b.left,b.right,b.width,b.height,parseFloat(getComputedStyle(n).fontSize)]
    }))
    for (const [left,right,w,h,font] of stats) {
      expect(left).toBeGreaterThanOrEqual(0)
      expect(right).toBeLessThanOrEqual(width)
      expect(Math.abs(w-h)).toBeLessThan(1)
      expect(font).toBeGreaterThanOrEqual(12)
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
    await expect(page.locator('li')).toHaveCount(body.board.words.length)
    if (name === 'photo') {
      await expect(page.getByText('starting at row 2, column 1')).toHaveCount(1)
      await expect(page.getByText('starting at row 1, column 3')).toHaveCount(1)
    }
    await page.screenshot({path:'test-results/'+name+width+'.png',fullPage:true})
  }
})

test('timeout, busy, unavailable, limit, malformed data, connection failure and retry', async ({page}) => {
  await paste(page, roll)
  const duplicate = structuredClone(layouts.photo)
  duplicate.board.cells[0] = duplicate.board.cells[1]
  const cases = [
    [{json:{...meta,status:'timeout'}},'within 10 seconds'],
    [{status:503,json:{error:{code:'busy'}}},'busy'],
    [{status:503,json:{error:{code:'unavailable'}}},'unavailable'],
    [{status:429,headers:{'Retry-After':'18'},json:{}},'18 seconds'],
    [{json:{...layouts.photo,status:'exhausted'}},'Could not'],
    [{json:duplicate},'Could not'],
    [{json:{...layouts.photo,board:{...layouts.photo.board,columns:0}}},'Could not'],
    [null,'Could not'],
  ]
  for (const [reply, text] of cases) {
    await page.route(route,r => reply ? r.fulfill(reply) : r.abort(),{times:1})
    await solve(page).click()
    await expect(page.getByRole('status')).toContainText(text)
    await expect(tile(page,1)).toHaveValue('C')
    await expect(solve(page)).toBeEnabled()
    await expect(page.locator('.grid')).toHaveCount(0)
  }
})

test('double submit and stale response after reset or edit', async ({page}) => {
  let count = 0
  let release
  const gate = new Promise(resolve => { release = resolve })
  await page.route(route,async r => {
    count++
    if (count < 3) await gate
    await r.fulfill({json:layouts.photo})
  })
  for (const action of ['reset','edit']) {
    await paste(page,roll)
    await solve(page).evaluate(el => { el.click(); el.click() })
    await expect(page.getByRole('button',{name:'Solving…'})).toBeDisabled()
    await expect.poll(() => count).toBe(action === 'reset' ? 1 : 2)
    if (action === 'reset') {
      await reset(page).click()
      await expect(tile(page,1)).toBeFocused()
      await expect(tile(page,1)).toHaveValue('')
    } else await tile(page,1).fill('D')
    await expect(page.getByRole('status')).toBeEmpty()
  }
  release()
  await paste(page,roll)
  await solve(page).click()
  await expect(page.locator('.grid')).toBeVisible()
  expect(count).toBe(3)
})
