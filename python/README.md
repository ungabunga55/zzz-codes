# zzz-codes

Zenless Zone Zero (ZZZ) redemption codes for Python.

A small client for the free [zenlesscodes.com](https://zenlesscodes.com) API, with no dependencies beyond the standard library: every active code with its rewards, Polychrome amount, first-seen date and server limits, plus an archive of expired codes. The API needs no key and is rebuilt every 15 minutes (every 5 minutes around livestreams).

## Install

```bash
pip install zzz-codes
```

## Use

```python
import zzz_codes

for c in zzz_codes.get_active_codes():
    print(c.code, c.rewards, c.redeem_url)

# Only codes that work on one server
europe = zzz_codes.get_active_codes("Europe")

# Everything at once
data = zzz_codes.get_codes()
print(len(data.active), len(data.expired), data.total_polychromes, data.updated_at)
```

Each active code is a frozen dataclass:

| Field | Example | Meaning |
|---|---|---|
| `code` | `"RETURN2ZZZ"` | The code |
| `rewards` | `"Polychrome ×60, Denny ×6,666"` | What it gives |
| `polychromes` | `60` | Polychrome amount |
| `discovered_date` | `"2026-12-04"` | The day it was first seen |
| `expires_at` | `None` | End time, when a source states one |
| `regions` | `()` or `("America",)` | Servers it is limited to; empty means every server |
| `verified` | `Verified(at=..., server="Europe")` | Set when it was test-redeemed on a real account |
| `sources` | `("source1", "source2")` | Which of the site's sources list it |
| `redeem_url` | `"https://zenless.hoyoverse.com/redemption?code=RETURN2ZZZ"` | Official redemption page with the code filled in |

Expired codes have `code`, `rewards`, `polychromes`, `discovered_date`, `expired_date` and `sources`. A date no source knows is `None`.

## Command line

```bash
zzz-codes
zzz-codes --region Europe
zzz-codes --json
zzz-codes --expired
```

## Caching

The API asks clients to check at most once every few minutes, so answers are reused for 5 minutes. Pass `max_age=0` to always fetch, or call `zzz_codes.clear_cache()`.

## Data and license

The code is MIT licensed. The data comes from [zenlesscodes.com](https://zenlesscodes.com) and is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): if you show it, credit zenlesscodes.com with a link.

Unofficial fan project, not affiliated with HoYoverse.
