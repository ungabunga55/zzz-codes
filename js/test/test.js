import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { test } from "node:test";
import { clearCache, getActiveCodes, getCodes, getExpiredCodes, parse, redeemUrl } from "../src/index.js";

const fixture = JSON.parse(await readFile(new URL("./fixture.json", import.meta.url), "utf8"));

function fakeFetch(body = fixture, status = 200) {
  const calls = [];
  const fn = async (url, init) => {
    calls.push({ url, init });
    return { ok: status >= 200 && status < 300, status, json: async () => body };
  };
  fn.calls = calls;
  return fn;
}

test("parse maps the API fields", () => {
  const data = parse(fixture);
  assert.equal(data.active.length, fixture.codes.length);
  assert.equal(data.expired.length, fixture.expired.length);
  assert.equal(data.totalPolychromes, fixture.total_polychromes);
  assert.ok(data.updatedAt instanceof Date && !Number.isNaN(data.updatedAt.getTime()));

  const first = data.active[0];
  const raw = fixture.codes[0];
  assert.equal(first.code, raw.code);
  assert.equal(first.discoveredDate, raw.discovered_date);
  assert.equal(first.redeemUrl, `https://zenless.hoyoverse.com/redemption?code=${raw.code}`);
  for (const c of data.active) {
    assert.ok(!/,\s*×/.test(c.rewards), `rewards not cleaned: ${c.rewards}`);
    assert.ok(Array.isArray(c.regions) && Array.isArray(c.sources));
  }
  assert.equal(data.active.reduce((n, c) => n + c.polychromes, 0), fixture.total_polychromes);
});

test("region-limited and verified codes", () => {
  const data = parse(fixture);
  const limited = data.active.filter((c) => c.regions.length);
  const rawLimited = fixture.codes.filter((c) => c.regions);
  assert.equal(limited.length, rawLimited.length);
  const verified = data.active.filter((c) => c.verified);
  assert.equal(verified.length, fixture.codes.filter((c) => c.verified).length);
  for (const c of verified) assert.ok(c.verified.at && c.verified.server);
});

test("expired rows keep null dates", () => {
  const data = parse(fixture);
  assert.equal(
    data.expired.filter((c) => c.expiredDate === null).length,
    fixture.expired.filter((c) => !c.expired_date).length,
  );
  for (const c of data.expired) assert.equal(typeof c.code, "string");
});

test("getCodes caches and honours maxAge", async () => {
  clearCache();
  const f = fakeFetch();
  await getCodes({ fetch: f });
  await getCodes({ fetch: f });
  assert.equal(f.calls.length, 1);
  await getCodes({ fetch: f, maxAge: 0 });
  assert.equal(f.calls.length, 2);
  assert.equal(f.calls[0].url, "https://zenlesscodes.com/api/codes");
});

test("region filter keeps global codes", async () => {
  clearCache();
  const f = fakeFetch();
  const all = await getActiveCodes({ fetch: f });
  const europe = await getActiveCodes({ fetch: f, region: "Europe" });
  const limitedElsewhere = all.filter((c) => c.regions.length && !c.regions.includes("Europe"));
  assert.equal(europe.length, all.length - limitedElsewhere.length);
  assert.equal((await getExpiredCodes({ fetch: f })).length, fixture.expired.length);
});

test("errors", async () => {
  clearCache();
  await assert.rejects(getCodes({ fetch: fakeFetch({}, 503), maxAge: 0 }), /HTTP 503/);
  await assert.rejects(getCodes({ fetch: fakeFetch({ nope: 1 }), maxAge: 0, url: "https://example.test/x" }), /unexpected API answer/);
  assert.equal(redeemUrl("A B"), "https://zenless.hoyoverse.com/redemption?code=A%20B");
});

test("live API", { skip: !process.env.ZZZ_CODES_LIVE }, async () => {
  clearCache();
  const data = await getCodes({ maxAge: 0 });
  assert.ok(Array.isArray(data.active) && data.expired.length > 50);
});
