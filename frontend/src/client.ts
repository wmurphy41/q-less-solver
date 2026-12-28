export type Word = { direction: 'across' | 'down'; row: number; column: number; text: string }
export type Board = {
  rows: number
  columns: number
  cells: [number, number, string][]
  words: Word[]
}
export type Result =
  | { status: 'solved'; board: Board }
  | { status: 'message'; text: string }

const letter = /^[A-Z]$/
const inRange = (n: number, end: number) => Number.isInteger(n) && n >= 0 && n < end

function validBoard(board: Board, roll: string[]) {
  const { rows, columns, cells, words } = board
  if (!inRange(rows - 1, 12) || !inRange(columns - 1, 12)
    || typeof rows !== 'number' || typeof columns !== 'number'
    || !Array.isArray(cells) || cells.length !== 12
    || !Array.isArray(words) || !words.length) return false

  const grid = new Map<number, string>()
  for (const cell of cells) {
    if (!Array.isArray(cell) || cell.length !== 3) return false
    const [r, c, ch] = cell
    if (!inRange(r, rows) || !inRange(c, columns)
      || typeof ch !== 'string' || !letter.test(ch)) return false
    grid.set(r * columns + c, ch)
  }
  if (grid.size !== 12 || [...grid.values()].sort().join('') !== [...roll].sort().join(''))
    return false
  if (![0, rows - 1].every(edge => cells.some(([r]) => r === edge))
    || ![0, columns - 1].every(edge => cells.some(([, c]) => c === edge))) return false

  return words.every(({ direction, row, column, text }) => {
    if (!['across', 'down'].includes(direction) || typeof text !== 'string'
      || !/^[A-Z]{3,12}$/.test(text)) return false
    return [...text].every((ch, i) => {
      const r = row + (direction === 'down' ? i : 0)
      const c = column + (direction === 'across' ? i : 0)
      return inRange(r, rows) && inRange(c, columns) && grid.get(r * columns + c) === ch
    })
  })
}

const message = (text: string): Result => ({ status: 'message', text })
export const unavailable = message('Could not get a result. Check your connection and try again.')

export async function solve(letters: string[], signal: AbortSignal): Promise<Result> {
  const response = await fetch(import.meta.env.BASE_URL + 'api/solve', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ letters }), cache: 'no-store', signal,
  })
  const data = await response.json()
  if (response.status === 429) {
    const wait = Number(response.headers.get('Retry-After'))
    return message(wait > 0 ? 'Too many solves. Try again in ' + wait + ' seconds.'
      : 'Too many solves. Try again in a minute.')
  }
  if (response.status === 503) return message(data.error?.code === 'busy'
    ? 'Solver busy. Try again in a few seconds.' : 'Solver unavailable. Please try again.')
  if ([413, 415, 422].includes(response.status))
    return message('Check your roll. Enter exactly twelve letters A–Z and try again.')
  if (response.status !== 200 || typeof data.dictionary !== 'string' || !data.dictionary
    || !Number.isFinite(data.seconds) || data.seconds < 0) return unavailable
  if (data.status === 'solved' && data.board && validBoard(data.board, letters))
    return { status: 'solved', board: data.board }
  if ('board' in data) return unavailable
  if (data.status === 'exhausted')
    return message('No solution exists in this dictionary (' + data.dictionary + ') under Q-less v1 rules.')
  if (data.status === 'timeout')
    return message('No solution found within 10 seconds. Try again or edit the letters.')
  return unavailable
}
