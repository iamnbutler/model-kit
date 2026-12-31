// Read the original compressed bytes. Re-encoding the GPU image would lose
// precision, colour profiles and the straight alpha of the fabric artwork.
export async function textureMaps(parser, material) {
  const { materials, textures, images } = parser.json
  const definition = materials[parser.associations.get(material)?.materials ?? 0]
  const pbr = definition.pbrMetallicRoughness
  const maps = new Map()
  function use(slot, map, name, filename, channel) {
    if (!slot || !map) return
    const index = textures[slot.index].source
    const image = images[index]
    if (image?.bufferView == null || !['image/png', 'image/jpeg', 'image/webp'].includes(image.mimeType)) return
    if (!maps.has(index)) maps.set(index, { image, names: [], parts: [], channels: [], size: map.image })
    const record = maps.get(index)
    record.names.push(name)
    record.parts.push(filename)
    if (channel) record.channels.push(channel)
  }
  use(pbr?.baseColorTexture, material.map, 'Base color', 'base-color')
  use(definition.normalTexture, material.normalMap, 'Normal', 'normal')
  use(definition.occlusionTexture, material.aoMap, 'Occlusion', 'occlusion', 'R')
  use(pbr?.metallicRoughnessTexture, material.roughnessMap, 'Roughness', 'roughness', 'G')
  use(pbr?.metallicRoughnessTexture, material.metalnessMap, 'Metallic', 'metallic', 'B')
  return Promise.all(Array.from(maps.values(), async ({ image, names, parts, channels, size }) => {
    const bytes = await parser.getDependency('bufferView', image.bufferView)
    const type = image.mimeType
    return {
      blob: new Blob([bytes], { type }),
      name: names.join(' · '),
      channels: channels.join(''),
      filename: parts.join('-') + '.' + (type === 'image/jpeg' ? 'jpg' : type.slice(6)),
      dimensions: size.width + ' × ' + size.height,
    }
  }))
}

// Weight by coverage so empty space in a scalloped edge can't turn an
// ivory thread dark. Pick a contrasting, neutral lining once per colourway.
export function liningColor(material) {
  if (!material.transparent) return 0x86848a
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 16
  const ctx = canvas.getContext('2d')
  ctx.drawImage(material.map.image, 0, 0, 16, 16)
  const { data } = ctx.getImageData(0, 0, 16, 16)
  let light = 0
  for (let i = 0; i < data.length; i += 4) {
    light += data[i + 3] * (0.21 * data[i] + 0.72 * data[i + 1] + 0.07 * data[i + 2] - 200)
  }
  return light > 0 ? 0x65646b : 0xc5c3bf
}

