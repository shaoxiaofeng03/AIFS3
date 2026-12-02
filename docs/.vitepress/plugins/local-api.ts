import type { Plugin } from 'vite'
import fs from 'node:fs'
import path from 'node:path'
import crypto from 'node:crypto'

/**
 * 本地 API（仅开发服务器）。
 * 数据直接写本地文件，不使用浏览器存储。
 *   GET/POST        /api/checkin        打卡记录（全部）
 *   GET             /api/notes?date=    某天随手记列表
 *   POST            /api/notes?date=    追加一条 { type, text }
 *   DELETE          /api/notes?date=&id= 删除一条
 */
export function localApi(dataFile: string): Plugin {
  const notesDir = path.join(path.dirname(dataFile), 'notes')

  return {
    name: 'aifs-local-api',
    configureServer(server) {
      // ===== 打卡 =====
      server.middlewares.use('/api/checkin', (req, res) => {
        const send = (code: number, obj: unknown) => {
          res.statusCode = code
          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          res.end(JSON.stringify(obj))
        }
        const readAll = (): Record<string, any> => {
          try {
            return JSON.parse(fs.readFileSync(dataFile, 'utf-8'))
          } catch {
            return {}
          }
        }
        if (req.method === 'GET') {
          send(200, readAll())
          return
        }
        if (req.method === 'POST') {
          let body = ''
          req.on('data', (c) => (body += c))
          req.on('end', () => {
            try {
              const rec = JSON.parse(body)
              if (!/^\d{4}-\d{2}-\d{2}$/.test(rec.date)) {
                send(400, { error: 'date 必须为 YYYY-MM-DD' })
                return
              }
              const data = readAll()
              data[rec.date] = {
                ...data[rec.date],
                ...rec,
                updatedAt: new Date().toISOString(),
              }
              fs.mkdirSync(path.dirname(dataFile), { recursive: true })
              fs.writeFileSync(dataFile, JSON.stringify(data, null, 2) + '\n')
              send(200, { ok: true, record: data[rec.date] })
            } catch (e) {
              send(400, { error: String(e) })
            }
          })
          return
        }
        send(405, { error: 'method not allowed' })
      })

      // ===== 随手记 =====
      server.middlewares.use('/api/notes', (req, res) => {
        const send = (code: number, obj: unknown) => {
          res.statusCode = code
          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          res.end(JSON.stringify(obj))
        }
        const url = new URL(req.url || '/', 'http://localhost')
        const date = url.searchParams.get('date') || ''
        if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) {
          send(400, { error: 'date 必须为 YYYY-MM-DD' })
          return
        }
        const file = path.join(notesDir, `${date}.json`)
        const readAll = (): any[] => {
          try {
            return JSON.parse(fs.readFileSync(file, 'utf-8'))
          } catch {
            return []
          }
        }
        const writeAll = (list: any[]) => {
          fs.mkdirSync(notesDir, { recursive: true })
          fs.writeFileSync(file, JSON.stringify(list, null, 2) + '\n')
        }

        if (req.method === 'GET') {
          send(200, readAll())
          return
        }
        if (req.method === 'POST') {
          let body = ''
          req.on('data', (c) => (body += c))
          req.on('end', () => {
            try {
              const n = JSON.parse(body)
              const text = String(n.text || '').trim()
              if (!text) {
                send(400, { error: 'text 不能为空' })
                return
              }
              const type = ['knowledge', 'question', 'thought'].includes(n.type) ? n.type : 'knowledge'
              const list = readAll()
              const rec = { id: crypto.randomUUID(), type, text, createdAt: new Date().toISOString() }
              list.push(rec)
              writeAll(list)
              send(200, { ok: true, record: rec })
            } catch (e) {
              send(400, { error: String(e) })
            }
          })
          return
        }
        if (req.method === 'DELETE') {
          const id = url.searchParams.get('id') || ''
          writeAll(readAll().filter((x: any) => x.id !== id))
          send(200, { ok: true })
          return
        }
        send(405, { error: 'method not allowed' })
      })
    },
  }
}