let T

async function fetchFile(url, signal) {
  const response = await fetch(url, { signal, mode: 'same-origin', redirect: 'error' })
  if (!response.ok) throw Error('The file could not be opened. Try again.')
  return response
}

export async function jsonFile(url, signal) {
  return (await fetchFile(url, signal)).json()
}

async function loadGLB(model, signal) {
  const data = await (await fetchFile(model.url, signal)).arrayBuffer()
  signal.throwIfAborted()
  const manager = new T.LoadingManager()
  manager.setURLModifier((url) => {
    if (/^(blob:|data:)/.test(url)) return url
    throw Error('This viewer accepts only embedded resources.')
  })
  return new T.GLTFLoader(manager).parseAsync(data, '')
}

function place(part, instance) {
  const anchor = new T.Group()
  if (part.matrix) {
    anchor.matrix.fromArray(part.matrix)
    anchor.matrixAutoUpdate = false
  } else {
    if (part.translation) anchor.position.fromArray(part.translation)
    if (part.rotation) anchor.quaternion.fromArray(part.rotation)
    if (part.scale) anchor.scale.fromArray(part.scale)
  }
  anchor.add(instance)
  return anchor
}

// One load per exact component file, one transformed scene per placement.
// Namespacing the cloned nodes keeps animation bindings local to each copy.
export async function load(model, signal, release) {
  T ??= await import('./vendor/three.js')
  signal.throwIfAborted()
  if (!model.parts) return loadGLB(model, signal)
  const views = model.parts.map(model.resolvePart)
  const unique = new Map(views.map((view) => [view.url, view]))
  const files = new Map()
  const tasks = [...unique.values()].map(async (view) => {
    files.set(view.url, await loadGLB(view, signal))
  })
  const scene = new T.Group(), animations = []
  try {
    await Promise.all(tasks)
    signal.throwIfAborted()
    scene.name = model.name
    for (const [i, part] of model.parts.entries()) {
      const file = files.get(views[i].url)
      // Ordinary scene clones keep the original skeleton's bone references.
      const instance = file.parser.json.skins?.length ? T.cloneSkeleton(file.scene) : file.scene.clone()
      const prefix = 'part' + i + '_'
      instance.traverse((node) => { if (node.name) node.name = prefix + node.name })
      for (const clip of file.animations) {
        const copy = clip.clone()
        copy.name = views[i].name + ' · ' + clip.name
        for (const track of copy.tracks) track.name = prefix + track.name
        animations.push(copy)
      }
      scene.add(place(part, instance))
    }
    return { scene, scenes: [scene], animations }
  } catch (error) {
    await Promise.allSettled(tasks)
    for (const file of files.values()) release(file.scene)
    throw error
  }
}
