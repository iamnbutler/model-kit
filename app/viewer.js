// Browsing saved WebPs needs no WebGL. Both callers share the same module
// and re-check cancellation before touching the one rendering context.
let T, rad, clamp
const MIN_NEAR = 0.0035
async function loadThree(signal) {
  T ??= await import('./vendor/three.js')
  signal.throwIfAborted()
  rad = T.MathUtils.degToRad
  clamp = T.MathUtils.clamp
}

import { load } from './files.js'
import { liningColor, swatch, textureMaps } from './surfaces.js'

// State IDs are stable links. Only group explicitly related levels of the same pose.
export function stateVariants({ states = [] }) {
  const byId = new Map(states.map((state) => [state.id, state]))
  const grouped = new Set()
  const groups = states.map((high) => {
    const levels = [high]
    for (const id of high.lods || []) {
      const file = byId.get(id)
      if (!file?.url || file.animated !== high.animated) continue
      grouped.add(file)
      levels.push(file)
    }
    return levels
  })
  return groups.filter(([first]) => !grouped.has(first))
}

let renderer,
  environment,
  failed = false
function studio() {
  if (failed) throw new Error('WebGL 2 is unavailable. Check graphics support and reload the library.')
  if (!renderer) {
    try {
      renderer = new T.WebGLRenderer({ antialias: true, alpha: true })
    } catch {
      failed = true
      throw new Error('WebGL 2 is unavailable. Check graphics support and reload the library.')
    }
    renderer.toneMapping = T.NeutralToneMapping
    renderer.toneMappingExposure = 0.96
    const room = new T.RoomEnvironment()
    const pmrem = new T.PMREMGenerator(renderer)
    environment = pmrem.fromScene(room, 0.04, 0.1, 100, { size: 128 }).texture
    pmrem.dispose()
    room.dispose()
    renderer.shadowMap.enabled = true
  }
  if (renderer.getContext().isContextLost())
    throw new Error('Graphics interrupted. Reload to restore the preview.')
  return renderer
}

function lights() {
  const scene = new T.Scene()
  scene.environment = environment
  scene.environmentIntensity = 0.43
  const key = new T.DirectionalLight(0xfff3e6, 2.45)
  const rim = new T.DirectionalLight(0xe2eeff, 0.78)
  // Match the preview sun. Assets are fitted to a unit span, so a single
  // soft shadow map covers a teaspoon and a building at the same precision.
  key.position.set(-0.46, 0.92, 0.63).normalize().multiplyScalar(3)
  key.castShadow = true
  const shadow = key.shadow
  shadow.autoUpdate = false
  shadow.needsUpdate = true
  shadow.mapSize.set(1024, 1024)
  Object.assign(shadow.camera, { left: -0.9, right: 0.9, top: 0.9, bottom: -0.9, near: 1.9, far: 4.1 })
  shadow.camera.updateProjectionMatrix()
  shadow.normalBias = 0.0012
  shadow.bias = -0.00016
  shadow.radius = 2.1
  shadow.intensity = 0.74
  rim.position.set(2, 3, -5)
  scene.add(key, rim, new T.HemisphereLight(0xfffbf6, 0xdbcfc4, 0.75))
  return scene
}

function release(root, ownTextures = true) {
  const textures = new Set(),
    materials = new Set(),
    geometry = new Set()
  root.traverse((node) => {
    if (node.geometry) geometry.add(node.geometry)
    for (const mat of [].concat(node.material || [])) materials.add(mat)
    if (node.isSkinnedMesh) node.skeleton.dispose()
    if (node.isInstancedMesh) node.dispose()
  })
  for (const mat of materials) {
    if (ownTextures)
      for (const value of Object.values(mat)) if (value?.isTexture && value !== environment) textures.add(value)
    mat.dispose()
  }
  for (const map of textures) {
    map.dispose()
    map.source.data?.close?.()
  }
  for (const geom of geometry) geom.dispose()
}

// Measure actual transformed vertices, including distinct instances, instead
// of rotating each part's local bounding box. Ignore unused indexed vertices.
function vertices(root, visit) {
  const point = new T.Vector3(),
    instance = new T.Matrix4(),
    world = new T.Matrix4()
  root.updateMatrixWorld(true)
  root.traverseVisible((node) => {
    if (!node.isMesh) return
    const { index, attributes } = node.geometry
    const count = attributes.position.count
    const used = index && new Uint8Array(count)
    if (index) for (let i = 0; i < index.count; i++) used[index.getX(i)] = 1
    const instances = node.isInstancedMesh ? node.count : 1
    for (let j = 0; j < instances; j++) {
      world.copy(node.matrixWorld)
      if (node.isInstancedMesh) {
        node.getMatrixAt(j, instance)
        world.multiply(instance)
      }
      for (let i = 0; i < count; i++) {
        if (used && !used[i]) continue
        node.getVertexPosition(i, point)
        visit(point.applyMatrix4(world))
      }
    }
  })
}

