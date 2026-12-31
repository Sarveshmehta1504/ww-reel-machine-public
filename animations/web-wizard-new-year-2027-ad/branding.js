const mark = new Image()
mark.src = '/maps/logo.png'

export async function logoReady() {
  await mark.decode()
  if (mark.naturalWidth !== 1080 || mark.naturalHeight !== 1080) {
    throw Error('Expected the original 1080 px Web Wizard logo')
  }
}

// Omit only the surrounding transparent margins; preserve full wordmark, symbol and TM.
export function logo(c, x, y, width) {
  const h = (width * 270) / 1020
  c.save()
  c.imageSmoothingQuality = 'high'
  c.drawImage(mark, 30, 410, 1020, 270, x - width / 2, y - h / 2, width, h)
  c.restore()
}

export function headerMark(c, x, y, width) {
  c.save()
  c.shadowBlur = 16
  c.shadowColor = '#040618'
  logo(c, x, y, width)
  c.restore()
}
