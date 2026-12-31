import assert from 'node:assert/strict'
import { test } from 'node:test'
import { generateKeyPair, SignJWT } from 'jose'
import worker, { identity, publish } from './worker.mjs'

const origin = 'https://model-kit.nate.rip'
const url = origin + '/_publish'
const sha = 'a'.repeat(40)

test('only a signed GitHub push to this public repository, workflow, branch and audience can publish', async () => {
  const { privateKey, publicKey } = await generateKeyPair('RS256')
  const claims = {
    iss: 'https://token.actions.githubusercontent.com', sub: 'repo:iamnbutler@1714999/model-kit@1510466233:ref:refs/heads/main',
    aud: url, repository: 'iamnbutler/model-kit', repository_id: '1510466233', repository_visibility: 'public',
    ref: 'refs/heads/main', event_name: 'push', sha, workflow_sha: sha,
    workflow_ref: 'iamnbutler/model-kit/.github/workflows/gallery.yml@refs/heads/main',
    exp: Math.floor(Date.now() / 1000) + 120,
  }
  async function verify(changes, key = publicKey) {
    const token = await new SignJWT({ ...claims, ...changes }).setProtectedHeader({ alg: 'RS256' })
      .setIssuedAt().sign(privateKey)
    const request = new Request(url, { headers: { Authorization: 'Bearer ' + token } })
    return identity(request, key).catch(() => null)
  }
  assert.equal(await verify({}), sha)
  assert.equal(await verify({}, (await generateKeyPair('RS256')).publicKey), null)
  for (const changes of [
    { ref: 'refs/heads/dev' }, { repository_id: '2' }, { repository: 'owner/copy' }, { workflow_ref: 'other' },
    { repository_visibility: 'private' }, { event_name: 'pull_request' }, { workflow_sha: 'b'.repeat(40) },
    { iss: 'other' }, { aud: 'other' }, { exp: 1 }, { job_workflow_ref: 'other' },
  ]) assert.ok(!await verify(changes))
  assert.equal((await worker.fetch(new Request(url), {})).status, 401)
})

test('a complete, current snapshot switches the version and files together', async () => {
  const key = '1'.repeat(64), newer = '2'.repeat(64), orphan = '3'.repeat(64)
  const prefix = 'gallery/blocks/'
  const objects = new Map([[prefix + key, 'hello'], [prefix + orphan, 'old'], ['sha256/old.zip', 'keep']])
  let etag, maps = 0
  const bucket = {
    async list({ prefix }) {
      return { objects: Array.from(objects.keys()).filter(k => k.startsWith(prefix))
        .map(key => ({ key, size: objects.get(key).length })) }
    },
    async put(key, data, { onlyIf }) {
      if (etag && onlyIf.etagMatches !== etag) return null
      objects.set(key, data)
      etag = JSON.parse(data).sha
      return { etag }
    },
    async get(key, { onlyIf, range } = {}) {
      assert.notEqual(key, 'gallery/archive/index.json')
      const data = objects.get(key)
      if (!data) return null
      if (onlyIf?.etagDoesNotMatch === etag) return { etag }
      if (range) return { body: data.slice(range.offset, range.offset + range.length) }
      return { body: data, etag, json: () => { maps++; return JSON.parse(data) } }
    },
    async delete(keys) { keys.forEach(k => objects.delete(k)) },
  }
  const get = (path, headers) => worker.fetch(new Request(origin + path, { headers }), { ARCHIVES: bucket })
  const post = (sha, base, block) => {
    const files = Object.fromEntries(['/index.html', '/catalog.json', '/featured.json', '/downloads/model-kit.zip',
      '/packs/lb-canal-houseboat/near.zip', '/kit/originals/lb-canal-houseboat/preview.webp']
      .map(path => [path, [block, 4, 1, block]]))
    const body = JSON.stringify({ sha, base, files })
    return publish(new Request(url, { method: 'POST', body }), bucket, sha)
  }
  assert.equal((await get('/')).status, 404)
  const next = 'b'.repeat(40)
  assert.equal((await post(sha, null, newer)).status, 400)
  assert.equal((await post(sha, null, key)).status, 200)
  assert.equal((await get('/')).headers.get('Content-Type'), 'text/html; charset=utf-8')
  assert.equal(await (await get('/')).text(), 'ello')
  for (const path of ['/manifest.json', '/packs/' + key + '.zip',
    '/downloads/model-kit-v1.zip', '/kit/previews/lb-canal-houseboat.webp']) {
    assert.equal((await get(path)).status, 404)
  }
  for (const path of ['/catalog.json', '/featured.json', '/packs/lb-canal-houseboat/near.zip',
    '/kit/originals/lb-canal-houseboat/preview.webp']) {
    assert.equal(await (await get(path)).text(), 'ello')
  }
  const manifest = await publish(new Request(url), bucket, sha)
  assert.equal(manifest.status, 200)
  assert.equal((await manifest.json()).sha, sha)
  const kit = await get('/downloads/model-kit.zip', { Range: 'bytes=1-2' })
  assert.equal(kit.status, 206)
  assert.equal(kit.headers.get('Content-Range'), 'bytes 1-2/4')
  assert.equal(await kit.text(), 'll')
  assert.equal((await get('/catalog.json', { 'If-None-Match': 'W/"' + key + '"' })).status, 304)
  assert.equal((await get('/catalog.json', { Range: 'bytes=7-' })).status, 416)
  assert.equal((await get('/gallery/current.json')).status, 404)
  assert.equal(maps, 1)
  assert.ok(!objects.has(prefix + orphan))
  assert.ok(objects.has('sha256/old.zip'))
  objects.set(prefix + newer, 'world')
  assert.deepEqual(await (await get('/version.json')).json(), { sha })
  assert.equal((await post(next, sha, newer)).status, 200)
  assert.equal((await post(sha, null, key)).status, 409)
  assert.deepEqual(await (await get('/version.json')).json(), { sha: next })
  assert.equal(await (await get('/')).text(), 'orld')
  assert.ok(objects.has(prefix + key))
})
