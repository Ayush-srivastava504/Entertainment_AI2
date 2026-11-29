/*
Upload sticker images to Cloudflare R2 and record them in
lib/data/sticker-cdn-files.json, the list lib/api/original-gifs.ts serves
from NEXT_PUBLIC_STICKER_CDN_URL.

Why R2: the Supabase project was restricted for "exceed_egress_quota" in
November 2026, which emptied every /stickers page. R2 has no egress fees.
The site reads the file list from the JSON in the repo, so serving stickers
needs no storage API call at all.

Usage:
  # upload every .png/.gif/.webp in a folder (file names become sticker ids,
  # so keep the collection prefix, e.g. "chibi-angry-pout.png")
  node --env-file=.env scripts/upload-stickers-r2.mjs ./path/to/folder

  # copy every sticker still in the Supabase bucket to R2 (needs Supabase
  # to be reachable again; already-copied files are skipped)
  node --env-file=.env scripts/upload-stickers-r2.mjs --from-supabase

  --dry-run   show what would be uploaded, change nothing

Env (.env, never commit):
  R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET
  NEXT_PUBLIC_STICKER_CDN_URL   public URL of the bucket (custom domain or r2.dev)
  NEXT_PUBLIC_SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY   only for --from-supabase

After it runs: commit lib/data/sticker-cdn-files.json, then deploy.
*/

import { createHash, createHmac } from "node:crypto";
import { readdir, readFile, writeFile } from "node:fs/promises";
import { extname, join, resolve } from "node:path";

const MANIFEST = resolve("lib/data/sticker-cdn-files.json");
const TYPES = { ".png": "image/png", ".gif": "image/gif", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg" };
const args = process.argv.slice(2);
const DRY = args.includes("--dry-run");
const FROM_SUPABASE = args.includes("--from-supabase");
const folder = args.find((a) => !a.startsWith("--"));

const { R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET } = process.env;
const CDN_URL = (process.env.NEXT_PUBLIC_STICKER_CDN_URL || "").replace(/\/+$/, "");

function need(name) {
  if (!process.env[name]) {
    console.error(`${name} is not set (add it to .env and run with --env-file=.env)`);
    process.exit(1);
  }
}

const sha256 = (data) => createHash("sha256").update(data).digest("hex");
const hmac = (key, data) => createHmac("sha256", key).update(data).digest();

/** PUT one object to R2 with an AWS Signature V4 request (R2 speaks the S3 API). */
async function putObject(key, body, contentType) {
  const host = `${R2_ACCOUNT_ID}.r2.cloudflarestorage.com`;
  const path = `/${R2_BUCKET}/${key.split("/").map(encodeURIComponent).join("/")}`;
  const amzDate = new Date().toISOString().replace(/[:-]|\.\d{3}/g, "");
  const day = amzDate.slice(0, 8);
  const payloadHash = sha256(body);
  const headers = {
    "cache-control": "public, max-age=31536000, immutable",
    "content-type": contentType,
    host,
    "x-amz-content-sha256": payloadHash,
    "x-amz-date": amzDate,
  };
  const names = Object.keys(headers).sort();
  const canonical = ["PUT", path, "", names.map((n) => `${n}:${headers[n]}\n`).join(""), names.join(";"), payloadHash].join("\n");
  const scope = `${day}/auto/s3/aws4_request`;
  const toSign = ["AWS4-HMAC-SHA256", amzDate, scope, sha256(canonical)].join("\n");
  let k = hmac(`AWS4${R2_SECRET_ACCESS_KEY}`, day);
  for (const part of ["auto", "s3", "aws4_request"]) k = hmac(k, part);
  const signature = createHmac("sha256", k).update(toSign).digest("hex");

  const res = await fetch(`https://${host}${path}`, {
    method: "PUT",
    headers: {
      ...headers,
      authorization: `AWS4-HMAC-SHA256 Credential=${R2_ACCESS_KEY_ID}/${scope}, SignedHeaders=${names.join(";")}, Signature=${signature}`,
    },
    body,
  });
  if (!res.ok) throw new Error(`R2 PUT ${key} failed: ${res.status} ${await res.text().catch(() => "")}`);
}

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

async function localFiles(dir) {
  const names = (await readdir(dir)).filter((n) => TYPES[extname(n).toLowerCase()]);
  return names.map((name) => ({ name, load: () => readFile(join(dir, name)) }));
}

async function supabaseFiles() {
  need("NEXT_PUBLIC_SUPABASE_URL");
  need("SUPABASE_SERVICE_ROLE_KEY");
  const base = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  const res = await fetch(`${base}/storage/v1/object/list/original-gifs`, {
    method: "POST",
    headers: { apikey: key, Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({ prefix: "", limit: 1000, offset: 0, sortBy: { column: "created_at", order: "asc" } }),
  });
  if (!res.ok) throw new Error(`Supabase list failed: ${res.status} ${await res.text().catch(() => "")}`);
  const list = (await res.json()).filter((f) => TYPES[extname(f.name).toLowerCase()]);
  return list.map((f) => ({
    name: f.name,
    uploadedAt: f.created_at,
    load: async () => {
      const r = await fetch(`${base}/storage/v1/object/public/original-gifs/${encodeURIComponent(f.name)}`);
      if (!r.ok) throw new Error(`Supabase download ${f.name} failed: ${r.status}`);
      return Buffer.from(await r.arrayBuffer());
    },
  }));
}

async function main() {
  if (!folder && !FROM_SUPABASE) {
    console.error("Usage: node --env-file=.env scripts/upload-stickers-r2.mjs <folder> | --from-supabase [--dry-run]");
    process.exit(1);
  }
  for (const n of ["R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET", "NEXT_PUBLIC_STICKER_CDN_URL"]) need(n);

  const manifest = JSON.parse(await readFile(MANIFEST, "utf8"));
  const byName = new Map(manifest.map((f) => [f.name, f]));
  const files = FROM_SUPABASE ? await supabaseFiles() : await localFiles(folder);
  let uploaded = 0;

  for (const f of files) {
    // A Supabase copy only needs to happen once; local uploads always
    // overwrite so an edited sticker replaces the old one.
    if (FROM_SUPABASE && byName.has(f.name)) continue;
    const body = await f.load();
    const [width, height] = dimensions(body);
    console.log(`${DRY ? "[dry-run] " : ""}${f.name}  ${width}x${height}  ${(body.length / 1024).toFixed(1)} KB`);
    if (DRY) continue;
    await putObject(f.name, body, TYPES[extname(f.name).toLowerCase()]);
    const check = await fetch(`${CDN_URL}/${encodeURIComponent(f.name)}`, { method: "HEAD" });
    if (!check.ok) throw new Error(`Uploaded ${f.name}, but ${CDN_URL}/${f.name} returns ${check.status}. Is public access on for the bucket?`);
    const prev = byName.get(f.name);
    byName.set(f.name, { name: f.name, width, height, uploadedAt: prev?.uploadedAt ?? f.uploadedAt ?? new Date().toISOString() });
    uploaded++;
  }

  if (!DRY) {
    const out = [...byName.values()].sort((a, b) => a.name.localeCompare(b.name));
    await writeFile(MANIFEST, JSON.stringify(out, null, 2) + "\n");
  }
  console.log(`\n${DRY ? "Would upload" : "Uploaded"} ${DRY ? files.length : uploaded} file(s). ${DRY ? "" : `Commit ${MANIFEST.replace(resolve("."), ".")} and deploy.`}`);
}

main().catch((err) => {
  console.error(err.message || err);
  process.exit(1);
});
