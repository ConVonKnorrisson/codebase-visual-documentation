// Render trusted local Vega-Lite specs. Block external data loading and image marks.
import {readFile, writeFile} from 'node:fs/promises';
import {compile} from 'vega-lite';
import {View, parse, loader} from 'vega';

const [source, output] = process.argv.slice(2);
if (!source || !output) throw Error('Usage: node chart.mjs data.vl.json output.svg');
const spec = JSON.parse(await readFile(source, 'utf8'));
function verify(value) {
  if (value === null || typeof value !== 'object') return;
  if ('url' in value || 'href' in value || value.type === 'image' || value.mark === 'image')
    throw Error('Use inline data without URLs, links or image marks');
  Object.values(value).forEach(verify);
}
verify(spec);
const runtime = compile(spec).spec;
verify(runtime);
const deny = async () => { throw Error('External resources disabled'); };
const view = new View(parse(runtime), {
  renderer: 'none', loader: Object.assign(loader(), {load: deny, sanitize: deny})
});
try {
  const svg = await view.toSVG();
  await writeFile(output, svg, {flag: 'wx'});
} finally {
  view.finalize();
}
