# Decifre for Noctalia

**English** · [Português (Brasil)](README.pt-BR.md)

This Luau plugin uses API 32. The `decifre_mini` widget reads temporary state from `$XDG_RUNTIME_DIR/decifre-barra.json`. The `laptopan/decifre:panel` panel calls `~/decifre/decifre` for mode and preference changes. Labels follow the service language.

- **Click** to adjust modes, distances and actions.
- **Right-click** to toggle the current preview.
- **Super + Ctrl + F8** opens the same panel with the sample bindings.

Quickshell shows alternatives above the bar for up to 18 seconds even when the preview is closed. Suggested words stay out of the Noctalia state file.

See [installation](../../../docs/installation.md) and [usage](../../../docs/usage.md). From the project root, run `noctalia plugins lint integracoes/noctalia/decifre` to check the plugin.
