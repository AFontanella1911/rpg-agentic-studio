# Synthetic design walkthroughs

These are Studio review cases. They use fictional inputs and require no project changes. Use the [engineering procedure](../../distribution/.agents/skills/game-engineering/SKILL.md) with the existing task plan.

## AC2 — Local change

A sign shows its inscription once and a short reminder on later visits. A global message handler would affect unrelated events. Keep both lines in the sign event and use its self switch with a higher reminder page. Confirm the first read, the repeat and a different sign. A later punctuation edit changes only the relevant text and needs a line-fit check, with no architecture entry.

## AC3 — Repeated rendering

A fixed-camera showroom already owns a background renderer. A second fixed-camera room uses the same loading, positioning and disposal sequence with different art and anchors. It also needs a one-off reflection.

Copying the plugin would register a second hook and duplicate every later fix. Reuse the current renderer with a small local lookup of art and anchor by opted-in map. Keep the reflection in a separate effect owned by the second room. Check the original room before and after the visit and confirm one reflection on return. A third compatible room adds one entry. A scrolling room needs world-space positioning and camera updates. Keep its native renderer until a shared coordinate contract is demonstrated. Seek approval if extracting the shared renderer exceeds the assigned scope.

## AC4 — Broken fallback

Consider a replacement message method that sets a fixed portrait and never calls its predecessor. Two independent failures follow. An alternate speaker inherits the portrait, and the previous plugin loses its side effects and return value even on unrelated maps.

Check registry order and wrap the existing method once. Preserve the receiver, arguments and result, and change only the wrapper's own overlay. Clear that overlay on speaker change or exit. For the synthetic probe the predecessor returns a sentinel and counts calls.

| Visit | Expected custom overlay | Expected predecessor calls per visit |
|---|---|---|
| Opted-in map, speaker A | A | 1 |
| Same map, speaker B | None | 1 |
| Unaffected map, speaker A | None | 1 |
| Return to first map, speaker A | A once | 1 |

A local Node probe of these four synthetic calls found two wrong portraits, zero predecessor calls and four lost results with the replacement. The corrected wrapper produced four calls, four preserved results and no wrong portraits. Real MZ timing, plugin combinations and visible cleanup remain unverified.

## AC5 — Example game-owned decision

**Access permission.** A second map must recognize the permit granted by a clerk. The clerk owns the grant. Both gates read one named project switch after checking the ID is free. The clerk's local greeting stays on a self switch. Keep the grant across transfers and saves until explicit revocation.

**Compatibility.** A new game starts without permission. For existing saves, check whether a previous local flag already recorded a grant. If it did, propose a one-time migration and wait for approval. Do not silently revoke an existing permit or infer a grant from the greeting.

**Regression route.** Check both gates before and after the grant. Transfer back and reload. An unrelated gate must be unchanged. Test earlier saves with and without a grant before claiming compatibility.
