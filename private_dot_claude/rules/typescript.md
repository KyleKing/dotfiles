---
paths:
  - '**/*.ts'
  - '**/*.tsx'
  - '**/*.js'
  - '**/*.mjs'
  - '**/package.json'
  - '**/tsconfig.json'
  - '**/biome.json'
  - '**/biome.jsonc'
---

# TypeScript / JavaScript

The runtime is Node 26 with pnpm, running `.ts` files directly (type stripping).
No Deno, no Bun, no bundler, no front-end framework: vanilla ES modules and CSS, so pure
logic stays testable without a build step.
Erasable syntax only: no enums, namespaces, or constructor parameter properties.

## Settings that are already decided

`compilerOptions`: `strict: true`, `erasableSyntaxOnly: true`,
`allowImportingTsExtensions: true`,
`verbatimModuleSyntax: true`, `skipLibCheck: true`, `lib` includes `dom`.
Type checking is `tsc --noEmit`.

dprint formats: no semicolons, line width 120, indent width 2, spaces, prose wrap
preserved.
A Go repo using Biome for its JS (recipes) is the
exception: tabs, width 100, double quotes, semicolons always.
Follow the repo.

Relative imports carry the `.ts` extension.
Import aliases are `package.json` `imports`: `#src/*` to `./src/*`, `#shared/*` to
`./shared/*`.

## Two tools, one formatter

Biome lints with `"formatter": {"enabled": false}` because dprint owns formatting, and
`organizeImports: "off"` because dprint keeps
`module.sortImportDeclarations: "maintain"`.

Run Biome before assuming a change is clean, because the hook fails on its rules
(`useTemplate`, `noControlCharactersInRegex`).

Rules set to `error`: `noUnusedVariables`, `noUnusedImports`,
`noUnusedPrivateClassMembers`, `useConst`, `useImportType`.
`noExplicitAny` is off.

## Layout

Tests are colocated as `*_test.ts` next to their source; benches are `**/*_bench.ts` and
use `tinybench`.
`node --test` needs the globs passed explicitly.

Browser code lives in `web/lib/*.js` as plain ES modules importable by both the
browser and Node tests.
Keep pure logic there free of I/O so tests drive it without
a network.

Isomorphic code goes in `shared/` and is transpiled to `public/shared/` by
`scripts/build-shared.ts`.

## Testing

`node --test` with `node:test` and `node:assert/strict` for units, Playwright for e2e.
The e2e fixture fails
any test that produced a browser console error, so a console error is a test
failure, not noise.