// Fit past the rest pose of long rigid moving parts, such as a lifting gate.
// Sample extreme vertices in the part's own coordinates. This runs once when
// opening the model. It never starts the mixer or changes the rest dimensions.
function movingExtents(group, clips) {
  const samples = []
  const sampled = new Set()
  group.updateMatrixWorld(true)
  for (const clip of clips)
    for (const track of clip.tracks) {
      const [name, property] = track.name.split('.')
      if (property !== 'quaternion' && property !== 'position') continue
      const node = group.getObjectByName(name)
      if (!node || node.isBone || !node.parent || sampled.has(track.values)) continue
      sampled.add(track.values)
      const local = node.matrixWorld.clone().invert()
      const limits = new T.Box3()
      const points = new Map()
      vertices(node, (point) => {
        point.applyMatrix4(local)
        for (const axis of ['x', 'y', 'z']) {
          if (point[axis] < limits.min[axis]) points.set('-' + axis, point.clone())
          if (point[axis] > limits.max[axis]) points.set('+' + axis, point.clone())
        }
        limits.expandByPoint(point)
      })
      if (!points.size) continue
      const position = node.position.clone(),
        rotation = node.quaternion.clone()
      const transform = new T.Matrix4(),
        interpolate = track.createInterpolant()
      const value = property === 'quaternion' ? rotation : position
      const steps = Math.min(48, Math.max(12, track.times.length))
      for (let i = 0; i <= steps; i++) {
        value.fromArray(interpolate.evaluate((clip.duration * i) / steps))
        transform.compose(position, rotation, node.scale).premultiply(node.parent.matrixWorld)
        for (const point of points.values()) samples.push(point.clone().applyMatrix4(transform))
      }
    }
  return samples
}

// A character can be made of rigid pieces, skinned surfaces or both.
// Follow the travelling root only if it carries every piece and joint.
function rigRoot(asset, clips, category) {
  if (category !== 'Characters' && !asset.meshes.some(([mesh]) => mesh.isSkinnedMesh)) return null
  const parts = asset.meshes.flatMap(([mesh]) => mesh.isSkinnedMesh ? mesh.skeleton.bones : [mesh])
  const paths = new Set(clips.flatMap(clip => clip.tracks.map(track => track.name)))
  for (let node = parts[0]; node && node !== asset.group; node = node.parent) {
    if (paths.has(node.name + '.position') && parts.every(part => node.getObjectById(part.id))) return node
  }
  return null
}

// Fit just the selected motion. An in-place walk stays large even when another
// clip moves a full body width to the side. Restore the bind pose before drawing.
function posedExtents(group, mixer, clip) {
  const points = []
  const action = mixer.clipAction(clip).play()
  action.paused = true
  try {
    for (let i = 0; i <= 12; i++) {
      action.time = clip.duration * i / 12
      mixer.update(0)
      const box = new T.Box3()
      vertices(group, point => box.expandByPoint(point))
      for (const x of [box.min.x, box.max.x])
        for (const y of [box.min.y, box.max.y])
          for (const z of [box.min.z, box.max.z]) points.push(new T.Vector3(x, y, z))
    }
    return points
  } finally {
    action.stop()
    group.updateMatrixWorld(true)
  }
}

// Only cutouts need the colour map for shadows. The renderer shares its
// opaque depth material across files, including after a bitmap is closed.
function shadowMap(_renderer, _scene, _camera, _shadowCamera, _geometry, depth) {
  if (!depth.alphaTest) depth.map = null
}

