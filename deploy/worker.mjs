import { createRemoteJWKSet, jwtVerify } from 'jose'

const repository = 'iamnbutler/model-kit'
const branch = 'refs/heads/main'
const workflow = repository + '/.github/workflows/gallery.yml@' + branch
const issuer = 'https://token.actions.githubusercontent.com'
const keys = createRemoteJWKSet(new URL(issuer + '/.well-known/jwks'))
const audience = 'https://model-kit.nate.rip/_publish'
const current = 'gallery/current.json'
const blocks = 'gallery/blocks/'
const blockSize = 32 * 1024 * 1024
const hash = /^[0-9a-f]{64}$/

const reply = (status, body = null, headers = {}) =>
  new Response(body, { status, headers: { 'Cache-Control': 'no-store', ...headers } })

export async function identity(request, keySet = keys) {
  const token = /^Bearer (\S+)$/.exec(request.headers.get('Authorization') || '')?.[1]
  if (!token) return
  const { payload: p } = await jwtVerify(token, keySet, {
    issuer, audience, algorithms: ['RS256'], requiredClaims: ['exp', 'iat', 'sub'],
  })
  if (p.repository === repository && p.repository_id === '1510466233' &&
      p.repository_visibility === 'public' && p.event_name === 'push' && p.ref === branch &&
      p.workflow_ref === workflow && p.workflow_sha === p.sha &&
      (!p.job_workflow_ref || p.job_workflow_ref === workflow) && /^[0-9a-f]{40}$/.test(p.sha)) {
    return p.sha
  }
}

// A warm isolate only checks the ETag. No per-image map download or TTL during a switch.
let cached, archive
async function snapshot(bucket) {
  const last = cached
  const object = await bucket.get(current, last && { onlyIf: { etagDoesNotMatch: last.etag } })
  if (!object) return { sha: null, files: {} }
  if (!object.body) return last
  cached = { ...await object.json(), etag: object.etag }
  return cached
}

async function inventory(bucket) {
  const objects = new Map()
  let cursor
  do {
    const page = await bucket.list({ prefix: blocks, cursor })
    for (const { key, size } of page.objects) objects.set(key.slice(blocks.length), size)
    cursor = page.truncated ? page.cursor : undefined
  } while (cursor)
  return objects
}

function complete(files, objects) {
  if (!['/index.html', '/catalog.json', '/featured.json', '/downloads/model-kit.zip']
    .every(path => files[path]?.[1] > 0)) return false
  return Object.values(files).every(([digest, size, offset, ...parts]) =>
    hash.test(digest) && Number.isSafeInteger(size) && size >= 0 &&
    Number.isSafeInteger(offset) && offset >= 0 && offset < blockSize &&
    parts.length === Math.max(1, Math.ceil((size + offset) / blockSize)) &&
    parts.every((key, i) => hash.test(key) &&
      objects.get(key) >= Math.min(blockSize, size + offset - i * blockSize)))
}

export async function publish(request, bucket, sha) {
  const path = new URL(request.url).pathname
  const key = path.slice('/_publish/'.length)
  if (request.method === 'PUT' && hash.test(key)) {
    await bucket.put(blocks + key, request.body, { sha256: key })
    return reply(204)
  }
  if (path !== '/_publish') return reply(404)
  const old = await snapshot(bucket)
  if (request.method === 'GET') {
    const available = await inventory(bucket)
    return Response.json({ sha: old.sha, files: old.files, blocks: [...available.keys()] }, { headers: { 'Cache-Control': 'no-store' } })
  }
  if (request.method !== 'POST') return reply(405)

  const next = await request.json()
  if (next.sha !== sha) return reply(403)
  if (old.sha === sha) return reply(200, 'Already published')
  if (next.base !== old.sha) return reply(409)
  const objects = await inventory(bucket)
  if (!complete(next.files, objects)) return reply(400)

  // The only mutable key. An overlapping run cannot replace a newer snapshot.
  const onlyIf = old.etag ? { etagMatches: old.etag } : new Headers({ 'If-None-Match': '*' })
  if (!await bucket.put(current, JSON.stringify({ sha, files: next.files }), { onlyIf })) return reply(409)

  // Serialized publishers retain the previous blocks for downloads in flight.
  for (const files of [old.files, next.files]) {
    for (const entry of Object.values(files)) for (const part of entry.slice(3)) objects.delete(part)
  }
  const unused = [...objects.keys()].filter(key => hash.test(key)).map(key => blocks + key)
  while (unused.length) await bucket.delete(unused.splice(0, 1000))
  return reply(200, 'Published')
}

