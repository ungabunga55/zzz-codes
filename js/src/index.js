/**
 * zzz-codes: Zenless Zone Zero redemption codes from the free zenlesscodes.com API.
 * No key, no dependencies. Data is CC BY 4.0: credit zenlesscodes.com with a link.
 */

export const API_URL = "https://zenlesscodes.com/api/codes";
export const REDEEM_URL = "https://zenless.hoyoverse.com/redemption";

/** The API asks clients to check at most once every few minutes, so answers are kept this long. */
export const DEFAULT_MAX_AGE = 5 * 60 * 1000;

const cache = new Map();

/** Official redemption page with the code filled in. */
export function redeemUrl(code) {
  return `${REDEEM_URL}?code=${encodeURIComponent(code)}`;
}

/** "Polychrome, ×50, Denny, ×6,666" -> "Polychrome ×50, Denny ×6,666" */
function cleanRewards(rewards) {
  return String(rewards ?? "").replace(/,\s*(×\s?\d)/g, " $1").trim();
}

function toActive(c) {
  return {
    code: c.code,
    rewards: cleanRewards(c.rewards),
    polychromes: c.polychromes ?? 0,
    discoveredDate: c.discovered_date ?? null,
    expiresAt: c.expires_at ?? c.expires_date ?? null,
    regions: c.regions ?? [],
    verified: c.verified ? { at: c.verified.at, server: c.verified.server } : null,
    sources: c.sources ?? [],
    redeemUrl: redeemUrl(c.code),
  };
}

function toExpired(c) {
  return {
    code: c.code,
    rewards: cleanRewards(c.rewards),
    polychromes: c.polychromes ?? 0,
    discoveredDate: c.discovered_date ?? null,
    expiredDate: c.expired_date ?? null,
    sources: c.sources ?? [],
  };
}

/** Turn a raw API answer into the shape this package returns. */
export function parse(raw) {
  if (!raw || !Array.isArray(raw.codes)) {
    throw new TypeError("zzz-codes: unexpected API answer (no `codes` list)");
  }
  const active = raw.codes.map(toActive);
  return {
    active,
    expired: (raw.expired ?? []).map(toExpired),
    totalPolychromes: raw.total_polychromes ?? active.reduce((n, c) => n + c.polychromes, 0),
    updatedAt: raw.timestamp ? new Date(raw.timestamp) : null,
  };
}

/**
 * Fetch every active and expired code.
 * @param {object} [options]
 * @param {number} [options.maxAge] how long a cached answer is reused, in ms (default 5 minutes, 0 = always fetch)
 * @param {string} [options.url] another API address (for tests or a mirror)
 * @param {typeof fetch} [options.fetch] a fetch implementation (defaults to the global one)
 * @param {AbortSignal} [options.signal]
 */
export async function getCodes(options = {}) {
  const { maxAge = DEFAULT_MAX_AGE, url = API_URL, signal } = options;
  const doFetch = options.fetch ?? globalThis.fetch;
  if (typeof doFetch !== "function") {
    throw new Error("zzz-codes: no fetch available; pass one in options.fetch");
  }
  const hit = cache.get(url);
  if (hit && maxAge > 0 && Date.now() - hit.at < maxAge) return hit.data;

  const res = await doFetch(url, { headers: { Accept: "application/json" }, signal });
  if (!res.ok) throw new Error(`zzz-codes: the API answered HTTP ${res.status}`);
  const data = parse(await res.json());
  cache.set(url, { at: Date.now(), data });
  return data;
}

/** Codes that work right now. Pass `region` ("America", "Europe", "Asia", "TW/HK/MO") to leave out codes limited to other servers. */
export async function getActiveCodes(options = {}) {
  const { active } = await getCodes(options);
  const { region } = options;
  if (!region) return active;
  return active.filter((c) => c.regions.length === 0 || c.regions.includes(region));
}

/** The archive of expired codes, newest first. */
export async function getExpiredCodes(options = {}) {
  return (await getCodes(options)).expired;
}

/** Forget cached answers. */
export function clearCache() {
  cache.clear();
}