function prepare(root, preview, bytes) {
  const materials = new Set(),
    meshes = []
  let triangles = 0
  root.traverse((node) => {
    if (node.isLight) node.visible = false
    if (!node.isMesh) return
    node.receiveShadow = true
    node.onBeforeShadow = shadowMap
    node.castShadow = [].concat(node.material).some(m => !m.isMeshBasicMaterial && (!m.transparent || m.alphaTest > 0))
    meshes.push([node, node.material])
    for (const mat of [].concat(node.material)) {
      materials.add(mat)
      // Give polished metal a brighter reflection. Keep diffuse paint at the studio level.
      if (mat.isMeshStandardMaterial && mat.metalness > 0 && !mat.envMap) {
        mat.envMap = environment
        mat.envMapIntensity = 0.43 + 1.45 * mat.metalness ** 1.5
      }
      if (mat.isMeshBasicMaterial) mat.toneMapped = false // KHR_materials_unlit
    }
    const { index, attributes } = node.geometry
    triangles += ((index?.count ?? attributes.position.count) / 3) * (node.isInstancedMesh ? node.count : 1)
  })
  const bounds = new T.Box3()
  vertices(root, (point) => bounds.expandByPoint(point))
  const size = bounds.getSize(new T.Vector3())
  const span = Math.max(size.x, size.y, size.z)
  if (!(span > 0 && Number.isFinite(span))) throw new Error('No measurable mesh in the default scene.')

  // Keep source units, axes and pivot intact. Only the display group is scaled.
  const group = new T.Group()
  group.add(root)
  group.scale.setScalar(1 / span)
  bounds.getCenter(group.position).multiplyScalar(-1 / span)
  const az = Number.isFinite(preview?.azimuth) ? preview.azimuth : size.z < span * 0.18 ? 14 : 31
  const el = Number.isFinite(preview?.elevation)
    ? preview.elevation
    : size.y < span * 0.27
      ? 48
      : size.y === span
        ? 16
        : 25
  const direction = new T.Vector3().setFromSphericalCoords(1, rad(90 - clamp(el, -89.99, 89.99)), rad(az))
  const stats = { size, bytes, triangles: Math.round(triangles), meshes: meshes.length, materials: materials.size }
  // At unit span the grid fades by radius 1.45, up to half a unit below the centre.
  const asset = { group, meshes, bounds, span, direction, stats, ground: (-0.5 * size.y) / span, radius: 1.6 }
  // Projection meshes may have wings hundreds of metres beyond the intended
  // camera. Their authored eye and target are given in the original metres.
  const xyz = (a) => Array.isArray(a) && a.length === 3 && a.every(Number.isFinite)
  if (xyz(preview?.position) && xyz(preview?.target)) {
    const display = (a) => new T.Vector3(...a).multiplyScalar(1 / span).add(group.position)
    const eye = display(preview.position),
      target = display(preview.target)
    const distance = eye.distanceTo(target)
    const fov = Number.isFinite(preview.fov) ? clamp(preview.fov, 5, 100) : 28
    if (distance > 0) asset.projection = { eye, target, fov, distance }
  }
  return asset
}

export async function readModel(model, signal) {
  await loadThree(signal)
  studio() // Set up the shared environment before preparing materials.
  const gltf = await load(model, signal, release)
  const byteLength = model.sizeBytes
  const dispose = () => gltf.scenes.forEach((scene) => release(scene))
  try {
    signal.throwIfAborted()
    const scenes = gltf.scenes.map((scene, i) => {
      const name = model.scenes?.[i]
      return typeof name === 'string' && name ? name : (scene.name || 'Scene ' + (i + 1)).replaceAll('_', ' ')
    })
    const index = gltf.scenes.indexOf(gltf.scene)
    const select = (i) => {
      const scene = gltf.scenes[i]
      scene.removeFromParent()
      const preview = model.scenePreviews?.[i] ?? model.preview
      return prepare(scene, preview, byteLength)
    }
    const file = { ...select(index), index, scenes, select, dispose, animations: gltf.animations }
    if (model.category === 'Materials' && gltf.parser && file.meshes.length === 1 && file.meshes[0][1].map) {
      const material = file.meshes[0][1]
      file.maps = await textureMaps(gltf.parser, material)
      file.band = material.map.wrapT === T.ClampToEdgeWrapping
      file.lining = liningColor(material)
      signal.throwIfAborted()
      file.sample = (shape, repeats) => {
        const { root, preview } = swatch(T, file, shape, repeats)
        const asset = prepare(root, preview, byteLength)
        asset.shape = shape
        return asset
      }
    }
    return file
  } catch (error) {
    dispose()
    throw error
  }
}

// States share a pivot, but some represent different parts (e.g. a gate and
// its crest). Keep one camera when at least half of each extent overlaps.
function aligned(a, b) {
  const overlap = a.clone().intersect(b).getSize(new T.Vector3())
  const size = a.getSize(new T.Vector3()).max(b.getSize(new T.Vector3()))
  return overlap.x >= size.x / 2 && overlap.y >= size.y / 2 && overlap.z >= size.z / 2
}

// Allow for extra reach in other states, such as ivy around a building.
// Use catalog bounds so only the selected file needs to be downloaded.
function stateExtents(model, asset) {
  if (!model.boundsMeters || !model.variants || model.variants.length < 2 || asset.projection) return []
  const bounds = ({ min, max }) => new T.Box3(new T.Vector3(...min), new T.Vector3(...max))
  const current = bounds(model.boundsMeters)
  const points = []
  for (const { id, boundsMeters: box } of model.states) {
    if (id === model.state || !box) continue
    const other = bounds(box)
    if (current.containsBox(other) || !aligned(current, other)) continue
    for (const x of [box.min[0], box.max[0]])
      for (const y of [box.min[1], box.max[1]])
        for (const z of [box.min[2], box.max[2]]) {
          const corner = new T.Vector3(x, y, z).multiplyScalar(1 / asset.span).add(asset.group.position)
          points.push(corner)
        }
  }
  return points
}

