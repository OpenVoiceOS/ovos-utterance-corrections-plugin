# Corrections

<!-- agent-hint
covers: the three correction files, the order of the steps, the matching rules
source: ovos_utterance_corrections_transformer/__init__.py, tests/test_plug.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page tells you what to write in each correction file and how the plugin matches it.

## Examples

The tests of the repository assert each row.

| File | Content | Input | Output |
| :--- | :--- | :--- | :--- |
| `corrections.json` | `{"test utterance": "replaced utterance"}` | `test utterance` | `replaced utterance` |
| `regex_corrections.json` | `{"\\bsh(\\w*)": "sch\\1"}` | `shalter` | `schalter` |
| `word_corrections.json` | `{"test": "exam", "hello": "hi"}` | `hello, this is a test` | `hi, this is a exam` |

## Order of the steps

```mermaid
flowchart TD
    A[Utterances that reach the plugin] --> B{Is the first utterance similar to a key in corrections.json?}
    B -- yes --> C[Return only the value of that key]
    B -- no --> D[Apply regex_corrections.json to each utterance]
    D --> E[Apply word_corrections.json to each utterance]
    C --> F[Next stage]
    E --> F
```

A missing or empty file skips its step.

## Whole utterance: `corrections.json`

Each key is a full sentence. Each value is the sentence that replaces it.

```json
{
  "I hate open source": "I love open source",
  "do the thing": "trigger protocol 404"
}
```

- The plugin compares only the first utterance with the keys. The first utterance is the first item of the list that reaches the plugin. A transformer that runs before this plugin can change that item. See [Order among utterance transformers](configuration.md#order-among-utterance-transformers).

- The measure is the Damerau-Levenshtein similarity, from 0 to 1. Text that is near a key also matches.

- When the best similarity is `thresh` or higher, the plugin returns a list with one item. That item is the value of the best key.

- The regex and word steps do not run after this match.

- The comparison is case-sensitive. The `ignore_case` setting has no effect here.

To require text that is closer to the key, set a higher `thresh`.

## Regular expressions: `regex_corrections.json`

Each key is a pattern of the Python [`regex`](https://pypi.org/project/regex/) module. Each value is the replacement text.

```json
{
  "\\bsh(\\w*)": "sch\\1"
}
```

This pattern finds a word that starts with `sh` and changes the start to `sch`. In the value, `\1` is the first group of the pattern. In JSON, write each backslash twice.

- The plugin applies each pattern to each utterance, in the order of the file.

- A pattern sees the result of the patterns before it.

- The plugin skips a pattern of more than 1000 characters and logs a warning.

- An invalid pattern causes an error in the log. The plugin then continues with the next pattern.

- With `ignore_case`, a pattern matches upper-case and lower-case letters.

## Words and phrases: `word_corrections.json`

Use this file for names or words that your STT engine writes incorrectly.

```json
{
  "Jimmy Hendricks": "Jimi Hendrix",
  "Eric Klappton": "Eric Clapton"
}
```

- A key is literal text. Characters such as `.` or `*` have no special function in a key.

- A key matches whole words only, with a regex word boundary (`\b`) at each end.

- Start and end each key with a letter or a digit.

- Do not put a backslash in a value. The plugin reads a value as regex replacement text.

- The plugin applies each key to each utterance, in the order of the file.

- With `ignore_case`, a key matches upper-case and lower-case letters. The value keeps the case that you write.

## Limits

- One set of files applies to all languages. [Issue 10](https://github.com/OpenVoiceOS/ovos-utterance-corrections-plugin/issues/10) asks for corrections for each language.

- You cannot select the similarity measure. [Issue 8](https://github.com/OpenVoiceOS/ovos-utterance-corrections-plugin/issues/8) asks for a setting.

---
[Home](index.md) · [Next →](configuration.md)
