/*
Your own original GIFs/stickers, served from a Supabase Storage bucket
instead of being committed into git -- binary files don't belong in a repo,
they bloat every future clone/pull/push forever. This reads the bucket's
file list live (cached 5 min) so dropping a new file into Supabase Storage
is still zero-code, same as the old local-folder approach, just pointed at
a better place.

Setup (one-time, in your Supabase dashboard):
1. Storage -> New bucket -> name it "original-gifs" -> toggle "Public bucket" on.
2. Upload your GIF/PNG files directly into it (drag-and-drop in the dashboard).
3. In Vercel, make sure NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY
   are set (same two values from your Supabase project's Settings -> API --
   these may already be set from earlier).

The title shown on the site is the filename, prettified -- name files like
"shy-wave-hello.gif" to get "Shy Wave Hello" automatically.
*/

import { cached } from "@/lib/cache";
import type { GifItem } from "./gifs";
import DESCRIPTIONS from "@/lib/data/sticker-descriptions.json";
import CDN_FILES from "@/lib/data/sticker-cdn-files.json";

// Per-sticker alt + description written from the actual image by
// scripts/describe-stickers.mjs.
const DESC = DESCRIPTIONS as Record<string, { alt: string; description: string }>;

const BUCKET = "original-gifs";
const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
// Listing a bucket needs a SELECT policy on storage.objects even when the
// bucket is public (public only opens the direct file URLs). The server-only
// service role key bypasses that; the anon key needs the policy in
// docs/DEPLOYMENT.md. The key is never sent to the browser.
const SUPABASE_ANON_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY || process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

// Stickers hosted on the sticker CDN: a Cloudflare Workers static-assets
// site (free plan, no bandwidth fees). The file list lives in
// lib/data/sticker-cdn-files.json, written by scripts/publish-stickers.mjs,
// so these stickers need no storage API call at request time: a storage
// outage can no longer empty the collection pages. Files listed there win
// over a Supabase file with the same name.
const CDN_URL = (process.env.NEXT_PUBLIC_STICKER_CDN_URL || "https://animegirl4u-stickers.ayushwww4.workers.dev").replace(/\/+$/, "");
type CdnFile = { name: string; width: number; height: number; uploadedAt: string };

const IMAGE_EXT = new Set([".gif", ".png", ".webp", ".jpg", ".jpeg"]);

function titleFromFilename(filename: string): string {
  const base = filename.replace(/\.[^.]+$/, "");
  return base
    .replace(/[-_]+/g, " ")
    .trim()
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

function idFromFilename(filename: string): string {
  return `original-${filename.replace(/\.[^.]+$/, "")}`;
}

function publicUrl(filename: string): string {
  return `${SUPABASE_URL}/storage/v1/object/public/${BUCKET}/${encodeURIComponent(filename)}`;
}

type StorageObject = { name: string; metadata?: { size?: number } };

/** Every file in the Supabase Storage bucket, newest upload first. Cached
 * 5 minutes so new uploads show up quickly without hitting Supabase on
 * every single page view. */
async function fetchBucketList(): Promise<StorageObject[]> {
  const res = await fetch(`${SUPABASE_URL}/storage/v1/object/list/${BUCKET}`, {
    method: "POST",
    headers: {
      apikey: SUPABASE_ANON_KEY as string,
      Authorization: `Bearer ${SUPABASE_ANON_KEY}`,
      "Content-Type": "application/json",
    },
    // `prefix` is REQUIRED by the Storage list endpoint; without it Supabase
    // answers 400 and the bucket looks empty.
    body: JSON.stringify({
      prefix: "",
      limit: 1000,
      offset: 0,
      sortBy: { column: "created_at", order: "desc" },
    }),
    // Not "no-store": inside a page, a no-store fetch makes Next render the
    // whole route dynamically. That turned the homepage and /gif pages into
    // per-request renders (Cache-Control: no-store, 2-7 s TTFB for Googlebot)
    // whenever the Redis entry below was cold. A 5-minute data-cache entry
    // keeps those routes static/ISR, matching the cached() TTL.
    next: { revalidate: 300 },
    signal: AbortSignal.timeout(8000),
  });
  if (!res.ok) throw new Error(`Supabase Storage list failed: ${res.status} ${await res.text().catch(() => "")}`);
  const data: StorageObject[] = await res.json();
  return data.filter((f) => IMAGE_EXT.has("." + (f.name.split(".").pop() || "").toLowerCase()));
}

/** Every file in the Supabase Storage bucket, newest upload first. Cached
 * 5 minutes on success only -- a failed/empty lookup is never cached, so a
 * transient error can't hide your stickers for 5 minutes. */
async function listBucket(): Promise<StorageObject[]> {
  if (!SUPABASE_URL || !SUPABASE_ANON_KEY) {
    console.error("[original-gifs] NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY (or NEXT_PUBLIC_SUPABASE_ANON_KEY) not set");
    return [];
  }
  try {
    return await cached("original-gifs:bucket-list", 300, fetchBucketList);
  } catch (err) {
    console.error("[original-gifs]", err);
    return [];
  }
}

function toItem(filename: string, url: string, width = 480, height = 480): GifItem {
  const id = idFromFilename(filename);
  return {
    id,
    source: "original" as GifItem["source"],
    title: titleFromFilename(filename),
    previewUrl: url,
    fullUrl: url,
    width,
    height,
    alt: DESC[id]?.alt,
    description: DESC[id]?.description,
  };
}

/** Stickers on the sticker CDN, newest upload first. */
function listCdnStickers(): GifItem[] {
  if (!CDN_URL) return [];
  return [...(CDN_FILES as CdnFile[])]
    .sort((a, b) => b.uploadedAt.localeCompare(a.uploadedAt))
    .map((f) => toItem(f.name, `${CDN_URL}/${encodeURIComponent(f.name)}`, f.width, f.height));
}

export async function listOriginalGifs(): Promise<GifItem[]> {
  const cdn = listCdnStickers();
  const onCdn = new Set(cdn.map((g) => g.id));
  const files = await listBucket();
  const supabase = files.filter((f) => !onCdn.has(idFromFilename(f.name))).map((f) => toItem(f.name, publicUrl(f.name)));
  return [...cdn, ...supabase];
}

export async function getOriginalGifById(id: string): Promise<GifItem | null> {
  const name = id.replace(/^original-/, "");
  const all = await listOriginalGifs();
  return all.find((g) => g.id === `original-${name}`) ?? null;
}

export async function searchOriginalGifs(query: string, limit: number): Promise<GifItem[]> {
  const all = await listOriginalGifs();
  const words = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) return all.slice(0, limit);

  const matched = all.filter((g) => {
    const title = g.title.toLowerCase();
    return words.some((w) => title.includes(w));
  });

  return (matched.length ? matched : all).slice(0, limit);
}
