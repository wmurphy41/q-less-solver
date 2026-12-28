import { createRoot } from 'react-dom/client'
import { Photo, recognize } from './photo'
import { useEffect, useRef, useState } from 'react'
import { solve, unavailable, type Board, type Result } from './client'
import './style.css'

const blank = () => Array<string>(12).fill('')

function Header() {
  return <header>
    <svg className="mark" aria-hidden="true" viewBox="0 0 120 80">
      <g transform="translate(15 21) rotate(-14 24 24)">
        <rect width="49" height="52" rx="10" fill="#782a2d"/>
        <rect width="49" height="47" rx="10" fill="#a63c3d"/>
        <path d="M6 12Q6 5 14 5H36" stroke="#cb6460" strokeWidth="2" fill="none"/>
        <g fill="#fff5d9">{[[13,13],[24.5,24],[36,35]].map(([x,y]) =>
          <circle key={x} cx={x} cy={y} r="4.5"/>)}</g>
      </g>
      <g transform="translate(56 13) rotate(13 25 25)">
        <rect width="51" height="55" rx="10" fill="#cab48a" stroke="#b69f75"/>
        <rect width="51" height="49" rx="10" fill="#fff1cd" stroke="#dbc598"/>
        <path d="M6 13Q6 5 14 5H38" stroke="white" strokeWidth="2" fill="none"/>
        <text x="25.5" y="37" textAnchor="middle" fill="#942f35" fontSize="36"
          fontFamily="Georgia, serif" fontWeight="bold">A</text>
      </g>
    </svg>
    <h1>Q-less <em>Solver</em></h1>
    <p>Read a photo or type the letters on your dice.</p>
  </header>
}

function Solution({ board }: { board: Board }) {
  return <section aria-labelledby="solution" className="answer">
    <h2 id="solution">Solution</h2>
    <div className="layout" style={{ maxWidth: board.columns * 54 }}>
      <div className="grid" aria-hidden="true" style={{
        gridTemplateColumns: 'repeat(' + board.columns + ', 1fr)',
        gridTemplateRows: 'repeat(' + board.rows + ', 1fr)',
        fontSize: 'min(' + (55 / board.columns) + 'cqw, 30px)',
        aspectRatio: board.columns + ' / ' + board.rows,
      }}>
        {board.cells.map(([r,c,ch]) => <span key={r + '-' + c} className="tile"
          style={{ gridRow: r + 1, gridColumn: c + 1 }}>{ch}</span>)}
      </div>
    </div>
    <div className="words">
      {(['across', 'down'] as const).map(direction => {
        const list = board.words.filter(w => w.direction === direction)
        return list.length > 0 && <div key={direction}>
          <h3>{direction}</h3>
          <ul>{list.map(w => <li key={w.row + '-' + w.column}>
            {w.text}<span className="sr"> starting at row {w.row+1}, column {w.column+1}</span>
          </li>)}</ul>
        </div>
      })}
    </div>
  </section>
}

type Edit = (index: number, value: string, paste?: boolean) => void

function Editor({ letters, edit, invalid, remove }: {
  letters: string[]; edit: Edit; invalid: boolean; remove: (index: number) => void
}) {
  // A thirteenth keystroke must not silently replace the final die.
  const atEnd = useRef(false)
  function enter(i: number, value: string, paste = false) {
    if (!paste && value && atEnd.current && i === letters.length - 1 && letters[i]) {
      atEnd.current = false
      edit(letters.length, value)
      return
    }
    edit(i, value, paste)
    atEnd.current = i + value.length === letters.length && /^[A-Za-z]+$/.test(value)
  }
  return <div className="tiles" role="group" aria-label="Roll letters">
    {letters.map((ch, i) =>
      <div key={i} className="slot">
      <input id={'tile-'+i} className="tile" aria-label={'Letter ' + (i+1)}
        aria-describedby={invalid ? 'entry-error' : undefined}
        type="text" autoComplete="off" autoCorrect="off" autoCapitalize="characters"
        spellCheck={false} value={ch} placeholder="·"
        onFocus={e => { atEnd.current = false; e.currentTarget.select() }}
        onClick={e => { atEnd.current = false; e.currentTarget.select() }}
        onKeyDown={e => {
          if (e.ctrlKey || e.altKey || e.metaKey || e.nativeEvent.isComposing) return
          if (e.key === 'Backspace' || e.key === 'Delete') {
            e.preventDefault()
            enter(e.key === 'Backspace' && !ch && i ? i-1 : i, '')
          } else if (e.key.length === 1) {
            e.preventDefault()
            enter(i, e.key)
          }
        }}
        onPaste={e => { e.preventDefault(); enter(i, e.clipboardData.getData('text'), true) }}
        onChange={e => enter(i, e.currentTarget.value)}
      />
      {letters.length > 12 && <button className="remove" aria-label={'Remove tile ' + (i+1)}
        onClick={() => remove(i)}>×</button>}
      </div>)}
  </div>
}

