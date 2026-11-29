/*
Long-form guides for sticker collection pages that have more to say than the
two-paragraph intro in collection-about.ts: extra sections, a "which sticker
when" table, charts and an FAQ. Rendered by app/stickers/[collection]/page.tsx
for any collection listed here.

Every number in a chart is real (measured from the files, or counted from
the table), never estimated. When stickers are added to or removed from a set,
update its guide here.
*/

import type { FaqItem } from "@/components/ui/Faq";

export type GuideChart = {
  title: string;
  caption: string;
  unit?: string;
  max: number;
  decimals?: number;
  items: { label: string; value: number; highlight?: boolean }[];
};

export type CollectionGuide = {
  sections: { heading: string; paragraphs: string[] }[];
  /** "Which sticker when" table, one row per sticker. */
  table?: { caption: string; columns: [string, string, string, string]; rows: [string, string, string, string][] };
  charts: GuideChart[];
  faq: FaqItem[];
};

// Sizes in KB of the 512 x 512 PNG files as uploaded (scripts/chibi-stickers).
const CHIBI_SIZES_KB: [string, number][] = [
  ["Shocked !?", 23.1],
  ["Sorry puppy eyes", 22.2],
  ["Good night", 22.0],
  ["Hi! wave", 21.6],
  ["OK! thumbs up", 20.1],
  ["Angry pout", 19.5],
  ["Smug boba", 19.3],
  ["Heart eyes", 18.7],
  ["Thank you heart", 18.4],
  ["LOL", 18.3],
  ["Shy blush", 18.2],
  ["Crying tears", 17.1],
];

