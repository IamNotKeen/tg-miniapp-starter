import { useEffect, useMemo, useRef, useState } from 'react'
import { api, sum, type Item, type Order } from './api'
import { tap, tg } from './telegram'

type Screen = 'menu' | 'checkout' | 'done'

/** Telegram's native bottom button. In a normal browser the same button is drawn on the page. */
function useMainButton(text: string, visible: boolean, onClick: () => void, busy = false) {
  const handler = useRef(onClick)
  handler.current = onClick
  useEffect(() => {
    if (!tg) return
    const cb = () => handler.current()
    const b = tg.MainButton
    b.setText(text)
    if (visible) b.show(); else b.hide()
    if (busy) b.showProgress(); else b.hideProgress()
    b.onClick(cb)
    return () => { b.offClick(cb) }
  }, [text, visible, busy])
  if (tg || !visible) return null
  return <button className="main-button" onClick={onClick} disabled={busy}>{busy ? '…' : text}</button>
}

function useBackButton(visible: boolean, onBack: () => void) {
  useEffect(() => {
    if (!tg || !visible) return
    tg.BackButton.show()
    tg.BackButton.onClick(onBack)
    return () => { tg!.BackButton.offClick(onBack); tg!.BackButton.hide() }
  }, [visible, onBack])
}

export default function App() {
  const [items, setItems] = useState<Item[]>([])
  const [cart, setCart] = useState<Record<string, number>>({})
  const [screen, setScreen] = useState<Screen>('menu')
  const [comment, setComment] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [order, setOrder] = useState<Order | null>(null)

  useEffect(() => { api.catalog().then(r => setItems(r.items)).catch(e => setError(String(e.message))) }, [])

  const total = useMemo(() => items.reduce((s, i) => s + i.price * (cart[i.id] ?? 0), 0), [items, cart])
  const count = Object.values(cart).reduce((a, b) => a + b, 0)

  const change = (id: string, d: number) => {
    tap()
    setCart(c => {
      const n = Math.max(0, (c[id] ?? 0) + d)
      const next = { ...c, [id]: n }
      if (!n) delete next[id]
      return next
    })
  }

  const submit = async () => {
    if (!tg) { setError('Open this app from Telegram to place an order.'); return }
    setBusy(true); setError('')
    try {
      setOrder(await api.order(cart, comment))
      tg.HapticFeedback.notificationOccurred('success')
      setCart({}); setComment(''); setScreen('done')
    } catch (e) {
      tg.HapticFeedback.notificationOccurred('error')
      setError((e as Error).message)
    } finally { setBusy(false) }
  }

  useBackButton(screen === 'checkout', () => setScreen('menu'))
  const mainButton = useMainButton(
    screen === 'menu' ? `View order, ${sum(total)}` : screen === 'checkout' ? `Place order, ${sum(total)}` : 'Close',
    screen === 'done' || count > 0,
    () => (screen === 'menu' ? setScreen('checkout') : screen === 'checkout' ? submit() : tg?.close()),
    busy,
  )

  const name = tg?.initDataUnsafe.user?.first_name

  return (
    <main>
      {screen === 'menu' && (
        <>
          <header>
            <p className="hello">{name ? `Hi, ${name}` : 'Lagan café'}</p>
            <h1>What are we eating today?</h1>
          </header>
          <ul className="grid">
            {items.map(i => {
              const n = cart[i.id] ?? 0
              return (
                <li key={i.id} className={n ? 'card picked' : 'card'}>
                  <span className="emoji" aria-hidden>{i.emoji}</span>
                  {n > 0 && <span className="badge">{n}</span>}
                  <h2>{i.title}</h2>
                  <p className="muted">{i.subtitle}</p>
                  <p className="price">{sum(i.price)}</p>
                  {n === 0
                    ? <button className="add" onClick={() => change(i.id, 1)}>Add</button>
                    : <div className="stepper">
                        <button onClick={() => change(i.id, -1)} aria-label={`Remove one ${i.title}`}>−</button>
                        <span>{n}</span>
                        <button onClick={() => change(i.id, 1)} aria-label={`Add one ${i.title}`}>+</button>
                      </div>}
                </li>
              )
            })}
          </ul>
        </>
      )}

      {screen === 'checkout' && (
        <>
          <header><h1>Your order</h1></header>
          <ul className="lines">
            {items.filter(i => cart[i.id]).map(i => (
              <li key={i.id}>
                <span>{i.emoji} {i.title} × {cart[i.id]}</span>
                <b>{sum(i.price * cart[i.id])}</b>
              </li>
            ))}
            <li className="total"><span>Total</span><b>{sum(total)}</b></li>
          </ul>
          <label className="field">
            Comment for the kitchen
            <textarea value={comment} onChange={e => setComment(e.target.value)} maxLength={500}
                      placeholder="No onions, table 7…" rows={3} />
          </label>
          {!tg && <button className="link" onClick={() => setScreen('menu')}>Back to menu</button>}
        </>
      )}

      {screen === 'done' && order && (
        <section className="done">
          <span className="emoji big" aria-hidden>✅</span>
          <h1>Order #{order.id} is in</h1>
          <p className="muted">{sum(order.total)}. The kitchen got it and will message you in Telegram.</p>
        </section>
      )}

      {error && <p className="error" role="alert">{error}</p>}
      {mainButton}
    </main>
  )
}