// For each camera axis, find a pair of enclosing frustum planes. The depth
// term keeps corners near the lens inside the picture even on very flat kits.
function frame(asset, camera, direction, fillX, fillY, authored = true) {
  if (authored && asset.projection) {
    const { eye, target, fov, distance } = asset.projection
    camera.position.copy(eye)
    camera.fov = fov
    camera.near = Math.min(MIN_NEAR, 0.015 * distance)
    camera.far = Math.max(60, eye.length() + 2)
    camera.lookAt(target)
    camera.updateProjectionMatrix()
    return target
  }
  camera.near = MIN_NEAR
  camera.far = 60
  const tx = Math.tan(rad(camera.fov / 2)) * camera.aspect * fillX
  const ty = Math.tan(rad(camera.fov / 2)) * fillY
  const z = direction.clone().normalize()
  const x = new T.Vector3().crossVectors(camera.up, z).normalize()
  const y = new T.Vector3().crossVectors(z, x)
  let left = Infinity,
    right = -Infinity,
    top = -Infinity,
    bottom = Infinity
  function include(point, marginX = 0, marginY = 0) {
    const px = point.dot(x),
      py = point.dot(y),
      depth = point.dot(z)
    left = Math.min(left, px - depth * tx + marginX)
    right = Math.max(right, px + depth * tx - marginX)
    bottom = Math.min(bottom, py - depth * ty + marginY)
    top = Math.max(top, py + depth * ty - marginY)
  }
  if (asset.tracking) {
    // Leave room for a growing droplet even if the clip is currently at impact.
    for (const axis of [x, y]) {
      include(axis)
      include(axis.clone().negate())
    }
  } else {
    vertices(asset.group, include)
    for (const point of asset.moving || []) include(point)
  }
  // Boxes include empty corners. Let them use the margin around the mesh.
  const marginX = (right - left) * (1 - fillX) / 2
  const marginY = (top - bottom) * (1 - fillY) / 2
  for (const corner of asset.extents || []) include(corner, marginX, marginY)
  const distance = Math.max(0.65, (right - left) / (2 * tx), (top - bottom) / (2 * ty))
  const target = x.multiplyScalar((left + right) / 2).addScaledVector(y, (top + bottom) / 2)
  camera.position.copy(target).addScaledVector(z, distance)
  camera.lookAt(target)
  camera.updateProjectionMatrix()
  return target
}

// A single depth pass from under the object grounds it without modifying any
// materials. Near the base, use a tight contact edge plus broader soft falloff.
function contact(scene, asset) {
  if (asset.projection) return { shadow: new T.Group(), dispose() {} }
  const floor = asset.ground
  const target = new T.WebGLRenderTarget(256, 256, {
    generateMipmaps: true,
    minFilter: T.LinearMipmapLinearFilter,
  })
  // A sample ball touches the floor at one point. Keep its shadow local
  // so a dark halo doesn't extend past the edge of a thumbnail.
  const camera = new T.OrthographicCamera(-0.8, 0.8, 0.8, -0.8, 0.001, asset.shape === 'sphere' ? 0.095 : 0.38)
  camera.position.set(0, floor - 0.003, 0)
  camera.up.set(0, 0, 1)
  camera.lookAt(0, 1, 0)
  const depth = new T.MeshDepthMaterial({ side: T.DoubleSide })
  scene.overrideMaterial = depth
  const shadows = renderer.shadowMap.enabled
  renderer.shadowMap.enabled = false
  renderer.setRenderTarget(target)
  try {
    renderer.render(scene, camera)
  } finally {
    renderer.shadowMap.enabled = shadows
    renderer.setRenderTarget(null)
    scene.overrideMaterial = null
    depth.dispose()
  }
  const shadow = new T.Mesh(
    new T.PlaneGeometry(1.6, 1.6),
    new T.ShaderMaterial({
      uniforms: { heights: { value: target.texture }, strength: { value: 1 } },
      transparent: true,
      depthWrite: false,
      vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = vec2(uv.x, 1.0 - uv.y);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
      fragmentShader: `
      varying vec2 vUv;
      uniform sampler2D heights;
      uniform float strength;
      float blur(float level) {
        float d = exp2(level) / 430.0;
        return 0.25 * (textureLod(heights, vUv + vec2(d,d), level).r
          + textureLod(heights, vUv + vec2(d,-d), level).r
          + textureLod(heights, vUv + vec2(-d,d), level).r
          + textureLod(heights, vUv - vec2(d,d), level).r);
      }
      void main() {
        float a = 0.29 * pow(blur(1.1), 3.0) + 0.28 * blur(2.8) + 0.19 * blur(4.3);
        gl_FragColor = vec4(.115, .09, .07, a * strength);
      }`,
    })
  )
  shadow.rotation.x = -Math.PI / 2
  shadow.position.y = floor - 0.001
  scene.add(shadow)
  return {
    shadow,
    dispose() {
      target.dispose()
      release(shadow)
    },
  }
}

