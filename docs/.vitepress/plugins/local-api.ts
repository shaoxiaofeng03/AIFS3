import type { Plugin } from 'vite'
import fs from 'node:fs'
import path from 'node:path'

/**
 * 本地打卡 API（仅开发服务器）。
 * 数据直接写入本地 JSON 文件，不使用浏览器存储。
 *   GET  /api/checkin        -> 返回全部打卡记录
 *   POST /api/checkin        -> 合并写入一条记录 { date, minutes, done, note }
 */
export function localApi(dataFile: string): Plugin {
  return {
    name: 'aifs-local-api',
    configureServer(server) {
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
    },
  }
}
