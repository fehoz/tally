# tally
Paste text, read the numbers: tally counts words, characters, sentences and paragraphs as you type or paste, and turns the word count into an estimated reading time.

## In short

- Left: a text area. Right: live statistics.
- Nothing is uploaded anywhere. Nothing is stored except your reading speed.
- One Python file, standard library only.

## Setup

1. Install Python 3.8 or later with tkinter.
2. Open a terminal in the folder with `app.py`.
3. Run `python3 app.py`.

Release file users: `python3 tally.pyz`.

## What is measured

| Statistic | How it is counted |
| --- | --- |
| Words | Runs of letters and digits, allowing an apostrophe or hyphen inside (so "don't" and "well-known" are one word each) |
| Characters | Every character, including spaces and line breaks |
| Characters (no spaces) | Same, with all whitespace removed |
| Sentences | Stretches of text ending in `.`, `!`, `?` or an ellipsis, plus a final stretch without a terminator, as long as it contains a letter or digit |
| Paragraphs | Blocks separated by at least one blank line |
| Unique words | Distinct words, ignoring capitals |
| Average word length | Mean letters per word, one decimal |
| Reading time | Words divided by your speed |
| Most used | Five most frequent words of three letters or more, ignoring a short list of very common ones (the, and, of, ...) |

Numbers are shown with thousands separators.

### Reading time

The default speed is 230 words per minute, a figure within the usual range for silent reading of ordinary prose. Change it in the "Words/min" box; values are held between 50 and 1000. The time appears as seconds below a minute and as "min sec" above. Reading aloud is slower, around 130 to 160 wpm, so adjust if you are timing a speech.

## Controls

Paste with the normal shortcut straight into the text area and the numbers update at once.

| Shortcut | Action |
| --- | --- |
| Ctrl+Shift+V | Replace the contents with the clipboard text |
| Ctrl+Shift+C | Copy a short summary of the counts |
| Ctrl+L | Clear the text area |
| Ctrl+Z | Undo in the text area (ordinary editing keys work as usual) |
| Ctrl+Q | Quit |

The summary on the clipboard looks like this:

```
Words: 412
Characters: 2391 (1990 without spaces)
Sentences: 27
Paragraphs: 6
Reading time: 1 min 47 sec at 230 wpm
```

It is five plain lines, ready to drop into an email or a ticket.

## What is saved

Just the words-per-minute value, in:

- `~/.config/tally/prefs.json` on Linux and macOS
- `%APPDATA%\tally\prefs.json` on Windows

The text you paste is never written to disk, which is intentional if you are checking something private.

## Where the counts can surprise you

- **Word counts differ between tools.** Word processors often treat "well-known" as one word, and some count "5-10" as two. tally counts a hyphenated run of letters or digits as one word. Expect a small gap against other counters.
- **Abbreviations count as sentence ends.** "Dr. Smith went home." is counted as two sentences, because a full stop is all tally looks at.
- **Decimals too.** "3.14" is split at the dot. If your text is full of numbers, treat the sentence count as approximate.
- **Languages without spaces** (Chinese, Japanese, Thai) are not segmented into words; a long unbroken run counts as one.
- **Emoji and combining marks** each count as characters of their own in the totals.
- **Markup is text.** HTML tags or Markdown symbols are counted as part of the content.

## Example uses

- Checking an essay against a 1,500-word limit, then trimming until the number turns right.
- Estimating how long a blog post takes to read, for the "5 min read" label.
- Timing a speech: set the speed to 140 and paste the script.
- Seeing whether you lean on the same word too often, from the Most used line.
- Verifying that a caption fits a character limit, using the character count with spaces.

## How the analysis is done

On every change the entire text is run through three regular expressions: one for words, one for sentences and one for paragraph breaks. Unique words come from a set of lower-cased words, and the top list from a simple dictionary count. The text widget's modified flag triggers the refresh, so typing, pasting, undoing and clearing all update the numbers without any polling. The whole calculation lives in a function called `analyse`, separate from the window code.

## Limits

No file open or save, no selection-only counts, no find, no per-language dictionaries, no readability score. Very large pastes (a few million characters) will make typing sluggish, since the whole text is re-analysed on each change.

## Frequently asked

*Does it handle accented letters?* Yes, letters are matched with Unicode rules.

*Why is the top-words list empty?* Words shorter than three letters and common function words are skipped, and a short text may have none left.

*Can I count only the selected text?* Not yet. Paste the portion on its own.

*Where do I change the reading speed permanently?* Just edit the box; it is saved when you quit.

## Ideas

1. Count for the selection only.
2. Open a text file from disk.
3. A readability score.
4. Character limit indicators for social posts.

## License

MIT, see LICENSE.