export const STICKER_COLLECTION_GUIDES: Record<string, CollectionGuide> = {
  chibi: {
    sections: [
      {
        heading: "What makes a sticker \"chibi\"",
        paragraphs: [
          "Chibi (ちび) is Japanese slang for something small or short, and in anime and manga it names a drawing style where a character is shrunk into a tiny, super-deformed version of themselves. Artists also call it SD, short for super deformed. The rules are simple: an oversized head, a small rounded body, short arms and legs, and a face that is mostly eyes. Studios use chibi for comedy beats, end cards, merchandise and omake segments, because the style turns any emotion up to eleven while keeping it cute.",
          "In this set the head is the star. Each girl's head is about 292 pixels wide on a 512-pixel canvas, while her dress is only about 168 pixels wide, so the head is roughly one and three-quarter times the width of the body. The eyes alone take up about a quarter of the face. That ratio is what lets a chibi sticker stay readable when a chat app shrinks it to the size of a thumbnail: you can still tell a pout from a grin from across the room.",
          "Chibi faces also swap realistic features for symbols that every anime fan already knows. Closed happy eyes become upside-down U shapes, laughing eyes become > < marks, shock turns the eyes into blank white circles with tiny pupils, and love turns them into hearts. Around the head you get the classic manga effects: the red cross-shaped anger mark, blue sweat drops, rising Zzz for sleep, sparkles for smugness and streaming waterfalls of tears. This set uses all of them, so each sticker says one thing clearly.",
        ],
      },
      {
        heading: "How this set was made",
        paragraphs: [
          "Every sticker here is original artwork drawn for Animegirl4u. None of the twelve girls is a character from an existing anime, which is why the collection has no series name and why you can use the stickers freely in chats, servers and profile pictures. They were drawn as vector shapes rather than painted pixels, so every outline is perfectly smooth, then exported as 512 by 512 pixel PNG files with a transparent background.",
          "Each girl has her own hair colour and style so the set looks varied when you scroll through it: pink twin tails, lilac and black long hair, a blue and an orange bob, blonde and silver twin tails, a brown and a teal top bun, and red and mint ponytails. The faces, eyes and outlines share one design so they still look like a matching pack, the way a real sticker pack from a messaging app does.",
          "Around every girl sits a thick white die-cut border with a soft shadow, the look of a vinyl sticker peeled off a sheet. That border is not just decoration. On a dark chat background the white edge keeps the dark outline from disappearing, and on a light background the shadow lifts the sticker off the page. The files were also reduced to a 256-colour palette, which keeps every sticker between 17 and 24 KB, well under the 100 KB that WhatsApp allows for a static sticker.",
        ],
      },
      {
        heading: "Which chibi sticker to send, and when",
        paragraphs: [
          "Sticker packs work best when every sticker has a job. These twelve are built around the replies people send most often in a group chat, and they fall into five groups. Two say hello and goodbye (Hi! and Good night). Four react to good news (LOL, heart eyes, OK! and the smug boba sip). Two react to bad news or surprises (crying and shocked). Two are for teasing and flirting (the angry pout and the shy blush). The last two are polite replies that are hard to type without sounding stiff (Thank you and Sorry...).",
          "Seven of the twelve carry a short word or symbol (Hi!, LOL, OK!, !?, Thank you, Sorry... and Good night), so they still make sense to someone who has never seen chibi art. The other five rely on the face alone, and those are the ones that make good profile pictures. The table below lists every sticker with its best use.",
        ],
      },
      {
        heading: "How to use the stickers on WhatsApp, Telegram and Discord",
        paragraphs: [
          "WhatsApp: the quickest way is the Copy for WhatsApp button under each sticker above. It turns the image into a sticker on your clipboard; then open WhatsApp, long-press the message box and tap Paste. To build a full pack, WhatsApp needs each sticker as a 512 by 512 WebP image under 100 KB, with between 3 and 30 stickers per pack and a 96 by 96 tray icon. These files are already 512 by 512 with a transparent background, so a sticker-pack maker app only has to convert them to WebP. You can also make a new sticker from any photo with the sticker maker linked at the bottom of this page.",
          "Telegram: send /newpack to the official @Stickers bot, pick a name, then upload each PNG as a file (not as a photo, which would lose the transparency) and choose an emoji for it, for example 😭 for the crying sticker or 😴 for Good night. Telegram asks for one side to be exactly 512 pixels, which these files already are.",
          "Discord: every server gets five custom sticker slots without any boosts. Server Settings, then Stickers, then Upload Sticker, and pick a PNG under 512 KB. Discord shows stickers at 320 by 320 pixels, and the white border on these keeps them crisp on both the dark and light themes. Good first picks for a server are LOL, OK!, shocked !?, crying and the smug boba sip, because those are the reactions a busy channel uses most.",
        ],
      },
      {
        heading: "Chibi stickers compared with the other sets",
        paragraphs: [
          "The other original sets on Animegirl4u are drawn in a regular anime style, with normal proportions and more detail in the hair and clothes. The tsundere set is all about the push and pull of pretending not to care, the crush set is for flirting, and the reactions set covers everyday replies in a softer, prettier style. The chibi set covers many of the same moods, but louder and sillier: its girls cry rivers, explode with anger marks and melt into heart eyes.",
          "That makes chibi the better pick for busy group chats and gaming servers, where a sticker has to land in a split second, and the regular sets the better pick when you want something cute rather than funny. If you like a character set instead, the Naruto, One Piece, Bleach, Black Clover, My Hero Academia and Your Name collections each focus on one well-known heroine.",
        ],
      },
    ],
    table: {
      caption: "Every sticker in the chibi set, what it says, and when to send it",
      columns: ["Sticker", "Emotion", "Text on it", "Best sent when"],
      rows: [
        ["Hi! wave", "Cheerful hello", "Hi!", "Starting a chat or greeting someone new in a group"],
        ["Good night", "Sleepy", "Good night", "Ending the conversation for the day"],
        ["LOL", "Laughing hard", "LOL", "The joke actually landed"],
        ["Heart eyes", "Love, delight", "None", "Someone shares a pet, a crush or a photo of food"],
        ["OK! thumbs up", "Agreement", "OK!", "Saying yes, done or sounds good"],
        ["Smug boba", "Smug, proud", "None", "You were right and everyone knows it"],
        ["Crying tears", "Dramatic sadness", "None", "A cliffhanger, a spoiler or a cancelled plan"],
        ["Shocked !?", "Surprise", "!?", "Plot twists and unexpected news"],
        ["Angry pout", "Mock anger", "None", "Being teased, or teasing back"],
        ["Shy blush", "Flustered", "None", "Getting a compliment"],
        ["Thank you heart", "Gratitude", "Thank you", "Thanking a friend for a favour or a recommendation"],
        ["Sorry puppy eyes", "Apology", "Sorry...", "Replying late or forgetting something"],
      ],
    },
    charts: [
      {
        title: "Chibi stickers by chat situation",
        caption: "Number of stickers in the set for each kind of reply, counted from the table above (12 in total).",
        max: 4,
        decimals: 0,
        items: [
          { label: "Reacting to good news", value: 4, highlight: true },
          { label: "Saying hello and goodbye", value: 2 },
          { label: "Reacting to bad news or surprises", value: 2 },
          { label: "Teasing and flirting", value: 2 },
          { label: "Being polite (thanks, sorry)", value: 2 },
        ],
      },
      {
        title: "File size of each sticker",
        caption: "Size of each 512 x 512 PNG file. The full bar is 100 KB, WhatsApp's limit for one static sticker, so every sticker here uses less than a quarter of it.",
        unit: " KB",
        max: 100,
        items: CHIBI_SIZES_KB.map(([label, value]) => ({ label, value })),
      },
    ],
    faq: [
      {
        q: "What does chibi mean in anime?",
        a: "Chibi is Japanese slang for small or short. In anime and manga it describes a super-deformed drawing style where characters get a huge head, a tiny body and big expressive eyes. It is used for comedy and cute moments, and it is the style of every sticker in this set.",
      },
      {
        q: "Are these chibi anime girl stickers free to use?",
        a: "Yes. All twelve are original artwork made for Animegirl4u, not characters from an existing anime, and you can download them free for chats, Discord servers and profile pictures. Please do not resell them or upload them to other sticker sites as your own; see the image licence page for the details.",
      },
      {
        q: "Can I use these as WhatsApp stickers?",
        a: "Yes. Tap Copy for WhatsApp under any sticker, then long-press the message box in WhatsApp and tap Paste. For a full pack, WhatsApp needs 512 x 512 WebP images under 100 KB each; these files are already 512 x 512 with a transparent background and under 25 KB, so a sticker-pack app only needs to convert them to WebP.",
      },
      {
        q: "Do the stickers have a transparent background?",
        a: "Yes. Every file is a PNG with a transparent background and a white die-cut border around the character, so it looks like a real sticker on both light and dark chat themes.",
      },
      {
        q: "What size are the chibi sticker files?",
        a: "Each sticker is 512 x 512 pixels and between 17 and 24 KB, the right size for WhatsApp and Telegram stickers and well above Discord's 320 x 320 display size.",
      },
      {
        q: "How do I draw a chibi girl like these?",
        a: "Start with a large oval head and a body about half its width. Place two big oval eyes halfway down the face, add a dark top lash line and two white highlights in each eye, then a tiny mouth and a pink blush under each eye. Draw the fringe as a few pointed strands, add the hair shape behind the head, and finish with one bold outline colour around everything.",
      },
    ],
  },
};