const types = {
  html: 'text/html; charset=utf-8', css: 'text/css; charset=utf-8',
  js: 'text/javascript; charset=utf-8', json: 'application/json; charset=utf-8',
  webp: 'image/webp', glb: 'model/gltf-binary', zip: 'application/zip',
  md: 'text/markdown; charset=utf-8', txt: 'text/plain; charset=utf-8',
}

// Only read the requested range, even across block boundaries in the full ZIP.
async function read(bucket, parts, offset, length, legacy) {
  const get = (part, offset, length) =>
    bucket.get(legacy ? part : blocks + part, { range: { offset, length } })
  if (!length) return null
  if (parts.length === 1) return (await get(parts[0], offset, length)).body
  const { readable, writable } = new FixedLengthStream(length)
  async function stream() {
    while (length > 0) {
      const start = offset % blockSize
      const count = Math.min(length, blockSize - start)
      const object = await get(parts[Math.floor(offset / blockSize)], start, count)
      await object.body.pipeTo(writable, { preventClose: true })
      offset += count
      length -= count
    }
    await writable.close()
  }
  stream().catch(error => writable.abort(error))
  return readable
}

async function file(request, bucket, path, [digest, size, offset, ...parts], legacy) {
  const type = path.split('.').pop()
  const etag = '"' + digest + '"'
  const headers = {
    'Content-Type': types[type] || 'application/octet-stream',
    'Cache-Control': 'public, no-cache, must-revalidate',
    'Referrer-Policy': 'no-referrer',
    'X-Content-Type-Options': 'nosniff',
    'Accept-Ranges': 'bytes',
    ETag: etag,
  }
  if (['html', 'zip', 'glb', 'webp'].includes(type)) headers['Cache-Control'] += ', no-transform'
  if (type === 'zip') headers['Content-Disposition'] = 'attachment'
  const match = (name, weak) => request.headers.get(name)?.split(',').some(value => {
    const tag = value.trim()
    return tag === '*' || tag === etag || (weak && tag === 'W/' + etag)
  })
  if (request.headers.has('If-Match') && !match('If-Match')) return reply(412)
  if (match('If-None-Match', true)) return reply(304, null, headers)
  const condition = request.headers.get('If-Range')
  const range = /^bytes=(\d*)-(\d*)$/i.exec(request.headers.get('Range') || '')
  let start = 0, end = size - 1, status = 200
  if (request.method === 'GET' && range && (range[1] || range[2]) && (!condition || condition === etag)) {
    start = range[1] ? Number(range[1]) : Math.max(size - Number(range[2]), 0)
    if (range[1] && range[2]) end = Math.min(end, Number(range[2]))
    if (start > end) return reply(416, null, { 'Content-Range': 'bytes */' + size })
    headers['Content-Range'] = 'bytes ' + start + '-' + end + '/' + size
    status = 206
  }
  const length = end - start + 1
  headers['Content-Length'] = length
  const body = request.method === 'HEAD' ? null : await read(bucket, parts, offset + start, length, legacy)
  return new Response(body, { status, headers })
}

export default {
  async fetch(request, { ARCHIVES: bucket }) {
    let path = new URL(request.url).pathname
    if (path === '/_publish' || path.startsWith('/_publish/')) {
      const sha = await identity(request).catch(() => null)
      return sha ? publish(request, bucket, sha) : reply(401)
    }
    if (request.method !== 'GET' && request.method !== 'HEAD') return reply(405, null, { Allow: 'GET, HEAD' })
    if (path === '/') path = '/index.html'
    const { sha, files } = await snapshot(bucket)
    if (path === '/version.json' && sha) {
      return reply(200, request.method === 'HEAD' ? null : JSON.stringify({ sha }), { 'Content-Type': 'application/json' })
    }
    if (files[path]) return file(request, bucket, path, files[path], false)
    // Preserve the previous public downloads and thumbnails outside automatic cleanup.
    if (!sha || path === '/manifest.json' || /^\/(packs\/[a-f0-9]{64}\.zip|downloads\/model-kit-[\w.-]+\.zip|kit\/previews\/[^/]+\.webp)$/.test(path)) {
      archive ??= await (await bucket.get('gallery/archive/index.json')).json()
      if (archive[path]) return file(request, bucket, path, archive[path], true)
    }
    return reply(404)
  },
}
