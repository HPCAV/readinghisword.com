# Language pack brief: ReadingHisWord.com Study Tools

ReadingHisWord.com is a free, public-domain (CC0) Bible study site run by Dick Clark, a Baptist Sunday School
teacher. Its Study Tools (readinghisword.com/study/) show parallel Bible translations, a Hebrew/Greek interlinear,
lexicons and commentaries. The interface currently comes in English and Spanish. You are preparing ONE new
interface language as a data file. Do not edit any site code and do not touch any other file in /home/claude
except your own output file.

## Inputs (read these)
- /home/claude/langpacks/en-strings.json — the 49 English interface strings (keys and values).
- /home/claude/langpacks/es-example.json — the finished Spanish strings, as a model of tone and length.
- /home/claude/langpacks/books-en.json — the 66 books as [id, English name], in canonical order.
- /home/claude/langpacks/apibible-candidates.json — Bibles already licensed for the site in your language.

## Output
Write /home/claude/langpacks/<code>.json (UTF-8, valid JSON) with exactly these fields:

```
{
  "code": "fr",                         // ISO 639-1
  "name": "Français",                   // the language's own name, as shown in the menu
  "strings": { ...all 49 keys from en-strings.json, translated... },
  "books": { "Gen": "Genèse", ... },    // all 66 ids -> the standard book name used by Protestant Bibles in this language
  "psalm": "Psaume",                    // singular, as used in "Psalm 23"
  "aliases": { "Gen": ["genese","gn"], ... },   // for EVERY non-numbered book: the full name and common abbreviations readers type
  "numbered": { "samuel": ["samuel","sam","s"], "kings": [...], "chronicles": [...], "corinthians": [...],
                "thessalonians": [...], "timothy": [...], "peter": [...], "john": [...] },
                                        // stems for the numbered books (1/2 Samuel ... 1/2/3 John), WITHOUT the number
  "bibles": [ { "apiId": "...", "short": "JND", "name": "Bible J.N. Darby (French)", "why": "..." } ],
  "defaultTr": ["JND", "KJV", "NIV", "ESV"],   // what a reader of this language sees first: up to 4 ids; own-language Bible(s) first,
                                        // then English ones from: KJV, NIV, NASB, ESV, CSB, NKJV, BSB, WEB
  "notes": "anything Dick should know (e.g. which Bible is Protestant/Catholic, quality, gaps)"
}
```

## Rules
- Strings: natural, reader-friendly, the register of a church website (polite/formal "you" where the language has
  one, as the Spanish uses "usted"). Keep {0}, {1} placeholders exactly. Keep any HTML in a string intact (links,
  <a href> targets unchanged); translate only the visible text. Where Spanish adds "(en inglés)" because the
  linked thing is English-only, do the same in your language.
- "psalm"/"psalmCite": cite Psalm 119:105 from a PUBLIC-DOMAIN translation in your language (pre-1929 or explicitly
  PD), and name it in psalmCite the way the Spanish names RVR 1909. Do not quote any copyrighted translation.
- Aliases: lowercase, accents/diacritics REMOVED, no spaces or punctuation (the site folds "Genèse" to "genese").
  Include every common abbreviation a reader would type (as in Protestant study Bibles of that language), but never
  an alias that collides with a different book's alias in the same language. English aliases already exist; don't repeat them.
- For Chinese only: aliases may be Chinese characters (simplified AND traditional forms, plus the standard one- or
  two-character abbreviations such as 创/創, 出, 太, 约/約); put them in "aliases" and "numbered" anyway (the
  site will be adapted to accept them). Provide "books" in the script that matches the default Bible you choose,
  and add "booksAlt" with the other script.
- Bibles: choose from apibible-candidates.json only. Prefer a widely used, Protestant, reasonably formal translation;
  say why in "why". Note any that are paraphrases or unusual.
- Accuracy matters more than speed: check the book names against a standard Protestant Bible table of contents in
  that language. You may use web search to confirm names and abbreviations.

When done, reply with the output path and a 3-line summary (Bible chosen, anything uncertain).

## Addendum (Dec 5)
- Packs already live: fr, de, zh, pt (plus English and Spanish built in). After writing your file, run
  `python3 /home/claude/rhw/scripts/alias_check.py fr de zh pt <your code>` and fix every clash it reports by
  dropping or changing YOUR alias (never another language's). Also avoid aliases that are a different book's
  FULL English name or common English abbreviation.
- The passage box accepts any alphabet (Cyrillic, Devanagari, Arabic) — write aliases in the language's own script,
  lowercase, without punctuation or spaces; also include common Latin-letter transliterations only if readers really type them.
  It accepts a number before numbered books ("1 Samuel", "1. Samuel", "1º"), and ":" "." or "," between chapter and verse.
  If your language writes the number some other way (after the name, as a word, Roman numerals), say exactly how in notes.
- Be efficient: rely mainly on your own knowledge; at most a few web lookups to confirm doubtful names.

- defaultTr rule (Dick, revised): ONLY your language's own Bibles (most popular first, up to 4) — no English ones.
- Strings now include "brand" (the site name "Reading His Word", translated naturally, e.g. German "Sein Wort lesen") and "badge" (the short word for "Study" on the banner).
