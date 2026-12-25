# Loading and configuration

<!-- agent-hint
covers: entry point, disable, file location, transformer order, rapidfuzz, Python interface
source: ovos_utterance_corrections_transformer/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, corrections.md
-->

This page tells you how OVOS loads the plugin, where the plugin finds its files and how to call it from Python.

## Load and disable

The package registers `ovos-utterance-corrections-plugin` in the entry point group `opm.transformer.text`. The default `mycroft.conf` of `ovos-config` lists that name under `utterance_transformers`. The stable release registers the name in the group `neon.plugin.text`, which `ovos-plugin-manager` also reads.

To disable the plugin, set `active` to `false`:

```json
{
  "utterance_transformers": {
    "ovos-utterance-corrections-plugin": {"active": false}
  }
}
```

The [settings](../README.md#configuration) go under a different name, `ovos-utterance-corrections`. `ovos-plugin-manager` 3.3.5a1 logs a warning that this name is not installed. The plugin reads the settings from it in spite of the warning.

## File location

The folder is `$XDG_DATA_HOME/mycroft/`. When `XDG_DATA_HOME` is not set, the folder is `~/.local/share/mycroft/`. The environment variable `OVOS_CONFIG_BASE_FOLDER` replaces the name `mycroft`.

The plugin reads the files and the settings when it loads. It does not write the files.

## Order among utterance transformers

The plugin has priority 1. The direction of the order depends on the version of ovos-core:

| ovos-core | Chain order | Position of priority 1 |
| :--- | :--- | :--- |
| 2.1.1 | From the highest number to the lowest | Near the end |
| 3.8.1a1 | From the lowest number to the highest | Near the start |

[ovos-utterance-normalizer](https://github.com/OpenVoiceOS/ovos-utterance-normalizer) also has priority 1, and the default configuration loads it. Thus the priority does not set which of the two runs first. Write your keys for the text that reaches the plugin.

ovos-core 3.8.1a1 also reads an `order` list:

```json
{
  "utterance_transformers": {
    "order": ["ovos-utterance-corrections-plugin", "ovos-utterance-normalizer"]
  }
}
```

With this list, only the listed plugins run, in the listed order. Add each other utterance transformer that you use.

## Similarity library

The whole-utterance step uses `rapidfuzz` through `ovos-utils`. An ovos-core installation has `rapidfuzz`, because `ovos-workshop` requires it. The plugin does not declare it.

Without `rapidfuzz`, `ovos-utils` logs an error and uses the ratio of Python `difflib.SequenceMatcher`. That ratio gives different scores, so `thresh` has a different effect. To use the plugin without ovos-core, install the library:

```bash
uv pip install rapidfuzz
```

## Use from Python

| Call | Result |
| :--- | :--- |
| `UtteranceCorrectionsPlugin(name="ovos-utterance-corrections", priority=1)` | Reads the settings and the three files. |
| `transform(utterances, context=None)` | Returns `(utterances, context)`. |

`name` is also the key of the settings. The regex and word steps change the list that you pass. The plugin adds nothing to the context.

The [README](../README.md#example) has an example.

---
[← Prev](corrections.md) · [Home](index.md)
