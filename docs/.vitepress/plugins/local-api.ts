import type { Plugin } from 'vite'
import fs from 'node:fs'
import path from 'node:path'
import crypto from 'node:crypto'

/**
 * 本地 API（仅开发服务器）。
 * 数据直接写本地文件，不使用浏览器存储。
 *   GET/POST        /api/checkin               打卡记录
 *   GET/POST/DELETE /api/notes?date=[&id=]     随手记
 *   GET/POST        /api/practice?date=        每日练习（题目+记录）
 *   GET/POST        /api/memory                记忆条目 + 背诵进度
 */
export function localApi(dataFile: string): Plugin {
  const dataDir = path.dirname(dataFile)
  const notesDir = path.join(dataDir, 'notes')
  const practiceDir = path.join(dataDir, 'practice')
  const memoryDir = path.join(dataDir, 'memory')

  const send = (res: any, code: number, obj: unknown) => {
    res.statusCode = code
    res.setHeader('Content-Type', 'application/json; charset=utf-8')
    res.end(JSON.stringify(obj))
  }
  const readJson = <T>(file: string, fallback: T): T => {
    try {
      return JSON.parse(fs.readFileSync(file, 'utf-8'))
    } catch {
      return fallback
    }
  }
  const writeJson = (file: string, obj: unknown) => {
    fs.mkdirSync(path.dirname(file), { recursive: true })
    fs.writeFileSync(file, JSON.stringify(obj, null, 2) + '\n')
  }
  const body = (req: any): Promise<any> =>
    new Promise((resolve, reject) => {
      let b = ''
      req.on('data', (c: any) => (b += c))
      req.on('end', () => {
        try {
          resolve(JSON.parse(b || '{}'))
        } catch (e) {
          reject(e)
        }
      })
    })

  return {
    name: 'aifs-local-api',
    configureServer(server) {
      // ===== 打卡 =====
      server.middlewares.use('/api/checkin', (req, res) => {
        if (req.method === 'GET') {
          send(res, 200, readJson(dataFile, {}))
          return
        }
        if (req.method === 'POST') {
          body(req)
            .then((rec) => {
              if (!/^\d{4}-\d{2}-\d{2}$/.test(rec.date)) {
                send(res, 400, { error: 'date 必须为 YYYY-MM-DD' })
                return
              }
              const data = readJson<Record<string, any>>(dataFile, {})
              data[rec.date] = { ...data[rec.date], ...rec, updatedAt: new Date().toISOString() }
              writeJson(dataFile, data)
              send(res, 200, { ok: true, record: data[rec.date] })
            })
            .catch((e) => send(res, 400, { error: String(e) }))
          return
        }
        send(res, 405, { error: 'method not allowed' })
      })

      // ===== 随手记 =====
      server.middlewares.use('/api/notes', (req, res) => {
        const url = new URL(req.url || '/', 'http://localhost')
        const date = url.searchParams.get('date') || ''
        if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) {
          send(res, 400, { error: 'date 必须为 YYYY-MM-DD' })
          return
        }
        const file = path.join(notesDir, `${date}.json`)
        const readAll = (): any[] => readJson(file, [])
        if (req.method === 'GET') {
          send(res, 200, readAll())
          return
        }
        if (req.method === 'POST') {
          body(req)
            .then((n) => {
              const text = String(n.text || '').trim()
              if (!text) {
                send(res, 400, { error: 'text 不能为空' })
                return
              }
              const type = ['knowledge', 'question', 'thought'].includes(n.type) ? n.type : 'knowledge'
              const list = readAll()
              const rec = { id: crypto.randomUUID(), type, text, createdAt: new Date().toISOString() }
              list.push(rec)
              writeJson(file, list)
              send(res, 200, { ok: true, record: rec })
            })
            .catch((e) => send(res, 400, { error: String(e) }))
          return
        }
        if (req.method === 'DELETE') {
          const id = url.searchParams.get('id') || ''
          writeJson(
            file,
            readAll().filter((x: any) => x.id !== id),
          )
          send(res, 200, { ok: true })
          return
        }
        send(res, 405, { error: 'method not allowed' })
      })

      // ===== 练习 =====
      server.middlewares.use('/api/practice', (req, res) => {
        const url = new URL(req.url || '/', 'http://localhost')
        // 练习索引：所有日期的统计 + 错题（供历史列表与错题本）
        if (url.pathname === '/index') {
          try {
            const files = fs
              .readdirSync(practiceDir)
              .filter((f) => /^\d{4}-\d{2}-\d{2}\.json$/.test(f))
              .sort()
            const out = files.map((f) => {
              const date = f.replace(/\.json$/, '')
              const j = readJson<any>(path.join(practiceDir, f), {})
              const qs = j.questions || []
              const recs = j.records || {}
              const wrong = qs
                .filter((q: any) => recs[q.id] && recs[q.id].correct === false)
                .map((q: any) => ({ q, record: recs[q.id] }))
              return {
                date,
                total: qs.length,
                answered: Object.keys(recs).length,
                correct: Object.values(recs).filter((r: any) => r && r.correct).length,
                wrong,
              }
            })
            send(res, 200, out)
          } catch {
            send(res, 200, [])
          }
          return
        }
        const date = url.searchParams.get('date') || ''
        if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) {
          send(res, 400, { error: 'date 必须为 YYYY-MM-DD' })
          return
        }
        const file = path.join(practiceDir, `${date}.json`)
        const read = () => {
          const j = readJson<any>(file, {})
          return { questions: j.questions || [], records: j.records || {} }
        }
        if (req.method === 'GET') {
          send(res, 200, read())
          return
        }
        if (req.method === 'POST') {
          body(req)
            .then((b) => {
              // 新增题目
              if (b.question) {
                const q = b.question
                if (!q.type || !String(q.question || '').trim() || q.answer === undefined) {
                  send(res, 400, { error: 'type / question / answer 必填' })
                  return
                }
                const cur = read()
                const rec = {
                  id: q.id || `q-custom-${Date.now()}`,
                  type: ['choice', 'fill', 'code'].includes(q.type) ? q.type : 'fill',
                  question: String(q.question).trim(),
                  ...(q.options ? { options: q.options } : {}),
                  ...(q.code ? { code: String(q.code) } : {}),
                  answer: q.answer,
                  ...(q.accept ? { accept: q.accept } : {}),
                  ...(q.explanation ? { explanation: String(q.explanation) } : {}),
                  createdAt: new Date().toISOString(),
                }
                cur.questions.push(rec)
                writeJson(file, cur)
                send(res, 200, { ok: true, record: rec })
                return
              }
              // 提交记录
              if (!b.records || typeof b.records !== 'object') {
                send(res, 400, { error: '需要 records 对象或 question 对象' })
                return
              }
              const cur = read()
              cur.records = { ...cur.records, ...b.records }
              writeJson(file, cur)
              send(res, 200, { ok: true })
            })
            .catch((e) => send(res, 400, { error: String(e) }))
          return
        }
        send(res, 405, { error: 'method not allowed' })
      })

      // ===== 记忆 =====
      server.middlewares.use('/api/memory', (req, res) => {
        const itemsFile = path.join(memoryDir, 'items.json')
        const progressFile = path.join(memoryDir, 'progress.json')
        if (req.method === 'GET') {
          send(res, 200, {
            items: readJson<any[]>(itemsFile, []),
            progress: readJson<Record<string, any>>(progressFile, {}),
          })
          return
        }
        if (req.method === 'POST') {
          body(req)
            .then((b) => {
              // 新增记忆条目
              if (b.action === 'create' && b.item) {
                const it = b.item
                if (!String(it.front || '').trim() || !String(it.back || '').trim()) {
                  send(res, 400, { error: 'front / back 必填' })
                  return
                }
                const items = readJson<any[]>(itemsFile, [])
                const maxN = items.reduce((m, x) => {
                  const n = parseInt(String(x.id || '').replace(/^m-/, ''), 10)
                  return Number.isFinite(n) ? Math.max(m, n) : m
                }, 0)
                const rec = {
                  id: `m-${String(maxN + 1).padStart(3, '0')}`,
                  phase: String(it.phase || '12月 · LLM基础').trim(),
                  topic: String(it.topic || '自建').trim(),
                  kind: ['concept', 'command', 'code'].includes(it.kind) ? it.kind : 'concept',
                  front: String(it.front).trim(),
                  back: String(it.back).trim(),
                  keywords: Array.isArray(it.keywords) ? it.keywords.map(String).filter(Boolean) : [],
                  ...(it.day ? { day: String(it.day) } : {}),
                  createdAt: new Date().toISOString(),
                }
                const dup = items.find((x: any) => x.front === rec.front)
                if (dup) {
                  send(res, 200, { ok: true, record: dup, duplicated: true })
                  return
                }
                items.push(rec)
                writeJson(itemsFile, items)
                send(res, 200, { ok: true, record: rec })
                return
              }
              // 答题判分后的状态更新
              if (!b.id || !['new', 'fuzzy', 'known'].includes(b.status)) {
                send(res, 400, { error: '需要 id 与 status(new|fuzzy|known)' })
                return
              }
              const progress = readJson<Record<string, any>>(progressFile, {})
              const prev = progress[b.id] || {}
              progress[b.id] = {
                status: b.status,
                reviews: (prev.reviews || 0) + 1,
                lastReviewed: new Date().toISOString(),
              }
              writeJson(progressFile, progress)
              send(res, 200, { ok: true, record: progress[b.id] })
            })
            .catch((e) => send(res, 400, { error: String(e) }))
          return
        }
        send(res, 405, { error: 'method not allowed' })
      })
    },
  }
}