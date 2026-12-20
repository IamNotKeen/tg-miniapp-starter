// The parts of window.Telegram.WebApp this app uses. Full API: https://core.telegram.org/bots/webapps
type Button = {
  setText(text: string): Button
  show(): Button
  hide(): Button
  enable(): Button
  disable(): Button
  showProgress(leaveActive?: boolean): Button
  hideProgress(): Button
  onClick(cb: () => void): Button
  offClick(cb: () => void): Button
}

type WebApp = {
  initData: string
  initDataUnsafe: { user?: { first_name?: string } }
  colorScheme: 'light' | 'dark'
  ready(): void
  expand(): void
  close(): void
  MainButton: Button
  BackButton: { show(): void; hide(): void; onClick(cb: () => void): void; offClick(cb: () => void): void }
  HapticFeedback: { impactOccurred(s: 'light' | 'medium'): void; notificationOccurred(t: 'success' | 'error'): void }
}

declare global {
  interface Window { Telegram?: { WebApp: WebApp } }
}

export const tg: WebApp | undefined = window.Telegram?.WebApp?.initData ? window.Telegram.WebApp : undefined

/** Light haptic tap, silently skipped outside Telegram. */
export const tap = () => tg?.HapticFeedback.impactOccurred('light')
