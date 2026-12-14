# zzz-codes

Zenless Zone Zero (ZZZ) redemption codes for Node.js, Deno, Bun and browsers.

A small, dependency-free client for the free [zenlesscodes.com](https://zenlesscodes.com) API: every active code with its rewards, Polychrome amount, first-seen date and server limits, plus an archive of expired codes. The API needs no key and is rebuilt every 15 minutes (every 5 minutes around livestreams).

## Install

```bash
npm install zzz-codes
```

## Use

```js
import { getActiveCodes, getCodes } from "zzz-codes";

const codes = await getActiveCodes();
for (const c of codes) {
  console.log(c.code, c.rewards, c.redeemUrl);
}

// Only codes that work on one server
const europe = await getActiveCodes({ region: "Europe" });

// Everything at once
const { active, expired, totalPolychromes, updatedAt } = await getCodes();
```

Each active code looks like this:

```js
{
  code: "RETURN2ZZZ",
  rewards: "Polychrome ×60, Denny ×6,666",
  polychromes: 60,
  discoveredDate: "2026-12-04",
  expiresAt: null,              // set when a source states an end time
  regions: [],                  // e.g. ["America"]; empty = every server
  verified: { at: "2026-12-13T08:21:51+00:00", server: "Europe" }, // test-redeemed on a real account, or null
  sources: ["source1", "source2"],
  redeemUrl: "https://zenless.hoyoverse.com/redemption?code=RETURN2ZZZ"
}
```

Expired codes have `code`, `rewards`, `polychromes`, `discoveredDate`, `expiredDate` and `sources`. A date no source knows is `null`.

## Command line

```bash
npx zzz-codes
npx zzz-codes --region Europe
npx zzz-codes --json
npx zzz-codes --expired
```

## Options

| Option | Default | Meaning |
|---|---|---|
| `maxAge` | `300000` (5 minutes) | How long an answer is reused before the API is asked again. `0` always fetches. |
| `region` | none | `getActiveCodes` only: leave out codes limited to other servers. |
| `fetch` | global `fetch` | Your own fetch implementation. |
| `signal` | none | An `AbortSignal`. |
| `url` | the public API | Another address, for tests. |

The API asks clients to check at most once every few minutes, which is why answers are cached. `clearCache()` forgets them.

## Data and license

The code is MIT licensed. The data comes from [zenlesscodes.com](https://zenlesscodes.com) and is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): if you show it, credit zenlesscodes.com with a link.

Unofficial fan project, not affiliated with HoYoverse.
