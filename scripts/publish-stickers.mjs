/*
Publish sticker images to the sticker CDN (a Cloudflare Workers static-assets
site, free plan: no card, no bandwidth fees) and rewrite
lib/data/sticker-cdn-files.json, the list lib/api/original-gifs.ts serves.

Why: the Supabase project was restricted for "exceed_egress_quota" in
November 2026, which emptied every /stickers page. The site reads the file
list from the repo, so serving stickers needs no storage API call.

The CDN folder (kept outside git, binaries do not belong in the repo):
  <cdn-dir>/wrangler.toml   name = "animegirl4u-stickers", [assets] directory = "./public"
  <cdn-dir>/public/_headers CORS (for "Copy for WhatsApp") + long cache
  <cdn-dir>/public/*.png    every sticker; a deploy REPLACES the whole site,
                            so this folder must always hold all of them

Usage:
  # add new stickers: copy them into <cdn-dir>/public first, then
  node scripts/publish-stickers.mjs <cdn-dir>

  # once Supabase answers again: also download every sticker still in the
  # Supabase bucket into <cdn-dir>/public, then publish
  node --env-file=.env scripts/publish-stickers.mjs <cdn-dir> --from-supabase

  --dry-run   rewrite nothing, deploy nothing

Needs `npx wrangler login` once. After it runs: commit
lib/data/sticker-cdn-files.json and deploy the site.
*/

import { execSync } from "node:child_process";
import { existsSync } from "node:fs";
import { readdir, readFile, stat, writeFile } from "node:fs/promises";
import { extname, join, resolve } from "node:path";

const MANIFEST = resolve("lib/data/sticker-cdn-files.json");
const IMAGE = new Set([".png", ".gif", ".webp", ".jpg", ".jpeg"]);
const args = process.argv.slice(2);
const DRY = args.includes("--dry-run");
const FROM_SUPABASE = args.includes("--from-supabase");
const dir = args.find((a) => !a.startsWith("--"));

/** Width/height from the file header (PNG, GIF, WebP VP8/VP8L/VP8X). */
function dimensions(buf) {
  if (buf.slice(1, 4).toString() === "PNG") return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
  if (buf.slice(0, 3).toString() === "GIF") return [buf.readUInt16LE(6), buf.readUInt16LE(8)];
  if (buf.slice(8, 12).toString() === "WEBP") {
    const kind = buf.slice(12, 16).toString();
    if (kind === "VP8X") return [1 + buf.readUIntLE(24, 3), 1 + buf.readUIntLE(27, 3)];
    if (kind === "VP8L") {
      const b = buf.readUInt32LE(21);
      return [1 + (b & 0x3fff), 1 + ((b >> 14) & 0x3fff)];
    }
    return [buf.readUInt16LE(26) & 0x3fff, buf.readUInt16LE(28) & 0x3fff];
  }
  return [480, 480];
}

async function pullFromSupabase(publicDir) {
  const base = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!base || !key) throw new Error("--from-supabase needs NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY (run with --env-file=.env)");
  const res = await fetch(`${base}/storage/v1/object/list/original-gifs`, {
    method: "POST",
    headers: { apikey: key, Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({ prefix: "", limit: 1000, offset: 0, sortBy: { column: "created_at", order: "asc" } }),
  });
  if (!res.ok) throw new Error(`Supabase list failed: ${res.status} ${await res.text().catch(() => "")}`);
  const files = (await res.json()).filter((f) => IMAGE.has(extname(f.name).toLowerCase()));
  const dates = {};
  for (const f of files) {
    dates[f.name] = f.created_at;
    const target = join(publicDir, f.name);
    if (existsSync(target)) continue;
    const r = await fetch(`${base}/storage/v1/object/public/original-gifs/${encodeURIComponent(f.name)}`);
    if (!r.ok) throw new Error(`Supabase download ${f.name} failed: ${r.status}`);
    if (!DRY) await writeFile(target, Buffer.from(await r.arrayBuffer()));
    console.log(`pulled ${f.name}`);
  }
  return dates;
}

async function main() {
  if (!dir) {
    console.error("Usage: node scripts/publish-stickers.mjs <cdn-dir> [--from-supabase] [--dry-run]");
    process.exit(1);
  }
  const publicDir = join(dir, "public");
  const dates = FROM_SUPABASE ? await pullFromSupabase(publicDir) : {};

  const previous = new Map(JSON.parse(await readFile(MANIFEST, "utf8")).map((f) => [f.name, f]));
  const names = (await readdir(publicDir)).filter((n) => IMAGE.has(extname(n).toLowerCase())).sort();
  const manifest = [];
  for (const name of names) {
    const path = join(publicDir, name);
    const [width, height] = dimensions(await readFile(path));
    const uploadedAt = previous.get(name)?.uploadedAt ?? dates[name] ?? (await stat(path)).mtime.toISOString();
    manifest.push({ name, width, height, uploadedAt });
  }
  console.log(`${manifest.length} sticker(s) in ${publicDir}`);
  if (DRY) return;

  execSync("npx --yes wrangler@4 deploy", { cwd: dir, stdio: "inherit" });
  await writeFile(MANIFEST, JSON.stringify(manifest, null, 2) + "\n");
  console.log(`\nWrote ${MANIFEST}. Commit it and deploy the site.`);
}

main().catch((err) => {
  console.error(err.message || err);
  process.exit(1);
});
