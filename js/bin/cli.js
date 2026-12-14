#!/usr/bin/env node
import { getCodes } from "../src/index.js";

const args = process.argv.slice(2);
if (args.includes("-h") || args.includes("--help")) {
  console.log(`Usage: zzz-codes [--json] [--expired] [--region <America|Europe|Asia|TW/HK/MO>]

Prints the Zenless Zone Zero redemption codes that work right now.
Data: https://zenlesscodes.com (CC BY 4.0)`);
  process.exit(0);
}

const region = args.includes("--region") ? args[args.indexOf("--region") + 1] : null;

try {
  const data = await getCodes({ maxAge: 0 });
  const active = data.active.filter((c) => !region || c.regions.length === 0 || c.regions.includes(region));
  if (args.includes("--json")) {
    console.log(JSON.stringify(args.includes("--expired") ? data.expired : active, null, 2));
  } else if (args.includes("--expired")) {
    for (const c of data.expired) console.log(`${c.code}\t${c.expiredDate ?? "?"}\t${c.rewards}`);
  } else {
    for (const c of active) {
      const notes = [c.regions.length ? `${c.regions.join("/")} only` : "", c.verified ? "tested" : ""].filter(Boolean);
      console.log(`${c.code}\t${c.rewards}${notes.length ? `\t(${notes.join(", ")})` : ""}`);
    }
    console.log(`\n${active.length} active codes, ${active.reduce((n, c) => n + c.polychromes, 0)} Polychromes. Source: https://zenlesscodes.com`);
  }
} catch (err) {
  console.error(err.message);
  process.exit(1);
}
