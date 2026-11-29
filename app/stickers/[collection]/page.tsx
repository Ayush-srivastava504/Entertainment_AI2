import type { Metadata } from "next";
import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { getBaseUrl, SITE_NAME } from "@/lib/site";
import { fitTitle, INDEX_ROBOTS } from "@/lib/seo";
import { breadcrumbNode, graph, imageObject, jsonLdString, WEBSITE_ID } from "@/lib/jsonld";
import { STICKER_COLLECTION_ABOUT } from "@/lib/data/collection-about";
import { STICKER_COLLECTION_GUIDES } from "@/lib/data/collection-guides";
import { Breadcrumbs } from "@/components/ui/Breadcrumbs";
import { BarChart } from "@/components/media/BarChart";
import { Faq } from "@/components/ui/Faq";
import StickerCard from "@/components/stickers/StickerCard";
import {
  STICKER_COLLECTIONS,
  getStickerCollection,
  getStickersInCollection,
  shortStickerTitle,
} from "@/lib/sticker-collections";

export const revalidate = 3600;

type Params = Promise<{ collection: string }>;

export function generateStaticParams() {
  return STICKER_COLLECTIONS.map((c) => ({ collection: c.slug }));
}

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const { collection: slug } = await params;
  const c = getStickerCollection(slug);
  if (!c) return { title: "Stickers not found", robots: { index: false } };
  const items = await getStickersInCollection(slug);
  const path = `/stickers/${slug}`;
  // Kept under 60 characters so search results do not cut it off.
  const title = fitTitle([`${c.heading} — Free Download`, `${c.heading}, Free`, c.heading]);
  const description = `${c.description} Download ${items.length ? `all ${items.length}` : "them"} free.`;
  const image = items[0]?.previewUrl;
  return {
    title: { absolute: title },
    description,
    alternates: { canonical: `${getBaseUrl()}${path}` },
    // Always indexable: collections are defined in code, and an empty list
    // usually means the Supabase file listing failed, not that the set is gone.
    // (Before, that blip stamped noindex on the main GIF landing pages, and an
    // explicit `undefined` also dropped the layout's max-image-preview setting.)
    robots: INDEX_ROBOTS,
    openGraph: { type: "website", url: `${getBaseUrl()}${path}`, siteName: SITE_NAME, title, description, images: image ? [image] : undefined },
    twitter: { card: "summary_large_image", title, description, images: image ? [image] : undefined },
  };
}