function nice(metres) {
  const base = 10 ** Math.floor(Math.log10(metres))
  return [1, 2, 5, 10].find((n) => n * base >= metres) * base
}

export function measure(value) {
  const [factor, unit] = value >= 1 ? [1, 'm'] : value >= 0.01 ? [100, 'cm'] : [1000, 'mm']
  return Number((value * factor).toFixed(2)) + ' ' + unit
}

function makeGrid(asset) {
  const step = nice(asset.span / 12)
  const plane = new T.Mesh(
    new T.PlaneGeometry(6, 6),
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: T.DoubleSide,
      uniforms: { stepSize: { value: step / asset.span }, tint: { value: 0.18 } },
      vertexShader: `
      varying vec2 coords;
      void main() {
        coords = position.xy;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
      fragmentShader: `
      varying vec2 coords;
      uniform float stepSize;
      uniform float tint;
      void main() {
        vec2 p = coords / stepSize;
        vec2 grid = abs(fract(p - 0.5) - 0.5) / fwidth(p);
        float line = 1.0 - min(min(grid.x,grid.y), 1.0);
        float fade = 1.0 - smoothstep(0.5, 1.45, length(coords));
        gl_FragColor = vec4(vec3(tint), line * fade * .28);
      }`,
    })
  )
  plane.rotation.x = -Math.PI / 2
  // Anchor grid lines to the source pivot even when a state's centre moves.
  const spacing = step / asset.span
  plane.position.x = asset.group.position.x % spacing
  plane.position.z = asset.group.position.z % spacing
  plane.position.y = asset.ground - 0.0015
  plane.visible = false
  plane.renderOrder = -1
  return { plane, step }
}

// A missing still should never trigger a much larger model or recipe download.
export class PreviewQueue {
  constructor(root) {
    this.observer = new IntersectionObserver((entries) => {
      for (const { target, isIntersecting } of entries) {
        if (!isIntersecting) continue
        this.observer.unobserve(target)
        const image = target.querySelector('img')
        image.onload = () => { target.dataset.state = 'ready' }
        image.onerror = () => { target.dataset.state = 'error' }
        image.src = target.dataset.thumbnail
      }
    }, { root, rootMargin: '150px 0px' })
  }
  watch(el, model) {
    if (el.querySelector('img').getAttribute('src') === model.thumbnail && el.dataset.state !== 'error') return
    el.dataset.thumbnail = model.thumbnail
    this.observer.observe(el)
  }
  clear() {
    this.observer.disconnect()
  }
}

// Bind clips only inside the inspector. In particular, the first key may
// differ from the authored pose, so defer activating an action until input.
function animationPlayer(asset, animations, request, category, refit) {
  if (!animations.length) return null
  const root = asset.group.children[0]
  const nodes = new Set()
  root.traverse((node) => nodes.add(node.name || node.uuid))
  const clips = animations.filter(
    (clip) =>
      Number.isFinite(clip.duration) &&
      clip.duration > 0 &&
      clip.tracks.some((track) => nodes.has(track.name.split('.')[0]))
  )
  if (!clips.length) return null

  const mixer = new T.AnimationMixer(root)
  const pivot = rigRoot(asset, clips, category)
  const poses = new Map()
  function bounds(clip) {
    if (!poses.has(clip)) poses.set(clip, posedExtents(asset.group, mixer, clip))
    asset.moving = poses.get(clip)
    for (const point of asset.moving) asset.radius = Math.max(asset.radius, point.length())
  }
  if (pivot) {
    asset.rig = { pivot, start: pivot.getWorldPosition(new T.Vector3()), delta: new T.Vector3() }
    bounds(clips[0])
  } else {
    asset.moving = movingExtents(asset.group, clips)
    for (const point of asset.moving) asset.radius = Math.max(asset.radius, point.length())
  }
  // A single particle can travel hundreds of times its own length.
  // Track the particle at a readable scale, keeping its true motion in metres.
  if (category === 'Effects' && asset.meshes.length === 1 && asset.radius > 20) {
    const mesh = asset.meshes[0][0]
    asset.tracking = { mesh, start: mesh.getWorldPosition(new T.Vector3()), delta: new T.Vector3() }
  }
  let index = 0,
    action = null,
    playing = false,
    started = 0
  function sample(seconds) {
    // One clock for playback and scrubbing. Sampling a paused action also
    // lets us hold its exact last frame without wrapping to the first.
    if (!action) {
      action = mixer.clipAction(clips[index]).play()
      action.paused = true
    }
    action.time = clamp(seconds, 0, clips[index].duration)
    mixer.update(0)
    if (action.time >= clips[index].duration) playing = false
  }
  function restore() {
    playing = false
    action?.stop()
    action = null
  }
  return {
    names: clips.map((clip, i) => clip.name || 'Animation ' + (i + 1)),
    get index() {
      return index
    },
    get duration() {
      return clips[index].duration
    },
    get time() {
      return action?.time ?? 0
    },
    get playing() {
      return playing
    },
    get atRest() {
      return action === null
    },
    play(replay = false) {
      sample(replay || this.time >= this.duration ? 0 : this.time)
      started = performance.now() - this.time * 1000
      playing = true
      this.onChange?.(this)
      request()
    },
    pause() {
      playing = false
      this.onChange?.(this)
    },
    seek(seconds) {
      playing = false
      sample(seconds)
      this.onChange?.(this)
      request()
    },
    stop(next = index) {
      restore()
      if (pivot && index !== next) {
        bounds(clips[next])
        refit()
      }
      index = next
      this.onChange?.(this)
      request()
    },
    resetClock() {
      if (playing) started = performance.now() - this.time * 1000
    },
    tick(now) {
      if (!playing) return
      sample((now - started) / 1000)
      this.onChange?.(this)
    },
    dispose() {
      restore()
      mixer.uncacheRoot(root)
    },
  }
}

export function inspect(model, file, viewport, ruler, signal, previous, surface) {
  const gl = studio()
  let asset = file.sample ? file.sample(surface.shape, surface.repeats) : file,
    index = file.index,
    materialMode = 'material',
    authored = true
  asset.extents = file.sample ? [] : stateExtents(model, asset)
  const scene = lights()
  if (model.category === 'Effects' && asset.meshes.some(([, material]) => material.transmission > 0))
    scene.background = new T.Color(0x647887)
  const shadow = scene.children.find((light) => light.castShadow).shadow
  scene.add(asset.group)
  let floor = contact(scene, asset)
  let { plane, step } = makeGrid(asset)
  scene.add(plane)
  const clay = new T.MeshStandardMaterial({ color: 0xcabfb1, roughness: 0.82, side: T.DoubleSide })
  const wire = new T.MeshBasicMaterial({ color: 0x2c3337, wireframe: true, toneMapped: false, side: T.DoubleSide })
  plane.material.uniforms.tint.value = 0.18
  const camera = new T.PerspectiveCamera(28, 1, MIN_NEAR, 60)
  const canvas = gl.domElement
  canvas.tabIndex = 0
  canvas.setAttribute(
    'aria-label',
    model.name + '. Drag to orbit, scroll to zoom, Shift-drag to pan. Use Alt and arrows to orbit.'
  )
  if (canvas.parentNode !== viewport) viewport.replaceChildren(canvas)
  const controls = new T.OrbitControls(camera, canvas)
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)')
  const updateMotion = () => {
    controls.enableDamping = !reduceMotion.matches
  }
  reduceMotion.addEventListener('change', updateMotion, { signal })
  Object.assign(controls, {
    enableDamping: !reduceMotion.matches,
    dampingFactor: 0.17,
    rotateSpeed: 0.75,
    zoomSpeed: 0.85,
    zoomToCursor: true,
    maxTargetRadius: 0.94,
    minDistance: 0.12,
    maxDistance: 25,
    autoRotateSpeed: 1.6,
  })
  let raf,
    lastTime = 0,
    width = 0,
    height = 0,
    fitDistance = 0
  let player = animationPlayer(asset, file.animations, request, model.category, fit)
  // A fixed contact shadow stays at the impact point when the particle rises.
  if (asset.tracking) floor.shadow.visible = false
  let onScreen = true
  let shadowTime, shadowRest, shadowClip
  delete ruler.dataset.motion
  let scaleLabel, scaleWidth
  function request() {
    if (!raf && !signal.aborted && onScreen && !document.hidden) raf = requestAnimationFrame(render)
  }
  function visibility() {
    if (document.hidden || !onScreen) {
      cancelAnimationFrame(raf)
      raf = 0
    } else {
      player?.resetClock()
      lastTime = performance.now()
      request()
    }
  }
  document.addEventListener('visibilitychange', visibility, { signal })
  const visibilityObserver = new IntersectionObserver((entries) => {
    const visible = entries.at(-1).isIntersecting
    if (onScreen !== visible) {
      onScreen = visible
      visibility()
    }
  })
  visibilityObserver.observe(viewport)
  function render(now) {
    raf = 0
    player?.tick(now)
    controls.update(Math.min(0.06, (now - lastTime) / 1000))
    lastTime = now
    if (controls.autoRotate || player?.playing) request()
    // Camera motion leaves a directional light's shadow in the same place.
    if (
      player &&
      (shadowTime !== player.time || shadowRest !== player.atRest || shadowClip !== player.index)
    ) {
      shadowClip = player.index
      shadowTime = player.time
      shadowRest = player.atRest
      shadow.needsUpdate = true
      if (asset.rig && !asset.projection) {
        const { pivot, start, delta } = asset.rig
        pivot.getWorldPosition(delta).sub(start)
        floor.shadow.position.x = delta.x
        floor.shadow.position.z = delta.z
        floor.shadow.material.uniforms.strength.value = 1 - clamp(delta.y / 0.38, 0, 1)
      }
    }
    const distance = controls.getDistance()
    // A fixed close-up near plane wastes depth precision on distant trim.
    // Use half the empty space in front of the model, accounting for panning.
    if (!asset.projection) {
      const near = Math.max(MIN_NEAR, (distance - controls.target.length() - asset.radius) / 2)
      if (camera.near !== near) {
        camera.near = near
        camera.updateProjectionMatrix()
      }
    }
    const tracking = asset.tracking
    if (tracking) {
      const { mesh, start, delta } = tracking
      mesh.getWorldPosition(delta).sub(start)
      camera.position.add(delta)
      ruler.dataset.motion = 'Travel ' + measure(delta.length() * asset.span)
    }
    gl.render(scene, camera)
    if (tracking) camera.position.sub(tracking.delta)
    const perPixel = (2 * distance * asset.span * Math.tan(rad(camera.fov / 2))) / height
    const length = nice(perPixel * (width < 540 ? 26 : 41))
    if (scaleLabel !== length) {
      scaleLabel = length
      ruler.firstElementChild.textContent = measure(length)
    }
    const pixels = (length / perPixel).toFixed(1)
    if (pixels !== scaleWidth) {
      scaleWidth = pixels
      ruler.lastElementChild.style.width = pixels + 'px'
    }
  }
  function fit(reset) {
    authored = reset
    const damping = controls.enableDamping
    controls.enableDamping = false
    controls.update()
    const direction = reset ? asset.direction : camera.position.clone().sub(controls.target)
    const verticalFill = clamp(1 - 166 / height, 0.52, 0.77)
    camera.fov = 28
    controls.target.copy(frame(asset, camera, direction, 0.82, verticalFill, reset))
    fitDistance = controls.getDistance()
    controls.minDistance = Math.min(0.12, fitDistance * 0.08)
    controls.maxDistance = Math.max(25, fitDistance * 3)
    controls.maxTargetRadius = Math.max(0.94, controls.target.length() + 0.05)
    controls.update()
    controls.enableDamping = damping
    request()
  }
  function resize() {
    const w = viewport.clientWidth,
      h = viewport.clientHeight
    if (signal.aborted || !w || !h || (w === width && h === height)) return
    const first = !width
    width = w
    height = h
    const ratio = Math.min(2, window.devicePixelRatio, 2400 / Math.max(w, h))
    const pixelsX = Math.round(w * ratio),
      pixelsY = Math.round(h * ratio)
    if (canvas.width !== pixelsX || canvas.height !== pixelsY) gl.setSize(pixelsX, pixelsY, false)
    camera.aspect = w / h
    fit(first || Boolean(authored && asset.projection))
    if (first && previous) restore()
    // setSize clears the shared canvas. Draw before the browser can paint,
    // including when a playback bar changes the available height.
    cancelAnimationFrame(raf)
    render(performance.now())
  }
  function zoom(factor, event) {
    const before = controls.getDistance()
    const next = clamp(before / factor, controls.minDistance, controls.maxDistance)
    const forward = controls.target.clone().sub(camera.position).normalize()
    if (event) {
      const rect = canvas.getBoundingClientRect()
      const ray = new T.Vector3(
        (2 * (event.clientX - rect.left)) / width - 1,
        1 - (2 * (event.clientY - rect.top)) / height,
        0.5
      )
        .unproject(camera)
        .sub(camera.position)
        .normalize()
      controls.target.addScaledVector(ray.multiplyScalar(1 / ray.dot(forward)).sub(forward), before - next)
    }
    camera.position.copy(controls.target).addScaledVector(forward, -next)
    controls.update()
    request()
  }
  function orbit(horizontal, vertical) {
    const spherical = new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target))
    spherical.theta += horizontal * rad(10)
    spherical.phi = clamp(spherical.phi + vertical * rad(10), 0.001, Math.PI - 0.001)
    camera.position.setFromSpherical(spherical).add(controls.target)
    controls.update()
    request()
  }
  function mode(value) {
    materialMode = value
    for (const [node, original] of asset.meshes) {
      node.material = value === 'clay' ? clay : value === 'wire' ? wire : original
    }
    shadow.needsUpdate = true
    floor.shadow.visible = value !== 'wire' && !asset.tracking
    request()
  }
  function replace(choice, reset) {
    const visible = plane.visible,
      previousMode = materialMode
    player?.dispose()
    mode('material')
    scene.remove(asset.group, plane, floor.shadow)
    floor.dispose()
    release(plane)
    if (file.sample) release(asset.group, false)
    asset = choice
    player = animationPlayer(asset, file.animations, request, model.category, fit)
    scene.add(asset.group)
    floor = contact(scene, asset)
    const grid = makeGrid(asset)
    plane = grid.plane
    plane.material.uniforms.tint.value = 0.18
    step = grid.step
    plane.visible = visible
    scene.add(plane)
    mode(previousMode)
    // A different repeat count changes texel density on the same form.
    // Keep the user's exact zoom, target and angle for comparison.
    if (reset) fit(true)
  }
  function select(next) {
    if (next === index) return
    replace(file.select(next), true)
    index = next
  }
  function sample(shape, repeats) {
    if (!file.sample) return
    replace(file.sample(shape, repeats), shape !== surface.shape)
    surface = { shape, repeats }
  }
  function doubleClick(event) {
    if (controls.getDistance() < fitDistance * 0.9) fit(Boolean(asset.projection))
    else zoom(2, event)
  }
  function restore() {
    const sameLevels = model.levels?.length > 1 && previous.levels === model.levels
    if (asset.projection || sameLevels || aligned(previous.bounds, asset.bounds)) {
      // Each GLB is normalized to its own bounds. Carry the camera across
      // in the shared source coordinates so less trim won't shift a pan.
      const { target, span, fov } = previous
      const ratio = span / asset.span
      controls.target.copy(target).multiplyScalar(1 / asset.span).add(asset.group.position)
      camera.position.copy(controls.target).addScaledVector(previous.direction, ratio)
      camera.fov = fov
      camera.updateProjectionMatrix()
      fitDistance = previous.zoom * controls.getDistance()
      controls.maxTargetRadius = Math.max(controls.maxTargetRadius, controls.target.length())
      controls.update()
    } else {
      camera.position.copy(controls.target).add(previous.direction)
      fit(false)
      if (Math.abs(previous.zoom - 1) > 0.01) zoom(previous.zoom)
    }
    mode(previous.mode)
    plane.visible = previous.grid
    controls.autoRotate = previous.spin
  }
  const clip = previous?.clip
  if (player && clip && previous.levels === model.levels && player.names[clip.index] === clip.name) {
    player.stop(clip.index)
    if (!clip.atRest) player.seek(clip.time * (player.duration / clip.duration))
    if (clip.playing) player.play()
  }
  const observer = new ResizeObserver(resize)
  observer.observe(viewport)
  canvas.addEventListener('dblclick', doubleClick)
  controls.addEventListener('change', request)
  signal.addEventListener(
    'abort',
    () => {
      cancelAnimationFrame(raf)
      observer.disconnect()
      visibilityObserver.disconnect()
      canvas.removeEventListener('dblclick', doubleClick)
      controls.dispose()
      player?.dispose()
      mode('material')
      clay.dispose()
      wire.dispose()
      release(plane)
      floor.dispose()
      scene.children.forEach((child) => child.shadow?.dispose())
      if (file.sample) release(asset.group, false)
      file.dispose()
    },
    { once: true }
  )

  return {
    id: model.id,
    resize,
    fit,
    zoom,
    orbit,
    mode,
    select,
    sample,
    pose() {
      const paired = model.levels?.length > 1
      return {
        direction: camera.position.clone().sub(controls.target),
        zoom: fitDistance / controls.getDistance(),
        mode: materialMode,
        grid: plane.visible,
        spin: controls.autoRotate,
        levels: model.levels,
        bounds: asset.bounds,
        target: controls.target.clone().sub(asset.group.position).multiplyScalar(asset.span),
        span: asset.span,
        fov: camera.fov,
        clip: paired && player && {
          index: player.index,
          name: player.names[player.index],
          time: player.time,
          duration: player.duration,
          playing: player.playing,
          atRest: player.atRest,
        },
      }
    },
    scenes: file.scenes,
    get player() {
      return player
    },
    get index() {
      return index
    },
    get stats() {
      return file.sample ? file.stats : asset.stats
    },
    get step() {
      return measure(step)
    },
    grid(on) {
      plane.visible = on
      request()
    },
    spin(on) {
      controls.autoRotate = on
      request()
    },
  }
}
