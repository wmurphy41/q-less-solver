import { useRef } from 'react'

const errors: Record<string, string> = {
  size: 'Choose a photo of 20 MB or less.',
  pixels: 'Choose a smaller photo, up to 50 megapixels.',
  format: 'Choose a still HEIC, JPEG, PNG or WebP image.',
  unreadable: 'Could not open this photo. Retake it or export a JPEG.',
  budget: 'Photo reading is paused for the rest of this month. Type the letters instead.',
  busy: 'Another photo is being read.',
  limited: 'Photo limit reached.',
  failed: 'Could not read the dice. Retake the photo or enter letters manually.',
  deadline: 'Reading took too long. Try again or type the letters.',
  unavailable: 'Photo reading is unavailable. Type the letters or try again later.',
}

export async function recognize(file: File, signal: AbortSignal): Promise<string[]> {
  if (file.size > 20_000_000) throw new Error(errors.size)
  if (!file.size) throw new Error(errors.unreadable)
  const response = await fetch(import.meta.env.BASE_URL + 'api/recognize', {
    method: 'POST', body: file, cache: 'no-store', signal,
    headers: { 'Content-Type': 'application/octet-stream' },
  }).catch(() => { throw new Error(signal.aborted ? errors.deadline : errors.unavailable) })
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const code = data?.error?.code
    const message = Object.hasOwn(errors,code) ? errors[code] : errors.unavailable
    const delay = Number(response.headers.get('Retry-After'))
    throw new Error(message + (delay > 0 ? ' Try again in ' + delay + ' seconds or type the letters.' : ''))
  }
  if (!Array.isArray(data?.candidates)) throw new Error(errors.failed)
  const letters = data.candidates.map((item: unknown) =>
    typeof item === 'string' && /^[A-Z]$/.test(item) ? item : '')
  if (!letters.some(Boolean)) throw new Error(errors.failed)
  while (letters.length < 12) letters.push('')
  return letters
}

type Props = {
  reading: boolean
  replace: boolean
  choose: (file: File) => void
  cancel: () => void
}

export function Photo({ reading, replace, choose, cancel }: Props) {
  const picker = useRef<HTMLInputElement>(null)
  const camera = useRef<HTMLInputElement>(null)
  function selected(input: HTMLInputElement) {
    const file = input.files?.[0]
    input.value = ''
    if (file && !reading) choose(file)
  }
  return <section className="photo" aria-label="Photo entry">
    <p>Show all 12 dice with their top faces readable.</p>
    <div className="photo-buttons">
      <input hidden type="file" ref={picker} accept=".heic,.jpg,.jpeg,.png,.webp,image/heic,image/jpeg,image/png,image/webp"
        onChange={e => selected(e.currentTarget)} />
      <input hidden type="file" ref={camera} accept="image/*" capture="environment"
        onChange={e => selected(e.currentTarget)} />
      <button disabled={reading} onClick={() => picker.current?.click()}>
        <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 5h18v14H3zM3 16l5-5 5 5 3-3 5 5"/><circle cx="15" cy="9" r="1"/></svg>
        {replace ? 'Replace photo' : 'Choose photo'}
      </button>
      <button disabled={reading} onClick={() => camera.current?.click()}>
        <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 7h4l2-3h6l2 3h4v13H3z"/><circle cx="12" cy="13" r="4"/></svg>
        {replace ? 'Retake' : 'Take photo'}
      </button>
    </div>
    <p className="formats">HEIC, JPEG, PNG or WebP · up to 20 MB and 50 MP</p>
    <p className="privacy">Choosing a photo sends a resized copy to OpenAI. We discard the photo after processing.
      OpenAI may retain data for up to 30 days for abuse monitoring, or longer in some cases.{' '}
      <a href="https://developers.openai.com/api/docs/guides/your-data/" target="_blank" rel="noreferrer">Data controls</a>
    </p>
    {reading && <button className="manual" onClick={cancel}>Use manual entry</button>}
  </section>
}
