#!/usr/bin/env node
// Git-hook setup for development installs only.
// `npm install --omit=dev` (package managers, Pi extension updates) skips
// devDependencies, so husky is absent and must not fail the install. Any
// failure from an installed husky is still propagated to npm.
import { spawnSync } from 'node:child_process'
import { dirname, join } from 'node:path'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)

let bin
try {
  bin = join(dirname(require.resolve('husky')), 'bin.js')
} catch (error) {
  if (error.code === 'MODULE_NOT_FOUND') {
    process.exit(0)
  }
  throw error
}

const { status, error } = spawnSync(process.execPath, [bin], { stdio: 'inherit' })
if (error) throw error
process.exit(status ?? 1)
