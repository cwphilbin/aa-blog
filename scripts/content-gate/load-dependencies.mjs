// The gate installs its pinned tools here, independently of Astro or video tools.
import {createRequire,registerHooks} from 'node:module';
const require=createRequire(new URL('./package.json',import.meta.url));
const tldts=require.resolve('tldts');
registerHooks({resolve(specifier,context,nextResolve){
  return nextResolve(specifier==='tldts'?tldts:specifier,context);
}});
