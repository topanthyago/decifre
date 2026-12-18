# Contributing to Decifre

**English** · [Português (Brasil)](CONTRIBUTING.pt-BR.md)

You can start with a [layout](layouts/README.md), a documentation fix or a reproducible gesture failure. [Open an issue](https://github.com/topanthyago/decifre/issues/new/choose) describing the expected result and how to reproduce it. Use fictional sample text.

## Add a layout

1. Fork the repository and create a branch.
2. Open `molde.html`, expand **Customize layout** and load a JSON file from `layouts/`.
3. Save your profile as `layouts/short-name.json`. Choose a name that describes the change.
4. Run `./decifre --layout validate layouts/short-name.json` and check the DJ layer. Describe who benefits in the English and Portuguese layout catalogs.
5. For a different physical geometry, document paper and sensor dimensions before changing recognition. See the [architecture guide](docs/architecture.md).

## Code and tests

Prepare the [Linux environment](docs/installation.md). Run these checks from the project root without capturing a device.

```sh
sha256sum -c dados/SHA256SUMS
DECIFRE_LANG=en ./decifre --test
DECIFRE_LANG=pt-BR ./decifre --test
shellcheck decifre sessao
git diff --check
```

The tests select the default layout even if you have a custom one installed. Tk tests need X11 or XWayland. On a headless machine, use `xvfb-run -a ./decifre --test` to include them.

Test the template with Node.js and Chromium.

```sh
npm install --ignore-scripts --no-save --package-lock=false playwright@1.57.0
npx playwright install chromium
node scripts/test-molde.cjs
```

With Chrome already installed, skip the Chromium download and run `CHROME="$(command -v google-chrome)" node scripts/test-molde.cjs`. After geometry changes, run `node scripts/test-molde.cjs --export` to refresh all three reference SVGs and inspect the diff.

For desktop changes, check generated KDL with `niri validate -c file.kdl` and the plugin with `noctalia plugins lint integracoes/noctalia/decifre`. For MIDI, test touch, hold and release across deck changes. See the [DJ guide](docs/dj.md).

## Before opening a pull request

- Group related work into descriptive commits with reproducible steps.
- Add regression tests. Distinguish simulation from physical touchpad and audio checks.
- Keep English as the default and update Portuguese text alongside it. Preserve older command names and profiles where possible.
- Review `git diff --cached` and the file list. Exclude conversations, personal models, private screenshots and local paths.
- Document dictionary sources, terms and checksums under [dados](dados/README.md). Keep personal history out of shared data.
- Original contributions use the [MIT license](LICENSE). Third-party data keeps its own terms.