export default async function StickerCollectionPage({ params }: { params: Params }) {
  const { collection: slug } = await params;
  const c = getStickerCollection(slug);
  if (!c) notFound();
  const [items, all] = await Promise.all([
    getStickersInCollection(slug),
    Promise.all(STICKER_COLLECTIONS.map((x) => getStickersInCollection(x.slug).then((list) => list.length > 0 ? x : null))),
  ]);
  // A set with no images (its files are not on the sticker CDN yet) is not a
  // page: a temporary redirect to the hub, the same rule as the empty
  // /watch-order hub. It is also left out of the sitemap and the chips below,
  // and comes back by itself once its files are published.
  if (!items.length) redirect("/stickers");
  const liveCollections = all.filter((x): x is NonNullable<typeof x> => x !== null);
  const guide = STICKER_COLLECTION_GUIDES[slug];

  const BASE_URL = getBaseUrl();
  const path = `/stickers/${slug}`;
  const pageJsonLd = graph(
    {
      "@type": "CollectionPage",
      "@id": `${BASE_URL}${path}#webpage`,
      url: `${BASE_URL}${path}`,
      name: c.heading,
      description: c.description,
      inLanguage: "en",
      isPartOf: { "@id": WEBSITE_ID },
      breadcrumb: { "@id": `${BASE_URL}${path}#breadcrumb` },
    },
    {
      "@id": `${BASE_URL}${path}#breadcrumb`,
      ...breadcrumbNode([
        { name: "Home", path: "/" },
        { name: "Stickers & GIFs", path: "/stickers" },
        { name: c.label, path },
      ]),
    },
    {
      "@type": "ImageGallery",
      "@id": `${BASE_URL}${path}#gallery`,
      url: `${BASE_URL}${path}`,
      name: c.heading,
      image: items.map((g) => imageObject(g.fullUrl, { name: g.title, caption: g.alt ?? g.description, width: g.width, height: g.height })),
    }
  );

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdString(pageJsonLd) }} />
      <Breadcrumbs items={[{ name: "Home", href: "/" }, { name: "Stickers & GIFs", href: "/stickers" }, { name: c.label }]} />

      <h1 className="mt-3 font-display text-3xl font-extrabold sm:text-4xl">{c.heading}</h1>
      <p className="mt-2 max-w-2xl text-muted">
        {c.description} {items.length > 0 && `${items.length} free stickers — tap ↓ to download, or open one to share it.`}
      </p>

      <nav aria-label="Sticker collections" className="mt-5 flex flex-wrap gap-2">
        {liveCollections.map((x) => (
          <Link
            key={x.slug}
            href={`/stickers/${x.slug}`}
            aria-current={x.slug === slug ? "page" : undefined}
            className={`rounded-full border px-3 py-1 text-sm font-semibold hover:border-beam hover:text-beam ${
              x.slug === slug ? "border-beam bg-beam/10 text-beam" : "border-ink/20 bg-surface"
            }`}
          >
            {x.label}
          </Link>
        ))}
      </nav>

      <div className="mt-6 columns-2 gap-3 sm:columns-3 md:columns-4">
        {items.map((g, i) => (
          <StickerCard key={g.id} item={g} label={shortStickerTitle(g, c)} eager={i < 4} />
        ))}
      </div>

      {STICKER_COLLECTION_ABOUT[slug] && (
        <section className="mt-12 max-w-3xl" aria-labelledby="about-collection">
          <h2 id="about-collection" className="font-display text-2xl font-extrabold">
            About the {c.label} collection
          </h2>
          <div className="mt-3 space-y-3 leading-relaxed">
            {STICKER_COLLECTION_ABOUT[slug].map((p, i) => (
              <p key={i}>{p}</p>
            ))}
          </div>
        </section>
      )}

      {guide?.sections.map((s, i) => (
        <section key={s.heading} className="mt-12 max-w-3xl" aria-labelledby={`guide-${i}`}>
          <h2 id={`guide-${i}`} className="font-display text-2xl font-extrabold">
            {s.heading}
          </h2>
          <div className="mt-3 space-y-3 leading-relaxed">
            {s.paragraphs.map((p, j) => (
              <p key={j}>{p}</p>
            ))}
          </div>
        </section>
      ))}

      {guide?.table && (
        <div className="mt-8 max-w-4xl overflow-x-auto rounded-2xl border-2 border-ink bg-surface">
          <table className="w-full min-w-[560px] text-left text-[15px]">
            <caption className="px-5 pt-4 text-left font-display text-lg font-bold">{guide.table.caption}</caption>
            <thead>
              <tr className="border-b-2 border-ink">
                {guide.table.columns.map((c) => (
                  <th key={c} scope="col" className="px-5 py-3 font-bold">
                    {c}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {guide.table.rows.map((r) => (
                <tr key={r[0]} className="border-b border-fog last:border-0">
                  <th scope="row" className="px-5 py-3 font-semibold">
                    {r[0]}
                  </th>
                  <td className="px-5 py-3">{r[1]}</td>
                  <td className="px-5 py-3">{r[2]}</td>
                  <td className="px-5 py-3 text-muted">{r[3]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {guide && guide.charts.length > 0 && (
        <div className="mt-8 grid max-w-5xl gap-6 md:grid-cols-2">
          {guide.charts.map((ch) => (
            <BarChart
              key={ch.title}
              title={ch.title}
              caption={ch.caption}
              unit={ch.unit}
              max={ch.max}
              decimals={ch.decimals}
              items={ch.items}
            />
          ))}
        </div>
      )}

      {items.some((g) => g.description) && (
        <section className="mt-12 max-w-3xl" aria-labelledby="in-collection">
          <h2 id="in-collection" className="font-display text-2xl font-extrabold">
            What&rsquo;s in the {c.label} collection
          </h2>
          <ul className="mt-4 space-y-3">
            {items
              .filter((g) => g.description)
              .map((g) => (
                <li key={g.id} className="leading-relaxed">
                  <a href={`#${encodeURIComponent(g.id)}`} className="font-semibold text-beam underline underline-offset-2">
                    {shortStickerTitle(g, c)}
                  </a>
                  : <span className="text-muted">{g.description}</span>
                </li>
              ))}
          </ul>
        </section>
      )}

      {guide && guide.faq.length > 0 && (
        <div className="mt-12 max-w-3xl">
          <Faq items={guide.faq} title={`${c.label} stickers: common questions`} />
        </div>
      )}


      <p className="mt-10 flex flex-wrap gap-x-6 gap-y-2">
        <Link href="/stickers/maker" className="text-sm font-semibold text-beam underline underline-offset-4 hover:text-beamDeep">
          Make your own sticker from a photo
        </Link>
        <Link href="/stickers" className="text-sm font-semibold text-beam underline underline-offset-4 hover:text-beamDeep">
          ← All stickers &amp; GIFs
        </Link>
      </p>
    </div>
  );
}
