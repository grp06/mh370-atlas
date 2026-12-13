import { readFileSync, writeFileSync } from 'node:fs'
const shipped = [
  'three',
  'lucide',
  '@fontsource-variable/manrope',
  '@fontsource-variable/newsreader',
  '@fontsource/ibm-plex-mono',
]
writeFileSync(
  'public/third-party.txt',
  shipped
    .map((name) => name + '\n\n' + readFileSync('node_modules/' + name + '/LICENSE', 'utf8').trim())
    .join('\n\n') + '\n'
)