// The downloaded GLB is one physical repeat. Build the display mesh in its
// units and borrow its material maps, including normal, roughness and alpha.
// Switching shapes must never dispose a texture owned by the source file.
export function swatch(T, file, shape, repeats) {
  const [source, original] = file.meshes[0]
  const material = original.clone()
  // A metalness texture can contain almost entirely nonmetallic pixels,
  // even with a factor of one. Avoid the solid metal studio boost.
  if (material.envMap) material.envMapIntensity = 0.7
  const { x: width, y, z } = file.stats.size
  const height = Math.max(y, z)
  const band = file.band
  const rows = band ? 1 : repeats
  const span = repeats * width
  const radius = span / Math.PI
  const root = new T.Group()
  const solid = band || material.transparent || material.alphaTest > 0
  const backed = shape !== 'flat' && solid
  // A tile with solid sides has a single usable front map. Wrap only
  // one-sided relief sheets, whose separate boards carry their own UVs.
  const normals = source.geometry.attributes.normal
  let relief = file.stats.triangles > 2
  for (let i = 0; relief && i < normals?.count; i++) {
    if ((z > y ? normals.getY(i) : normals.getZ(i)) < 0) relief = false
  }
  const face = () => {
    const geometry = source.geometry.clone()
    if (z > y) geometry.rotateX(Math.PI / 2)
    if (!relief) geometry.center()
    return geometry
  }
  function add(geometry, finish = material) {
    const mesh = new T.Mesh(geometry, finish)
    root.add(mesh)
    return mesh
  }
  function box(size, bevel) {
    return new T.RoundedBoxGeometry(size, size, size, bevel ? 4 : 1, bevel ? size * 0.036 : 0)
  }
  if (backed || (shape === 'flat' && material.transparent)) {
    // A neutral lining shows both dark thread and light lace. A trim only
    // covers the equator, leaving the rest of the form untextured.
    const lining = new T.MeshStandardMaterial({ color: file.lining, roughness: 0.86, side: T.DoubleSide })
    if (shape === 'sphere') add(new T.SphereGeometry(radius * 0.997, 128, 64), lining)
    if (shape === 'cube') add(box(span * 0.998, !band), lining)
    if (shape === 'flat') add(new T.PlaneGeometry(span, height * rows), lining)
  }

  if (shape === 'flat' || (shape === 'cube' && (relief || band))) {
    // Use the actual swatch for the flat view, including any board joints.
    material.side = T.DoubleSide
    const tile = face()
    const panel = new T.Group()
    for (let i = 0; i < repeats; i++) {
      for (let j = 0; j < rows; j++) {
        const mesh = new T.Mesh(tile, material)
        mesh.position.set(width * (i + 0.5 - repeats / 2), height * (j + 0.5 - rows / 2), 0)
        panel.add(mesh)
      }
    }
    if (shape === 'flat') {
      if (material.transparent) {
        panel.position.z = span * 0.001
        const back = panel.clone()
        back.rotation.y = Math.PI
        back.position.z *= -1
        root.add(back)
      }
      root.add(panel)
    } else {
      for (let i = 0; i < (band ? 4 : 6); i++) {
        const side = panel.clone()
        if (i < 4) side.rotation.y = i * Math.PI / 2
        else side.rotation.x = (i === 4 ? 1 : -1) * Math.PI / 2
        side.translateZ(span / 2)
        root.add(side)
      }
    }
  } else {
    // New UVs use derivative tangents. Apply the same glTF convention as
    // GLTFLoader uses for a mesh supplied without an explicit tangent frame.
    if (source.geometry.attributes.tangent && material.normalMap) material.normalScale.y *= -1
    if (relief) {
      for (let j = 0; j < rows; j++) {
        const tile = bend(T, face().translate(0, height * (j + 0.5 - rows / 2), 0), radius)
        for (let i = 0; i < repeats * 2; i++) add(tile).rotation.y = Math.PI * i / repeats
      }
    } else {
      material.vertexColors = false
      const angle = band ? height / radius : Math.PI
      const sphere = shape === 'sphere'
      const geometry = sphere
        ? new T.SphereGeometry(radius, 128, 64, -Math.PI / 2, 2 * Math.PI, (Math.PI - angle) / 2, angle)
        : box(span, true)
      const { uv } = geometry.attributes
      for (let i = 0; i < uv.count; i++) {
        const u = sphere ? (uv.getX(i) - 0.5) * 2 * repeats + 0.5 : uv.getX(i) * repeats
        uv.setXY(i, u, (1 - uv.getY(i)) * (band ? 1 : span / height))
      }
      add(geometry)
    }
  }
  const preview = shape === 'cube' ? { azimuth: 31, elevation: 23 }
    : { azimuth: 0, elevation: shape === 'sphere' ? 9 : 0 }
  return { root, preview }
}

// Some surfaces model the relief and use different texture coordinates per
// board. Bending the coloured triangles keeps those joints and grain offsets.
function bend(T, geometry, radius) {
  const color = geometry.attributes.color
  if (color) {
    const rgb = []
    for (let i = 0; i < color.count; i++) rgb.push(color.getX(i), color.getY(i), color.getZ(i))
    geometry.setAttribute('color', new T.Float32BufferAttribute(rgb, 3))
  }
  const curved = new T.TessellateModifier(radius * 0.1, 12).modify(geometry)
  const { position, normal } = curved.attributes
  const point = new T.Vector3()
  for (let i = 0; i < position.count; i++) {
    const az = position.getX(i) / radius
    const el = Math.PI / 2 - position.getY(i) / radius
    point.setFromSphericalCoords(1, el, az)
    normal.setXYZ(i, point.x, point.y, point.z)
    point.multiplyScalar(radius + position.getZ(i))
    position.setXYZ(i, point.x, point.y, point.z)
  }
  return curved
}
