import type { TripPlan } from '@/types'

const palette = ['#4A90D9','#E8684A','#5AD8A6','#F6BD16','#B37FEB','#FF9845','#6DC8EC','#E86A9B']
export const dayColor = (day: number) => palette[day % palette.length]

type Point = { day: number, label: string, lng: number, lat: number }



const width = 784
const height = 480

function layout(points: Point[]) {
  const projected = points.map(({lng,lat}) => ({
    x: (lng + 180) / 360,
    y: (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2
  }))
  const horizontal = projected.map(point => point.x)
  const vertical = projected.map(point => point.y)
  const west = Math.min(...horizontal)
  const north = Math.min(...vertical)
  const spanX = Math.max(...horizontal) - west
  const spanY = Math.max(...vertical) - north
  const fit = Math.min((width-100)/spanX, (height-100)/spanY)
  const zoom = Math.max(0, Math.min(16, Math.floor(Math.log2(fit/256))))
  const world = 256 * 2 ** zoom
  const left = Math.round((west + spanX/2)*world - width/2)
  const top = Math.round((north + spanY/2)*world - height/2)
  const pixels = projected.map(point => ({ x: point.x*world-left, y: point.y*world-top }))
  return { left, top, zoom, pixels }
}

async function loadTile(column: number, row: number, zoom: number, amap: boolean) {
  for (const host of ['01','02']) {
    const image = new Image()
    image.crossOrigin = 'anonymous'
    image.src = amap
      ? `https://webrd${host}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x=${column}&y=${row}&z=${zoom}`
      : `https://tile.openstreetmap.org/${zoom}/${column}/${row}.png`
    let timer = 0
    try {
      await Promise.race([image.decode(), new Promise<never>((_,reject) => {
        timer = window.setTimeout(() => reject(new Error('Tile timeout')), 7000)
      })])
      return image
    } catch {
      image.removeAttribute('src')
    } finally {
      clearTimeout(timer)
    }
  }
  throw new Error(`Map tile unavailable (${zoom}/${column}/${row})`)
}

export async function drawRoute(plan: TripPlan, provider: string) {
  const points = plan.days.flatMap((day,index) => day.attractions.map((stop,order) => ({
    day:index, label:(index+1)+'-'+(order+1),
    lng:Number(stop.location?.longitude), lat:Number(stop.location?.latitude)
  }))).filter(({lat,lng}) => Math.abs(lat)<=85.0511 && Math.abs(lng)<=180 && (lat || lng))
  if (!points.length) throw new Error('Missing map coordinates')
  const canvas = document.createElement('canvas')
  canvas.width = width*2
  canvas.height = height*2
  const context = canvas.getContext('2d')!
  context.scale(2,2)
  const {left, top, zoom, pixels} = layout(points)
  const amap = provider === 'amap'
  const tiles: Promise<void>[] = []
  const count = 2 ** zoom
  for (let row=Math.max(0, Math.floor(top/256)); row<count && row*256<top+height; row++) {
    for (let column=Math.floor(left/256); column*256<left+width; column++) {
      tiles.push(loadTile((column+count)%count,row,zoom,amap).then(image => {
        context.drawImage(image,column*256-left,row*256-top,256,256)
      }))
    }
  }
  await Promise.all(tiles)
  const credit = amap ? '© 高德地图' : '© OpenStreetMap contributors'
  context.font = '12px sans-serif'
  const creditWidth = context.measureText(credit).width + 16
  context.fillStyle = '#ffffffed'
  context.fillRect(width-creditWidth,height-22,creditWidth,22)
  context.fillStyle = '#333'
  context.fillText(credit,width-creditWidth+8,height-7)
  context.font = 'bold 11px sans-serif'
  context.textAlign = 'center'
  context.textBaseline = 'middle'
  pixels.forEach((pixel,index) => {
    if (!index) return
    const previous = pixels[index-1]
    context.beginPath()
    context.moveTo(previous.x,previous.y)
    context.lineTo(pixel.x,pixel.y)
    context.setLineDash(points[index-1].day === points[index].day ? [] : [4,6])
    context.strokeStyle = '#ffffffcf'
    context.lineWidth = 6
    context.stroke()
    context.strokeStyle = dayColor(points[index].day)
    context.lineWidth = 3
    context.stroke()
  })
  context.setLineDash([])
  const labels: { x:number, y:number }[] = []
  pixels.forEach((anchor,index) => {
    const color = dayColor(points[index].day)
    let {x,y} = anchor
    for (let step=0; step<72; step++) {
      if (labels.every(label => Math.hypot(label.x-x,label.y-y)>=31)) break
      const radius = 34 + Math.floor(step/12)*31
      const nextX = anchor.x + radius*Math.cos(step*Math.PI/6)
      const nextY = anchor.y + radius*Math.sin(step*Math.PI/6)
      if (nextX>=21 && nextX<=width-21 && nextY>=21 && nextY<=height-42) {
        x = nextX
        y = nextY
      }
    }
    labels.push({x,y})
    context.strokeStyle = color
    context.lineWidth = 2
    context.beginPath()
    context.moveTo(anchor.x,anchor.y)
    context.lineTo(x,y)
    context.stroke()
    context.fillStyle = color
    context.beginPath()
    context.arc(anchor.x,anchor.y,4,0,Math.PI*2)
    context.fill()
    context.fillStyle = '#fff'
    context.beginPath()
    context.arc(x,y,14,0,Math.PI*2)
    context.fill()
    context.strokeStyle = dayColor(points[index].day)
    context.stroke()
    context.fillStyle = '#212121'
    context.fillText(points[index].label,x,y,24)
  })
  return canvas.toDataURL('image/png')
}
