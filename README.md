# Utterance Corrections plugin

<!-- agent-hint
covers: install, mycroft.conf keys, correction files, one Python example
source: ovos_utterance_corrections_transformer/__init__.py, pyproject.toml, tests/test_plug.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) utterance transformer plugin corrects speech-to-text (STT) output before intent matching. You write the corrections in JSON files.

## Install

```bash
uv pip install ovos-utterance-corrections-plugin
```

Run the command in the environment that runs ovos-core. Then restart ovos-core.

The stable release on PyPI requires `ovos-plugin-manager` below 3.0.0. `ovos-plugin-manager` 3 is a prerelease. On a system that has it, use `uv pip install --prerelease=allow ovos-utterance-corrections-plugin`.

The plugin measures similarity with `rapidfuzz`, but does not declare it as a dependency. See [Similarity library](docs/configuration.md#similarity-library).

## Configuration

The default OVOS configuration loads the plugin. To change a setting, add this block to `mycroft.conf`:

```json
{
  "utterance_transformers": {
    "ovos-utterance-corrections-plugin": {},
    "ovos-utterance-corrections": {
      "thresh": 0.85,
      "ignore_case": true
    }
  }
}
```

The two names are different:

- `ovos-utterance-corrections-plugin` loads the plugin.
- `ovos-utterance-corrections`, without `-plugin`, holds the settings.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `thresh` | `0.85` | Minimum similarity, from 0 to 1, for a whole-utterance correction. |
| `ignore_case` | `true` | When `true`, regex and word corrections ignore letter case. The whole-utterance comparison is always case-sensitive. |

## Correction files

The plugin reads these files from `~/.local/share/mycroft/`. You create the files that you need.

| File | Effect |
| :--- | :--- |
| `corrections.json` | Replaces the whole utterance when it is similar to a key. |
| `regex_corrections.json` | Replaces each match of a regular expression. |
| `word_corrections.json` | Replaces whole words or phrases. |

The plugin applies them in the order of this table. A whole-utterance correction stops the other two steps. It reads the files when it loads, so restart ovos-core after you change one.

## Example

This example sets the three tables in memory. It does not change your files.

```python
from ovos_utterance_corrections_transformer import UtteranceCorrectionsPlugin

plugin = UtteranceCorrectionsPlugin()
plugin.db = {}
plugin.regex_db = {}
plugin.words_db = {"test": "exam", "hello": "hi"}

utterances, context = plugin.transform(["hello, this is a test"])
print(utterances)
```

```text
['hi, this is a exam']
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Corrections](docs/corrections.md) | The matching rules of the three files, with examples. |
| [Loading and configuration](docs/configuration.md) | Disable the plugin, set the order, find the files, use it from Python. |
| [Technical manual: utterance transformers](https://openvoiceos.github.io/beta-technical-manual/utterance-transformers/) | How OVOS runs utterance transformer plugins. |

## Related projects

- [ovos-utterance-normalizer](https://github.com/OpenVoiceOS/ovos-utterance-normalizer) is an utterance transformer that normalizes the text of an utterance.
- [ovos-dialog-normalizer-plugin](https://github.com/OpenVoiceOS/ovos-dialog-normalizer-plugin) normalizes dialog output.
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) defines the transformer plugin interface.

## License

Apache-2.0. See [LICENSE](LICENSE).
