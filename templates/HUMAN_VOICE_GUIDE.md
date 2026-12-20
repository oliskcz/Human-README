# Human voice guide for READMEs

“Looks AI-written” usually means the text is too polished, too symmetrical, and too vague. Real
project READMEs tend to be a little uneven: one section is two lines, another has a table, one
example is longer because the real thing is longer. That is fine. This guide is about sounding
like a person who actually maintains the code.

These points are grounded in the dataset and reviews, but they are writing advice, not a formula.

## Start with the work, not a welcome mat

Skip openings like “Welcome to X, the ultimate solution for…” or “In today’s fast-paced world…”
Say what the thing is in one sentence:

- Weak: “Welcome to Acme, a cutting-edge platform that seamlessly empowers teams.”
- Better: “Acme converts Figma files into accessible React components.”
- Better still: “Acme turns Figma frames into React components and keeps the code in sync when
  the design changes.”

The second version is longer, but every word carries information.

## Use facts instead of adjectives

Replace claims with specifics.

| Instead of | Write |
|---|---|
| “Blazingly fast” | “Indexes 1M rows in 1.2s on a 4-core laptop” or just omit it |
| “Modern Python” | “Python 3.11+” |
| “Seamless setup” | “Run `pip install tool` and the server starts on port 8000” |
| “Production-ready” | State what is tested, what is not, and what the status actually is |
| “Robust security” | Say which auth method is used and where to report vulnerabilities |

The script found marketing phrases such as “revolutionary”, “blazingly fast”, “world’s best”,
“10x”, “magic”, “effortless”, “next-generation”, “supercharge” in qualifying READMEs. The blind
LLM reviewers repeatedly marked pages down for hype and promotional clutter even when the
structural elements were present. There is no upside to copying that style.

## Cut these AI/brochure tells

Not every use is fatal, but a cluster of them makes a README sound generated:

- “seamless”, “effortless”, “robust”, “cutting-edge”, “state-of-the-art”, “production-ready”,
  “game-changing”, “revolutionary”, “world-class”, “best-in-class”
- “unlock”, “empower”, “supercharge”, “elevate”, “transform”, “reimagine”
- “everything you need”, “whether you’re a beginner or an expert”, “not just X, but Y”
- “In today’s …”, “Gone are the days of …”, “Let’s dive in”
- A rule-of-three list where every item has the same rhythm: “Fast, secure, and scalable.”
- An em dash in every sentence. One is fine. Five in a paragraph is a tic.
- Bold text every few words. Save bold for UI labels, warnings, and the occasional key term.
- A heading for every two sentences, or a three-bullet list under every heading.
- Exclamation marks in feature lists. One is fine in a release note. Not six in the intro.
- Decorative emoji on every heading. If your project’s community already uses emoji, a little
  is fine; if you are adding them to look friendly, don’t.

## Write like you are explaining it to a teammate

- Use “you” and the imperative: “Run `make test`”, “Set `API_KEY`”, “Open the settings panel.”
- Use “we” only for actual maintainers: “We test on Linux and macOS.” Don’t write “We are excited”.
- Vary sentence length. A short sentence is good. Follow it with one that actually explains the
  detail a reader needs.
- Let a bullet be one sentence, or three if the thing is complicated. Not every bullet needs a
  bold lead-in.
- It is okay to say what the project does not do: “This does not replace your database backups.”
  Limits build trust and sound like a maintainer.
- Keep status honest: experimental, beta, maintenance mode, archived. If the project moved, put
  the new link on line one.

## Show the real thing

- Put the primary install command and one runnable example near the top. A reader should not
  have to read three sections to see how the project works.
- Show actual output from the example, even if it is a few lines of text.
- Use realistic placeholders (`YOUR_API_KEY`, `localhost:3000`) rather than invented secrets.
- One screenshot of the main screen is better than eight marketing slides. One architecture
  diagram beats three paragraphs of boxes and arrows.
- If a section would just repeat documentation, link to it. Frameworks with a complete docs
  site can keep a short README; libraries should still show install plus one import.

## Let the layout breathe

- Use H1 once for the project, H2 for main sections, H3 for subsections. Skip levels only when
  you truly need to, and keep depth to 3–4 unless the content demands more.
- A TOC helps when the page passes roughly 1,000 words or six to eight sections. Short pages
  don’t need one.
- Tables are good for options, versions, supported boards, and comparisons. Don’t use a table
  to hide a long essay.
- Details blocks are fine for optional material like long compatibility notes. Never put install
  or quick-start steps inside one.

## Before publishing

1. Read the first three lines out loud. Would you say that to a coworker? If not, rewrite.
2. Search the file for the tells above.
3. Click every link and run every command you can.
4. Delete any section that is only there to look complete.
5. Ask someone unfamiliar with the project to follow the Quick Start on a clean machine.

That last step catches more problems than any style rule.
