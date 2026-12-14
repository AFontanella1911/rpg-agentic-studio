# Integration strategy

## RPG Maker MZ
[004](../specs/004-mz-mcp-integration/spec.md) tests [Redseb/rpgmaker-mz-mcp](https://github.com/Redseb/rpgmaker-mz-mcp) 1.4.0 in disposable projects only. Review implementation, permissions, license and version before authorizing installation. Pin the tested revision. Use one writer and one server on a disposable MZ project; keep paths and credentials local.

Probe in order: read project → preview a scoped map/event change → inspect diff → apply → validate references → render → run scripted interaction → restore baseline. Record the actual commands, versions, screenshots and errors. Stop on unexpected writes or missing capabilities. If live playtesting fails, report it as unverified, not as a successful render.

## Plugins and packs
Check native MZ first, then reusable packages, then custom work. Record source, version, cost, terms, dependencies, load order, compatibility and removal procedure. Ask before spending or installation. Test on a copy before adoption. For CTB, verify turn preview and action timing before layering custom d20 mechanics. Keep purchased files outside this public repo.
