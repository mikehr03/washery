# Releases and web flasher

[Deutsch](de/veroeffentlichen.md)

## Once

The web flasher runs on GitHub Pages, so the repository has to be public. Under Settings, Pages, choose "GitHub Actions" as
the source, ideally before the first release.

Protect `main`: Settings, Rules, Rulesets, "New ruleset", "Import a ruleset" and select
[`.github/ruleset-main.json`](../.github/ruleset-main.json). After that every change needs a pull request with green CI, and
force pushes and deletion are blocked. No second person has to approve. This also needs a public repository (or GitHub Pro).

## New release

With a new version of ESPHome or ESP-IDF, adjust the versions in `THIRD-PARTY-NOTICES.md` and the texts in `licenses/`.

1. Add a section `## 1.1.0 – 2027-01-31` to `CHANGELOG.md`, set the same `version` in `firmware/washery.yaml` and merge it.
2. Publish a release with the tag `v1.1.0` on `main` on GitHub. Leave "Set as a pre-release" off, also for beta versions
   (0.x), otherwise the web flasher and the "latest release" links do not find it.
3. GitHub builds the firmware for all boards, attaches the files to the release and then updates the
   [web flasher](https://mikehr03.github.io/washery/).

| File | Content |
|---|---|
| `washery-<version>-<board>.factory.bin` | ready-made firmware for each [board](protocols.md#boards) from `firmware/washery.factory.yaml` |
| `washery-<version>-<board>.ota.bin` | the same firmware for updates over Wi-Fi in the web interface |
| `washery-esphome-<version>.zip` | configuration for the ESPHome Builder |
| `washery-licenses-<version>.zip` | licenses and notices for the firmware files |
| `washery-enclosure-<version>.zip` | print files with instructions and license |
| `SHA256SUMS` | checksums |

On every change CI builds the same files with version 0.0.0, but only for the XIAO ESP32-C5. CI builds all boards when you
start it by hand under Actions. If only the web flasher fails, start the "Web-Flasher" workflow under Actions again.
