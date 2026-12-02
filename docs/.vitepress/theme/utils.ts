/** 站点 base（本地 '/'，GitHub Pages 项目页 '/AIFS3/'） */
export const base = import.meta.env.BASE_URL

/** 拼出带 base 的站内 URL，如 url('/data/days.json') */
export function url(path: string): string {
  return base.replace(/\/$/, '') + path
}

/** 拉取 JSON：非 2xx、非 JSON（如 SPA/404 HTML）或网络失败都返回 null */
export async function fetchJSON<T = any>(path: string): Promise<T | null> {
  try {
    const r = await fetch(url(path))
    if (!r.ok) return null
    const ct = r.headers.get('content-type') || ''
    if (!ct.includes('json')) return null
    return (await r.json()) as T
  } catch {
    return null
  }
}