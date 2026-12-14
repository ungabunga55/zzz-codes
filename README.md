# zzz-codes

Clients for the free [zenlesscodes.com](https://zenlesscodes.com) API: every active and expired **Zenless Zone Zero** redemption code with its rewards, Polychrome amount, dates and server limits.

| Package | Install | Docs |
|---|---|---|
| JavaScript / TypeScript (Node.js, Deno, Bun, browsers) | `npm install zzz-codes` | [js/](js/) |
| Python | `pip install zzz-codes` | [python/](python/) |

Both are dependency-free, cache answers for 5 minutes (the API asks for at most one check every few minutes) and ship a `zzz-codes` command.

```js
import { getActiveCodes } from "zzz-codes";
console.log(await getActiveCodes({ region: "Europe" }));
```

```python
import zzz_codes
print(zzz_codes.get_active_codes("Europe"))
```

## The API

`GET https://zenlesscodes.com/api/codes` returns JSON with no key and open CORS. It is rebuilt every 15 minutes from seven sources (every 5 minutes around livestreams), and new codes are test-redeemed on a real account. Details: [zenlesscodes.com/about/#api](https://zenlesscodes.com/about/#api).

Prefer not to write code? There is a [ready-made widget](https://zenlesscodes.com/embed/) for any website.

## License

Code: MIT. Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credit zenlesscodes.com with a link.

Unofficial fan project, not affiliated with HoYoverse.