function focusTile(index: number) {
  const input = document.getElementById('tile-' + index) as HTMLInputElement
  input.focus()
  input.select()
}

function App() {
  const [letters, setLetters] = useState(blank)
  const [error, setError] = useState('')
  const [result, setResult] = useState<Result>()
  const [pending, setPending] = useState(false)
  const [reading, setReading] = useState(false)
  const [fromPhoto, setFromPhoto] = useState(false)
  const [notice, setNotice] = useState('')
  const active = useRef<AbortController | null>(null)
  const count = letters.filter(Boolean).length
  const ready = count === 12 && letters.length === 12 && !error && !pending && !reading

  function clearResult() {
    active.current?.abort()
    active.current = null
    setPending(false)
    setReading(false)
    setNotice('')
    setResult(undefined)
    setError('')
  }

  function reset() {
    clearResult()
    setFromPhoto(false)
    setLetters(blank())
    focusTile(0)
  }

  useEffect(() => {
    function clearPage() {
      clearResult()
      setFromPhoto(false)
      setLetters(blank())
    }
    window.addEventListener('pagehide', clearPage)
    window.addEventListener('pageshow', clearPage)
    return () => {
      window.removeEventListener('pagehide', clearPage)
      window.removeEventListener('pageshow', clearPage)
    }
  }, [])

  const edit: Edit = (i, value, paste = false) => {
    clearResult()
    if (value && (!/^[A-Za-z]+$/.test(value) || (!paste && value.length > 1))) {
      setError('Use one letter A–Z per tile. Re-enter a letter to continue.')
      return
    }
    if (i + value.length > letters.length) {
      setError('Only 12 letters fit. Select a tile to correct it or paste from the first tile.')
      return
    }
    const next = [...letters]
    if (!value) next[i] = ''
    else next.splice(i, value.length, ...value.toUpperCase())
    setLetters(next)
    focusTile(Math.min(i + value.length, letters.length - 1))
  }

  function remove(i: number) {
    clearResult()
    setLetters(letters.filter((_, index) => index !== i))
    focusTile(Math.min(i, letters.length - 2))
  }

  async function readPhoto(file: File) {
    clearResult()
    const controller = new AbortController()
    active.current = controller
    setReading(true)
    const timer = window.setTimeout(() => controller.abort(), 75000)
    try {
      const next = await recognize(file, controller.signal)
      if (active.current !== controller) return
      setLetters(next)
      setFromPhoto(true)
      const empty = next.indexOf('')
      if (empty >= 0) requestAnimationFrame(() => {
        if (active.current === null) document.getElementById('tile-' + empty)?.focus()
      })
    } catch (err) {
      if (active.current === controller)
        setNotice(err instanceof Error ? err.message : 'Try another photo or enter letters manually.')
    } finally {
      clearTimeout(timer)
      if (active.current === controller) {
        active.current = null
        setReading(false)
      }
    }
  }

  async function submit() {
    if (!ready || active.current) return
    const controller = new AbortController()
    active.current = controller
    setResult(undefined)
    setPending(true)
    const timer = window.setTimeout(() => controller.abort(), 22000)
    try {
      const answer = await solve(letters, controller.signal)
      if (active.current === controller) setResult(answer)
    } catch {
      if (active.current === controller) setResult(unavailable)
    } finally {
      clearTimeout(timer)
      if (active.current === controller) {
        active.current = null
        setPending(false)
      }
    }
  }

  return <main>
    <Header/>
    <div className="card">
      <Photo reading={reading} replace={fromPhoto} choose={readPhoto}
        cancel={() => { clearResult(); focusTile(0) }}/>
      <section aria-labelledby="roll">
        <div className="row">
          <h2 id="roll">Your roll</h2>
          <span className="count" aria-live="polite">{count} of 12</span>
        </div>
        <div aria-live="polite" className="photo-status">
          {reading ? 'Reading dice…' : notice || (fromPhoto && (
            letters.length > 12 ? 'Remove extra tiles with × until 12 remain, or retake the photo.'
              : count < 12 ? 'Fill the missing letters or retake the photo.'
                : 'Check every letter before solving.'
          ))}
        </div>
        <Editor letters={letters} edit={edit} invalid={!!error} remove={remove}/>
        {error && <p id="entry-error" role="alert">{error}</p>}
        <div className="actions">
          <button className="solve" disabled={!ready} onClick={submit}>
            {pending ? 'Solving…' : 'Solve'}
            {!pending && <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16m-7-7 7 7-7 7"/></svg>}
          </button>
          <button onClick={reset}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10a8 8 0 1 1 2 8M4 4v6h6"/></svg>
            Reset
          </button>
        </div>
      </section>
      <div role="status">
        {pending && <span className="sr">Solving…</span>}
        {result?.status === 'message' && <p className="message">{result.text}</p>}
        {result?.status === 'solved' && <Solution board={result.board}/>}
      </div>
    </div>
    <p className="tip">Type one letter at a time or paste all 12 into the first tile.</p>
  </main>
}

createRoot(document.getElementById('root')!).render(<App/>)
