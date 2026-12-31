// Lo que usa el juego de three.js. Se empaqueta con: npx esbuild fuente/three.mjs --bundle --minify --format=esm --outfile=vendor/three.min.js
export * from 'three';
export {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';export {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
export {mergeGeometries,mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
