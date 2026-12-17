<img src="assets/icon.png" alt="Storytold-Symbol: ein aufgeschlagenes Buch mit Lesezeichen" width="96" height="96">

# Storytold

**Lokale Kreativarbeit. Native App-Engines. Verifizierte Dateiübergaben.**

Ein Plugin für Claude Code und Codex für die quelloffene ArtCraft **Craft App
Suite**: Ein `craft`-Skill steuert sechzehn lokale, headless laufende
Craft-MCP-Apps (Foto, Vektor, Video, RAW, PDF, Layout, Tabellen, Dokumente,
Folien, CAD, Audio, Motion, Interface-Design, prozedurale Materialien,
3D-Texturmalerei und 2D-Animation) über bereitgestellte Kopien und verifizierte
Exporte.

[![Latest release](https://img.shields.io/github/v/release/devsolux/storytold)](https://github.com/devsolux/storytold/releases/latest)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README.md) · **Deutsch** · [Türkçe](README.TR.md)

> **Danke, ArtCraft-Team!** Storytold baut auf der Craft App Suite auf, die das
> [ArtCraft](https://getartcraft.com/)-Team als freie, quelloffene Software
> veröffentlicht hat: sechzehn Kreativ-Apps, jede von Grund auf neu geschrieben.
> Wir sind dankbar für diese Großzügigkeit. Ohne ihre Arbeit gäbe es diese
> Integration nicht.
>
> ❤️ **ArtCraft-Team** 💚

## Storytold Video Studio

[Storytold Video Studio](https://github.com/devsolux/storytold-video-studio) ist das
Begleitprojekt für die Videoproduktion. Ihr KI-Host (Claude Code, Codex und
andere) führt Regie: Er macht aus einem Briefing einen freigegebenen Plan und
steuert die nativen Craft-Apps über direkte MCP-Verbindungen; FilmCraft verwaltet
dabei die bearbeitbare Timeline und den finalen Export. Video Studio übernimmt
Storytolds geprüften App-Katalog und dessen Startregeln, erkennt jede installierte
CLI an ihrem SHA-256 und prüft jede Datei, die eine App zurückgibt; Apps
installiert oder registriert es nie selbst. Installieren und registrieren Sie die
benötigten Apps mit Storytolds `setup` und folgen Sie anschließend dem
[Schnellstart](https://github.com/devsolux/storytold-video-studio#quick-start) von Video Studio.

## Inhalt

- [Überblick](#überblick)
- [Schnellstart](#schnellstart)
- [Installation](#installation)
- [Die Craft App Suite](#die-craft-app-suite)
- [Native Apps einrichten](#native-apps-einrichten)
- [Aktualisieren und entfernen](#aktualisieren-und-entfernen)
- [Wo was liegt](#wo-was-liegt)
- [Sicher arbeiten](#sicher-arbeiten)
- [Entwicklung](#entwicklung)
- [Verifikationsstand](#verifikationsstand)
- [Repository-Übersicht](#repository-übersicht)
- [Lizenz und Zugehörigkeit](#lizenz-und-zugehörigkeit)

## Überblick

Storytold ist das lokale Integrationskit von Devsolux für die sechzehn
bestehenden Craft-CLI-MCP-Server. Ein kompakter `craft`-Skill leitet den Host
an; jede App behält ihre eigenen Schemas, ihren Bearbeitungszustand, ihr
Rendering und ihre Speichersemantik. Deterministische Helfer installieren und
pinnen die CLIs auf ausdrücklichen Befehl, stellen Dateien bereit, erzeugen
evidenzgebundene Konfiguration und prüfen Artefakte innerhalb klar benannter
Grenzen.

```text
Nutzer + Claude Code / lokaler Codex
           │  ein craft-Skill; native Tool-Erkennung und Freigaben
           ├── stdio ── PhotoCraft, VectorCraft, FilmCraft, LightCraft
           ├── stdio ── PdfCraft, EffectCraft, DesignCraft, GridCraft
           ├── stdio ── WordCraft, DeckCraft, CADCraft, SoundCraft
           └── stdio ── FigCraft, MaterialCraft, TextureCraft, AniCraft
                                │
                      native Engines → dauerhafte Dateien
```

**Was es ist**

- Ein anleitender Skill, sechzehn bei Bedarf geladene App-Karten und zwei
  Workflow-Anleitungen.
- Sechzehn direkte, native stdio-MCP-Registrierungen, eine pro App und Host.
- Eine Python-CLI nur mit der Standardbibliothek (`storytold.py`), die die
  Craft-CLIs installiert, verifiziert, pinnt, prüft und registriert, aber nur,
  wenn du sie ausführst.

**Was es nicht ist**

- Kein Gateway-MCP-Server, kein Daemon, kein Router und kein zweiter KI-Agent.
- Keine mitgelieferten Binärdateien: Die Plugin-Installation fügt Anleitung,
  das geprüfte Release-Manifest und inaktive Vorlagen hinzu, niemals
  ausführbare Dateien, Berechtigungen oder laufende MCP-Prozesse.
- Kein entfernter ChatGPT-Connector. Die lokale Codex-Unterstützung ist eine
  ergänzende Paketierungs- und Konfigurationsanpassung.
- Keine OS-Sandbox. Siehe [Sicher arbeiten](#sicher-arbeiten) und
  [SECURITY.md](SECURITY.md).

## Schnellstart

**1. Plugin für Ihren Host installieren:**
[Claude Code](#claude-code), [Codex CLI](#codex-cli),
[Antigravity CLI](#antigravity-cli),
[DeepSeek Harness Desktop](#deepseek-harness-desktop) oder
[ein anderer Host](#weitere-hosts). [Installation](#installation) beschreibt die
Schritte für jeden Host.

**2. Native Apps installieren.** Aus einem Klon oder aus dem installierten
Plugin-Verzeichnis (`<home>/plugins/cache/devsolux-storytold/storytold/<version>/`
unter `~/.claude` bzw. `~/.codex`) eine App oder alle sechzehn einrichten:

```bash
python3 storytold.py setup --app photocraft
```

```bash
python3 storytold.py setup --all --acknowledge-unconfined
```

**3. Eine neue Host-Sitzung starten** und den `craft`-Skill nutzen:
`/storytold:craft` in Claude Code, `storytold:craft` aus der Skill-Auswahl von
Codex und anderswo so, wie der Abschnitt des Hosts unter
[Installation](#installation) es beschreibt.

`python3 storytold.py doctor` meldet je App die gefundene Desktop-App, CLI und
Host-Registrierung und gibt für alles Fehlende den genauen `setup`-Befehl aus,
für eine Installation hinter ihrem Pin (`registered_outdated`) den Befehl
`setup --upgrade`; der Skill bietet denselben Befehl im Chat an, wenn ein Server
nicht verbunden ist.

## Installation

Storytold wird aus dem öffentlichen Repository
[devsolux/storytold](https://github.com/devsolux/storytold) installiert: Plugin
`storytold`, Marketplace `devsolux-storytold`, generierte Laufzeit
`plugins/storytold/`. Diese Laufzeit ist eingecheckt, daher baut kein Host bei
der Installation etwas. Die Hosts stehen in fester Reihenfolge; wählen Sie
Ihren, keiner hängt von einem anderen ab. Das Plugin bringt den `craft`-Skill,
seine Referenzen und das Release-Manifest, nie Craft-Binärdateien, MCP-Server
oder Berechtigungen. `setup` installiert die Craft-CLIs und registriert sie nur
bei Claude Code und Codex ([Native Apps einrichten](#native-apps-einrichten)).
Das [Quellenverzeichnis](docs/source-ledger.md) hält die Paketierungs- und
Installationsquellen jedes Hosts fest.

### Claude Code

Benötigt die Claude-Code-CLI; `claude plugin validate --strict` lief zuletzt mit
Claude Code 2.1.282 erfolgreich. Claude Code erwartet **plugin@marketplace** und
installiert im Benutzerbereich:

```bash
claude plugin marketplace add https://github.com/devsolux/storytold
claude plugin install storytold@devsolux-storytold
```

Starten Sie eine neue Sitzung; der Skill heißt `/storytold:craft`. Aktualisieren,
dann entfernen:

```bash
claude plugin marketplace update devsolux-storytold
claude plugin update storytold@devsolux-storytold
```

```bash
claude plugin uninstall storytold@devsolux-storytold
```

Aus einem Quell-Checkout installiert `make install-claude-local` stattdessen den
lokalen Marketplace.

### Codex CLI

Benötigt eine Codex-CLI mit `codex plugin`-Marketplaces. Auch Codex erwartet
**plugin@marketplace**:

```bash
codex plugin marketplace add devsolux/storytold
codex plugin add storytold@devsolux-storytold
```

Starten Sie eine neue Sitzung und wählen Sie `storytold:craft` in der
Skill-Auswahl. Codex kennt kein `plugin update`: `marketplace upgrade`
aktualisiert den Git-Snapshot, und ein erneutes `plugin add` installiert daraus
die neuere Version. Aktualisieren, dann entfernen:

```bash
codex plugin marketplace upgrade devsolux-storytold
codex plugin add storytold@devsolux-storytold
```

```bash
codex plugin remove storytold@devsolux-storytold
```

Aus einem Quell-Checkout installiert `make install-codex-local` stattdessen den
lokalen Marketplace.

### Antigravity CLI

Benötigt Antigravity CLI 1.5.9 oder neuer, das erste CLI-Release, das Pakete
nach Agent Plugins 1.0.0 liest; installieren Sie es über
[Antigravitys Einstiegsseite](https://antigravity.google/docs/getting-started/?tab=cli).
Antigravity liest das portable `plugin.json`: Sein `$schema` wählt die Semantik
von Agent Plugins, und der Skill wird aus `skills/craft/` geladen. Storytold
liefert kein Overlay `.antigravity-plugin/`, das Vorrang vor diesem Manifest
hätte. `agy plugin install` nimmt eine GitHub-URL nur an, wenn das Plugin im
Wurzelverzeichnis des Repositorys liegt; das von Storytold liegt in
`plugins/storytold/`, daher wird aus einem Clone installiert:

```bash
git clone https://github.com/devsolux/storytold.git
agy plugin validate --strict "$PWD/storytold/plugins/storytold"
agy plugin install "$PWD/storytold/plugins/storytold"
```

`--strict` scheitert an Warnungen wie an Fehlern. Ohne Overlay gibt es kein
überdecktes Manifest, vor dem gewarnt würde; ob Antigravity auch vor den
Dateien anderer Hosts im Plugin warnt (`.claude-plugin/`, `.cursor-plugin/`,
`package.json`, `cordis.patch.yml`), ist nicht dokumentiert, und der Befehl lief
noch nicht. `agy plugin validate` ohne `--strict` scheitert weiterhin an jedem
Fehler. Das Plugin wird im Benutzerbereich installiert, in
`~/.gemini/config/plugins/storytold/`; `agy plugin list` zeigt es, und
`agy plugin list --json` sollte einen Skill, `craft`, und keinen MCP-Server,
Agent, keine Regel und keinen Hook melden. Antigravity listet das Plugin als
`storytold`, ohne Logo: Das waren Felder des Overlays, und das portable Manifest
hat keine dafür. Antigravity dokumentiert keinen Update-Befehl: Clone
aktualisieren, `agy plugin uninstall storytold` ausführen und erneut
installieren. Aus einem Quell-Checkout führt `make install-antigravity-local`
dieselbe Installation aus. `setup` registriert keine Server bei Antigravity;
fügen Sie jeden selbst mit `agy mcp add` hinzu, mit Befehl und Argumenten aus
`config/portable.mcp.example.json` und den Pfaden, die `setup --list` ausgibt.
Noch kein Antigravity-Host hat Storytold validiert oder geladen.

### DeepSeek Harness Desktop

[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (DSH)
Desktop, erhältlich auf seiner
[Releases-Seite](https://github.com/deepseek-ai/deepseek-harness/releases),
installiert Plugins als npm-*Bundles* in sein eigenes Profil `desktop`. Das
generierte `plugins/storytold/` ist ein solches Bundle: Sein `package.json`
deklariert eine Patch-Ebene, `cordis.patch.yml`, die das mitgelieferte
`skills/` über den eigenen Dateisystem-Skill-Provider von DSH einbindet. Es
enthält keinen Code, keine Installationsskripte und keine Abhängigkeiten. Es
setzt DSH 0.2.2-rc.5 oder neuer voraus, bis zu den 0.3.x-Releases
(`engines.dsh` ist `>=0.2.2-rc.5 <0.4.0-0`); jede andere Version lehnt DSH ab.
Jedes DSH-Release ist bisher ein GitHub-Pre-Release; 0.3.0-rc.1 und 0.3.0-rc.2
wurden im Quelltext gelesen. Das Bundle am Release 1.6.11 deklariert noch
`<0.3.0-0`, daher lehnt DSH 0.3.0 es beim Hinzufügen ab und überspringt es beim
Start; unter DSH 0.3.0 bauen Sie das Bundle wie unten gezeigt aus einem Clone.

Jedes [Release](https://github.com/devsolux/storytold/releases/latest) seit 1.6.11 enthält das eigenständige Bundle,
`storytold-<version>-dsh.tgz`, samt Prüfsummendatei. Laden Sie beide in einen
Ordner und prüfen Sie das Tarball dort:

```bash
shasum -a 256 -c storytold-<version>-dsh.tgz.sha256
```

Unter Linux leistet `sha256sum -c` dasselbe. Oder bauen Sie dieselben Bytes aus
einem Clone mit Python 3.11 oder neuer; der letzte Befehl gibt den absoluten
Pfad des Tarballs aus:

```bash
git clone https://github.com/devsolux/storytold.git
cd storytold
python3 scripts/build.py dsh
```

Öffnen Sie in Desktop **Plugins**, wählen Sie **Add plugin**, geben Sie den
absoluten Pfad des Tarballs ein und installieren Sie. **Installed** führt danach `storytold`, dessen
Seite eine Zeile zeigt, `storytold-skills`; starten Sie eine neue Sitzung und
prüfen Sie, dass der Skill-Katalog `craft` enthält. Ohne Build geben Sie
stattdessen den absoluten Pfad des Verzeichnisses `plugins/storytold` im Clone
ein; DSH verlinkt dann den Clone, der daher an seinem Ort bleiben muss.

Der mitgelieferte `dsh`-Befehl von Desktop verwaltet dasselbe Profil, wie das
README von Desktop dokumentiert: Desktop einmal starten, vollständig beenden,
`dsh plugin --profile desktop add /absoluter/pfad/zu/storytold-<version>-dsh.tgz`
ausführen und Desktop wieder öffnen. Zum Aktualisieren das neuere Tarball laden oder
bauen, das Bundle entfernen und das neue Tarball hinzufügen; ein bereits
installiertes Bundle lehnt DSH beim Hinzufügen ab. Zum Entfernen `storytold` auf der Seite **Plugins** deinstallieren
oder bei geschlossenem Desktop `dsh plugin --profile desktop remove storytold`
ausführen.

Das Bundle wird pro Profil installiert, und sein Provider liest nur das
`skills/` des Pakets, auf dem Rang für mitgelieferte Skills: Ein Projekt- oder
Benutzer-Skill namens `craft` in `.dsh/skills/`, `.agents/skills/`,
`~/.dsh/skills/` oder `~/.agents/skills/` hat Vorrang. In DSH 0.3.0 sieht eine
Sitzung, die ihre Werkzeuge auf einem entfernten Ausführungshost ausführt, bei
ausgeschaltetem Hostwechsel keine lokale Skill-Wurzel, auch diese nicht. Wird
dieses Repository
als DSH-Arbeitsbereich geöffnet, wird der Skill nicht erkannt, denn er liegt in
`skills/`. `setup` registriert die Craft-MCP-Server nicht bei DSH, DSH aktiviert
standardmäßig keinen MCP-Server, und dieses Bundle fügt keinen hinzu. Die
DSH-CLI installiert dasselbe Bundle in ihre eigenen, getrennten Profile mit
`dsh plugin --profile <profil> add <absoluter pfad>`; danach zeigt
`dsh --profile <profil> --dump-config` seine Ebene `storytold` (die Dump-Optionen
lehnen das Profil `desktop` ab). DSH 0.2.2-rc.5 und 0.3.0-rc.1 haben den Patch
schreibgeschützt zusammengesetzt; noch kein DSH-Host hat das Bundle installiert
oder geladen.

### Weitere Hosts

**GitHub Copilot CLI** liest dasselbe portable `plugin.json`, das Vorrang vor
seinen anderen Manifest-Orten hat, und den Claude-Katalog in
`.claude-plugin/marketplace.json`; daher nimmt es ebenfalls
**plugin@marketplace**:

```bash
copilot plugin marketplace add devsolux/storytold
copilot plugin install storytold@devsolux-storytold
```

`copilot plugin list` zeigt es, `copilot plugin update storytold` aktualisiert
und `copilot plugin uninstall storytold` entfernt es. Diese Befehle folgen
GitHubs
[CLI-Plugin-Referenz](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference);
noch keine Copilot CLI hat sie ausgeführt.

**VS Code** mit GitHub Copilot installiert dasselbe portable Plugin aus einem
Ordner, im Copilot-Harness und mit aktivierten Agent-Plugins
(`chat.plugins.enabled`). Klonen Sie das Repository, führen Sie in der
Befehlspalette **Chat: Install Plugin from Source** aus und geben Sie den
absoluten Pfad von `plugins/storytold` im Clone ein. Die Plugins-Seite listet
dann `storytold`; in einer neuen Copilot-Sitzung heißt der Skill
`/storytold:craft`. Zum Entfernen öffnen Sie das Plugin auf der Plugins-Seite
und wählen **Uninstall**. VS Codes
[Dokumentation zu Agent-Plugins](https://code.visualstudio.com/docs/agent-customization/agent-plugins)
nennt die Katalogdateien seiner Marketplaces nicht, daher steht hier kein
Marketplace-Weg, und ob eine Ordner-Installation kopiert oder verlinkt wird, ist
nicht dokumentiert. Das Repository liefert kein `.vscode/settings.json` mehr:
dessen Zuordnung `chat.agentSkillsLocations` ist veraltet und erreichte nur den
Local-Harness von VS Code, der im Februar 2027 entfällt. In VS Code nicht
ausgeführt.

**Plugin-ZIP.** Jedes GitHub-Release hängt `storytold-<version>-plugin.zip` mit
seiner `.sha256`-Datei an, und `make dist` erzeugt dasselbe ZIP aus einem Klon des
Release-Commits und liest es danach zurück. Entpackt ist das ZIP der Ordner
`plugins/storytold` selbst, mit beiden Manifesten in seiner Wurzel und ohne
umhüllenden Ordner; ein Host, der aus einem Ordner installiert (Antigravity, VS
Code), nimmt den entpackten Ordner anstelle von `plugins/storytold` des Klons.
Vergleiche die Prüfsumme vor dem Entpacken.

**Cursor** behält `.cursor-plugin/plugin.json` und
`.cursor-plugin/marketplace.json` unverändert, und **Windsurf** behält
`.windsurf/rules/craft.md` und `.windsurf/workflows/craft.md`, die einen als
Arbeitsbereich geöffneten Checkout auf denselben `craft`-Skill verweisen. Ihre
Modernisierung ist blockiert: Cursors Dokumentationsadressen leiten auf
`docs.grok.com` um und die von Windsurf auf `docs.devin.ai`, daher ließ sich das
aktuelle Format keines der beiden Produkte lesen, und kein Cursor- oder
Windsurf-Host hat diese Dateien geladen.

`setup` registriert die Craft-MCP-Server nur bei Claude Code und Codex;
anderswo registrieren Sie einen Server selbst mit
`config/portable.mcp.example.json` als Vorlage.

`.gemini/` ist keine Plugin-Installation: Es konfiguriert das
Pull-Request-Review von Gemini Code Assist für dieses Repository und wirkt nur,
wo diese GitHub-App installiert ist.

## Die Craft App Suite

Der ArtCraft Launcher installiert die **Craft App Suite**: freie, quelloffene
Kreativwerkzeuge des [ArtCraft](https://getartcraft.com/)-Teams, jedes von
Grund auf in Rust geschrieben und jedes eigenständig nutzbar. Die Spalte
**Dateizugriff** zeigt, wie Storytold den MCP-Server jeder App startet.

| | App | Wofür | Dateizugriff | Code | Mehr |
|:-:|---|---|---|---|---|
| <img src="https://raw.githubusercontent.com/storytold/photocraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.photocraft.png" alt="" width="32" height="32"> | **PhotoCraft** | Bildbearbeitung: Ebenen, Masken, Text und echte PSD-Dateien | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/photocraft) | [Website](https://getartcraft.com/apps/photocraft) |
| <img src="https://raw.githubusercontent.com/storytold/vectorcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.vectorcraft.png" alt="" width="32" height="32"> | **VectorCraft** | Vektorillustration | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/vectorcraft) | [Website](https://getartcraft.com/apps/vectorcraft) |
| <img src="https://raw.githubusercontent.com/storytold/filmcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.filmcraft.png" alt="" width="32" height="32"> | **FilmCraft** | Videoschnitt, Farbe und Ton | Benutzerweit | [GitHub](https://github.com/storytold/filmcraft) | [Website](https://getartcraft.com/apps/filmcraft) |
| <img src="https://raw.githubusercontent.com/storytold/lightcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.lightcraft.png" alt="" width="32" height="32"> | **LightCraft** | Fotobibliothek und RAW-Entwicklung | Benutzerweit | [GitHub](https://github.com/storytold/lightcraft) | [Website](https://getartcraft.com/apps/lightcraft) |
| <img src="https://raw.githubusercontent.com/storytold/pdfcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.pdfcraft.png" alt="" width="32" height="32"> | **PdfCraft** | PDFs lesen, ordnen und schützen | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/pdfcraft) | [Website](https://getartcraft.com/apps/pdfcraft) |
| <img src="https://raw.githubusercontent.com/storytold/effectcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.effectcraft.png" alt="" width="32" height="32"> | **EffectCraft** | Motion Graphics und visuelle Effekte | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/effectcraft) | [Website](https://getartcraft.com/apps/effectcraft) |
| <img src="https://raw.githubusercontent.com/storytold/designcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.designcraft.png" alt="" width="32" height="32"> | **DesignCraft** | Seitenlayout und Publishing | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/designcraft) | [Website](https://getartcraft.com/apps/designcraft) |
| <img src="https://raw.githubusercontent.com/storytold/gridcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.gridcraft.png" alt="" width="32" height="32"> | **GridCraft** | Tabellenkalkulation und Daten | Benutzerweit | [GitHub](https://github.com/storytold/gridcraft) | [Website](https://getartcraft.com/apps/gridcraft) |
| <img src="https://raw.githubusercontent.com/storytold/wordcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.wordcraft.png" alt="" width="32" height="32"> | **WordCraft** | Textverarbeitung und Dokumente | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/wordcraft) | [Website](https://getartcraft.com/apps/wordcraft) |
| <img src="https://raw.githubusercontent.com/storytold/deckcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.deckcraft.png" alt="" width="32" height="32"> | **DeckCraft** | Präsentationen und Folien | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/deckcraft) | [Website](https://getartcraft.com/apps/deckcraft) |
| <img src="https://raw.githubusercontent.com/storytold/cadcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.cadcraft.png" alt="" width="32" height="32"> | **CADCraft** | Computergestütztes Konstruieren (CAD) | Benutzerweit | [GitHub](https://github.com/storytold/cadcraft) | [Website](https://getartcraft.com/apps/cadcraft) |
| <img src="https://raw.githubusercontent.com/storytold/soundcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.soundcraft.png" alt="" width="32" height="32"> | **SoundCraft** | Audioaufnahme und -bearbeitung | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/soundcraft) | [Website](https://getartcraft.com/apps/soundcraft) |
| <img src="https://raw.githubusercontent.com/storytold/figcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.figcraft.png" alt="" width="32" height="32"> | **FigCraft** | Interface-Design und Prototyping | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/figcraft) | [Website](https://getartcraft.com/apps/figcraft) |
| <img src="https://raw.githubusercontent.com/storytold/materialcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.materialcraft.png" alt="" width="32" height="32"> | **MaterialCraft** | Prozedurale PBR-Materialien als Node-Graphen | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/materialcraft) | [Website](https://getartcraft.com/apps/materialcraft) |
| <img src="https://raw.githubusercontent.com/storytold/texturecraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.texturecraft.png" alt="" width="32" height="32"> | **TextureCraft** | 3D-Texturmalerei, Baking und PBR-Export | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/texturecraft) | [Website](https://getartcraft.com/apps/texturecraft) |
| <img src="https://raw.githubusercontent.com/storytold/anicraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.anicraft.png" alt="" width="32" height="32"> | **AniCraft** | 2D-Vektoranimation: Zeitleisten, Keyframes und Tweens | Lese-/Schreibwurzeln | [GitHub](https://github.com/storytold/anicraft) | [Website](https://getartcraft.com/apps/anicraft) |

- **Lese-/Schreibwurzeln** (zwölf Apps): mit nativen Wurzel-Flags gestartet, die
  ihnen erlauben, den Workspace zu lesen und nur in dessen Verzeichnis
  `outputs/` zu schreiben. PdfCraft behält zusätzlich seine einzelne
  `--root` auf dem Workspace; beide gelten. Lädt TextureCraft ein
  `.mcraft`-Paket, startet es `materialcraft-cli` außerhalb dieser Wurzeln,
  und öffnet MaterialCraft ein Paket, liest es die `.sbs`-Dateien, die es
  instanziiert, wo immer sie liegen. AniCraft startet für Video-Export und
  -Import `ffmpeg` außerhalb der Wurzeln.
- **Benutzerweit** (vier Apps): ohne Wurzel-Flags gestartet, daher können
  sie alles lesen und schreiben, was dein OS-Benutzer darf. `setup`
  installiert und registriert sie nur mit `--acknowledge-unconfined`; nutze
  sie für unkritische Arbeit oder lass sie unter OS-Isolation laufen.

## Native Apps einrichten

Der MCP-Server jeder App ist ihre CLI, `<app>-cli`. Weder das Plugin noch die
Desktop-App stellt sie bereit oder registriert sie; bis sie eingerichtet ist,
meldet der Skill zu Recht, dass die nativen Werkzeuge der App nicht verbunden
sind. `setup` unterstützt macOS (universal), Linux x86_64 und Windows x64 und
erfordert Python 3.11+.

### Was `setup` tut

Für jede ausgewählte App durchläuft `setup` diese Schritte:

1. Herunterladen des für deine Plattform in
   [`config/releases.json`](config/releases.json) gepinnten Archivs (der
   macOS-CLI-Zip, des Linux-Tarballs oder der portablen Windows-Zip).
2. Prüfen gegen dieses Manifest **und** die `SHA256SUMS.txt` des Releases, dann
   Entnahme genau der einen `<app>-cli`.
3. Verifizieren der Herkunft (siehe [Herkunft](#herkunft)).
4. Bereitstellen des Kandidaten neben der aktiven Installation und Ausführen von
   Preflight sowie der Prüfung über das offizielle MCP-SDK: initialize,
   tools/list und ein Nur-Lese-Aufruf.
5. Erst dann Befördern nach `~/.local/opt/craft/bin` (bzw.
   `%LOCALAPPDATA%\Storytold\craft\bin` unter Windows) und Pinnen des
   Binär-Hashes in einem privaten Lock.
6. Registrieren des Servers bei jeder Host-CLI im PATH (`codex mcp add`,
   `claude mcp add --scope user`).

Ein Kandidat, der an irgendeinem Schritt scheitert, lässt die bisherige
Binärdatei, ihren Pin und die Registrierungen unberührt; ein Upgrade, das
zwischen dem Ersetzen der Datei und dem Neuschreiben des Locks unterbrochen
wurde, bringt der nächste Lauf in einen konsistenten Zustand. Ein erneutes
`setup` ist idempotent: Eine App, deren installierte Binärdatei zu ihrem Pin und
zum Manifest passt, wird übersprungen, und eine passende Registrierung bleibt
bestehen. Nichts läuft, ohne dass du es aufrufst. Starte danach eine neue
Host-Sitzung.

### Optionen

| Option | Wirkung |
|---|---|
| `--app <app>` / `--all` | Eine App auswählen (wiederholbar) oder alle sechzehn. |
| `--acknowledge-unconfined` | Auch die vier benutzerweiten Apps installieren und registrieren. Kein Nachweis von Isolation. |
| `--host {codex,claude}` | Nur beim genannten Host registrieren (Standard: jede Host-CLI im PATH); ein genannter Host, der nicht im PATH ist, lässt den Lauf fehlschlagen. |
| `--dry-run` | Vorschau darauf, was ein echter Lauf je App täte (`keep`, `install`, `upgrade`, `skip` oder `refuse`, ein Download nur, wo einer nötig ist, jede Registrierung) und ob er durchliefe (sonst Exit-Status 1), oder, mit `--remove`, genau auf das, was entfernt würde. Ändert nichts. |
| `--list` | Manifest-, Installations-, Pin- und Registrierungsstand sowie die verwendeten Pfade anzeigen. |
| `--upgrade` | Eine App mit geändertem Pin auf das Manifest-Release bringen. |
| `--replace` | Einen gleichnamigen Server neu registrieren, der woanders hinzeigt; der alte Eintrag wird wiederhergestellt, wenn der neue nicht hinzugefügt werden kann. |
| `--remove` | Nur die Benutzer-Registrierungen aufheben, die `setup` selbst geschrieben hat (gleicher Befehl und gleiche Argumente, App noch gepinnt), und nur eine Binärdatei löschen, deren Bytes zum Lock passen und die keine verbleibende Registrierung bei irgendeinem Host mehr startet; alles andere wird gemeldet und bleibt. |
| `--skip-probe` | Registrieren, ohne die Binärdatei auszuführen, und das auch so melden. |
| `--trust-upstream-sums` | Linux/Windows: allein auf Basis von Manifest und `SHA256SUMS.txt` fortfahren, wenn kein Sigstore-Bundle oder cosign verfügbar ist; wird im Lock vermerkt. |

`python3 storytold.py setup --help` listet die übrigen Pfad- und
Timeout-Overrides. Andere Plattformen, abgeschottete Rechner und eigene Pins
nutzen die manuelle Kette in [Betrieb](docs/operations.md): herunterladen, Lock,
`preflight`, `probe`, `configure`, registrieren.

### Herkunft

Unter macOS muss die Binärdatei vom ArtCraft-Team bei Apple notarisiert sein.
Upstream signiert Linux- und Windows-Builds nicht, daher signiert der
[Release-Workflow](.github/workflows/releases.yml) jede gepinnte CLI
schlüssellos mit [Sigstore cosign](https://docs.sigstore.dev/) unter seiner
eigenen GitHub-Identität und committet die Bundles nach
[`config/signatures.json`](config/signatures.json). Unter Linux und Windows
verifiziert `setup` dieses Bundle vor der Installation mit `cosign verify-blob`
(cosign zuerst installieren); macOS verifiziert es ebenfalls, wenn cosign
vorhanden ist. Solange ein Release kein Bundle hat oder cosign fehlt, fährt
`--trust-upstream-sums` allein auf Basis von Manifest und `SHA256SUMS.txt` fort
und vermerkt das im Lock.

### Release-Aktualisierung auf Abruf

`make github-run-workflow` startet den Release-Workflow. Einen Zeitplan hat er
nicht; neue Craft-Releases erreichen Storytold also nur, wenn der Betreiber ihn
startet. Der Workflow prüft das neueste Release jeder App, schreibt das Manifest
neu, signiert neue CLIs, baut das Plugin neu, führt die Checks und das echte
`setup` auf Linux-, Windows- und macOS-Runnern aus und öffnet zur Prüfung einen
Pull Request auf `bot/releases` (setze die Repository-Variable
`STORYTOLD_AUTO_MERGE=true`, um grüne Läufe automatisch zu mergen). Ein Lauf,
der einen Pin bewegt, erhöht außerdem die Patch-Version von Storytold und
schreibt den Changelog-Abschnitt dieses Releases; das Mergen veröffentlicht das
GitHub-Release `v<version>` mit Plugin-ZIP, Quell-ZIP und
DeepSeek-Harness-Tarball, gebaut aus dem gemergten Commit. Nutzer erhalten die
neuen Pins mit dem nächsten Plugin-Update.

## Aktualisieren und entfernen

### Aktualisieren

Die Aktualisierung hat zwei Schritte. Zuerst das Plugin mit den Befehlen Ihres
Hosts unter [Installation](#installation) aktualisieren. Ein Plugin-Update
bringt Skill, Doku und das aktualisierte Release-Manifest; installierte CLIs und
Host-Registrierungen bleiben unberührt, und das Plugin-Verzeichnis trägt danach
die neue Versionsnummer.

Danach die Craft-CLIs nachziehen. `--list` zeigt, welche Pins sich bewegt haben
(`manifest_commit_pinned: false`); `--all --upgrade` lädt nur diese Apps
erneut, verifiziert und prüft sie erneut und lässt die Registrierungen
unverändert:

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --list
```

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --all --upgrade --acknowledge-unconfined
```

Ändert ein Release die Startargumente einer App (WordCrafts Wurzel-Flags in
1.5.0, SoundCrafts in 1.5.2, DeckCrafts, DesignCrafts, FigCrafts und PdfCrafts
in 1.5.4; `--headless` für FigCraft, PhotoCraft, TextureCraft, WordCraft,
MaterialCraft und LightCraft nach 1.6.12), ergänze `--replace`, damit die
abweichende Registrierung neu geschrieben wird; ohne das Flag meldet `setup` die
Abweichung nur und lässt sie stehen. SoundCraft beachtet seine Wurzeln erst ab
0.7.0, daher wird ein älteres installiertes SoundCraft abgelehnt, bis `setup
--app soundcraft --upgrade --replace` es aktualisiert; dasselbe gilt für
DeckCraft vor 0.8.0, DesignCraft vor 0.9.0, FigCraft vor 0.7.0 und PdfCraft vor
0.9.0, die die Flags ablehnen, sowie für FigCraft vor 0.19.0, PhotoCraft vor
0.24.0, TextureCraft vor 0.7.0, WordCraft vor 0.20.2 und MaterialCraft vor
0.5.0, die `--headless` ablehnen. AniCraft vor 0.3.0 ignoriert die Wurzel-Flags
wie früher SoundCraft, und ein AniCraft nach 0.3.0 kann ein einfaches `mcp` an
das offene Fenster weiterleiten; daher wird nur 0.3.0 angenommen, bis eine
geprüfte Katalogänderung es mit `--headless` startet. Aus demselben Grund bleiben
FilmCraft, PdfCraft, EffectCraft, GridCraft, DesignCraft und CADCraft auf ihren
aktuellen Pins: ein neueres Release wird abgelehnt, bis diese Änderung auch für
sie kommt.

### Entfernen

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --remove --all
```

Danach das Plugin mit dem Befehl Ihres Hosts unter [Installation](#installation)
deinstallieren. `setup --remove --all` hebt zuerst die Registrierung der
sechzehn von Storytold verwalteten CLIs auf und löscht sie samt Pins. Workspace und Ausgaben bleiben,
ebenso alles, was das Lock nicht als von Storytold installiert ausweist. Ein
bloßes Deinstallieren des Plugins ließe die Server registriert und lauffähig
zurück.

## Wo was liegt

Das Plugin-Verzeichnis enthält nur Code, Doku und das Release-Manifest. `setup`
hält alles, was es installiert, außerhalb davon, sodass ein Plugin-Update oder
eine Deinstallation nie eine CLI löschen, zurückstufen oder austauschen kann,
und eine installierte Kopie beiden Hosts dient. `python3 storytold.py setup
--list` gibt die verwendeten Pfade aus.

| Wo (macOS/Linux) | Windows | Was | Geschrieben von |
|---|---|---|---|
| `~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/`, ebenso unter `~/.claude` | ebenso unter `%USERPROFILE%` | Das Plugin: `craft`-Skill, Doku, `storytold.py`, `config/releases.json`, `config/signatures.json`. Keine Binärdateien. | `codex plugin add` / `claude plugin install` |
| `~/.local/opt/craft/bin/` | `%LOCALAPPDATA%\Storytold\craft\bin\` | Die sechzehn Craft-CLIs (`photocraft-cli` … `anicraft-cli`, je 9–263 MB, je nach App und Plattform). Beide Hosts starten diese, z. B. `…/cadcraft-cli mcp`. | `setup` |
| `~/.local/state/storytold/` (`$XDG_STATE_HOME/storytold` unter Linux) | `%LOCALAPPDATA%\Storytold\state\` | Privater Zustand: `installations.lock.json` (gepinnte Hashes), `evidence/` (Prüfbelege je App), `venv/` (offizielles MCP-SDK für die Prüfung), `setup.json` (gemerkte Pfade). | `setup` |
| `~/storytold/` | `%USERPROFILE%\storytold\` | Der Workspace: `inputs/`, `outputs/` (Exporte landen hier), `receipts/`. | `setup` legt ihn an; die Apps füllen `outputs/` |
| `~/.codex/config.toml` und `~/.claude.json` | ebenso | Eine MCP-Registrierung im Benutzerbereich je App und Host, die auf den absoluten CLI-Pfad oben zeigt. | `codex mcp add`, `claude mcp add --scope user`, ausgeführt von `setup` |

Die vollständigen Unix-Startvorlagen unter `config/` sind nur Beispiele, keine
aktive Host-Konfiguration. Die echte Konfigurationserzeugung wählt unter
nativem Windows `.exe` und gibt konkrete, geprüfte Pfade aus, statt sich darauf
zu verlassen, dass Umgebungsvariablen auf allen Hosts gleich expandiert werden.
Rechnerspezifische Konfiguration bleibt aus Paketen heraus.

## Sicher arbeiten

Jede Aufgabe folgt derselben Schleife:

**Prüfen → bereitgestellte Kopie → native Bearbeitung → Vorschau →
speichern/exportieren → erneut öffnen/verifizieren.**

- **App-Karten.** Die [sechzehn App-Karten](skills/craft/SKILL.md) beschreiben
  app-spezifische Fallstricke: headless Auswahl in VectorCraft,
  Bibliothekssperren in LightCraft, explizites Speichern in PdfCraft,
  UTF-8-Byte-Offsets in DesignCraft, typisierte Formeln in GridCraft,
  Seiteneinheiten in FigCraft, Medien-Timing und Offline-Warnungen. Das sind aus
  den Quellen abgeleitete Hinweise; die verbundene Binärdatei liefert die
  maßgebliche API.
- **App-übergreifende Arbeit.** Übergib verifizierte Dateien, niemals die
  In-Memory-IDs eines anderen Servers. PhotoCraft kann ein PNG für DesignCraft
  exportieren, DesignCraft ein PDF für PdfCraft. Scheitert eine Stufe, bleib beim
  letzten verifizierten Artefakt stehen. Es gibt weder eine universelle
  Batch-Transaktion noch automatische Schreibwiederholung noch einen versteckten
  Ausweichpfad.
- **Beschränkung.** Wurzel-Flags, der Skill, Prüfbelege und die
  MCP-Konfiguration sind keine OS-Sandbox, und auch andere Shell- und
  Datei-Werkzeuge des Hosts brauchen passende Berechtigungen. Geschäftlicher
  Einsatz setzt die lokalen Stufen in [Abnahme](docs/acceptance.md) und die
  Maßnahmen in [SECURITY.md](SECURITY.md) voraus.

## Entwicklung

Python **3.11+** führt die Kernwerkzeuge und Tests aus; GNU Make ist
optionaler Komfort. Die Standard-Checks und der Build brauchen keine
Python-Pakete von Dritten und keinen Netzwerkzugriff.

```bash
make check
make test
make build
make verify-build
```

| Ziel | Zweck |
|---|---|
| `make help` | Alle Ziele auflisten; installiert und startet nichts. |
| `make doctor` | Installierte Fähigkeiten melden, ohne Hosts oder native Apps zu starten. |
| `make check` | Quellen, Links, Identitäten, Katalog, Beispiele und inaktive Paketierung validieren. |
| `make test` | Alle Kerntests in einer isolierten Quellkopie ausführen; kein Netzwerk, keine nativen Binärdateien. |
| `make build` / `make verify-build` | Das gemeinsame Plugin aus freigegebenen kanonischen Dateien erzeugen und anschließend auf Abweichungen prüfen. |
| `make dist` | Das installierbare Plugin-ZIP, `dist/storytold-<version>-plugin.zip`, mit Prüfsumme erzeugen und zurücklesen: Byte für Byte das committete Plugin, beide Manifeste in seiner Wurzel. |
| `make package` / `make source` | Das deterministische Plugin-ZIP und das vollständige Quell-ZIP erzeugen, jeweils mit Prüfsumme. |
| `make package-dsh` | Das deterministische DeepSeek-Harness-Bundle als Tarball erzeugen, `dist/storytold-<version>-dsh.tgz`, mit Prüfsumme. |
| `make release` | Geordnete Checks, Kerntests und reproduzierbare Paketierung; keine Veröffentlichung, keine Behauptung nativer Abnahme. |
| `make ci` | Lokale CI auf diesem Rechner: Checks, Kerntests, Plugin-Abweichung, die drei Pakete und der SDK-Vertrag. |
| `make ci-linux` | Kernsuite und Pakete unter Linux in Docker, ohne Netzwerk, mit Python 3.11 und 3.13. |
| `make security` | gitleaks über die Git-Historie, trivy über den Baum und die Probe-Sperrdatei, actionlint und zizmor über den Release-Workflow. |
| `make audit` | `make ci`, `make ci-linux` und `make security` nacheinander; `make github-release` führt es auf dem Commit aus, den es taggt. |
| `make hooks` | Die Git-Hooks installieren: `make check`, `make verify-build` und gitleaks vor jedem Commit, `make ci` und `make security` vor jedem Push. |
| `make setup` / `make setup-probe` | Eine lokale `.venv` anlegen; danach als ausdrückliches Netzwerk-Opt-in das hash-gesperrte offizielle MCP-SDK (`mcp==2.3.0`) installieren. |
| `make test-sdk` | Das echte SDK gegen ein synthetisches stdio-Fixture prüfen, nicht gegen die Craft-Apps. |
| `make refresh-releases` / `make sign-releases` | Die Netzwerkschritte des Release-Workflows (Signieren braucht cosign). |
| `make setup-confined` | Die zwölf wurzelbeschränkten Apps auf diesem Rechner installieren, pinnen, prüfen und registrieren. |
| `make clean` | Nur markierte `.build/` und `dist/` entfernen; Workspaces und `.venv` bleiben. |

GitHub Actions führt nur den Release-Workflow auf Abruf aus: Kein Workflow
startet bei einem Branch-Push, Pull Request oder Zeitplan, und `make check`
weist einen solchen zurück. Die kontinuierliche Integration läuft stattdessen
auf dem Rechner des Maintainers, über die Ziele oben und die Git-Hooks. Die
Scanner (gitleaks, trivy, actionlint, zizmor, pre-commit) und Docker sind
lokale Werkzeuge, die diese Ziele benutzen, aber nie installieren. Windows ist
lokal nicht abgedeckt: Nur der Verify-Job des Release-Workflows führt dort
`setup` aus.

Builds und Tests committen, pushen und installieren nie; nur die ausdrücklich
benannten `make github-*`-Ziele committen oder pushen. Das [Makefile](Makefile)
listet alle Ziele, und [CONTRIBUTING.md](CONTRIBUTING.md) beschreibt die
Beitragsregeln.

## Verifikationsstand

Die Offline-Kerntests, der Vertragstest mit dem offiziellen MCP-SDK, die
strikte Validierung der Claude-Manifeste und die Installation in Claude Code und
Codex mit Skill-Erkennung wurden ausgeführt. `setup` hat die ersten fünfzehn
Craft-CLIs auf macOS-, Linux- und Windows-Runnern installiert, geprüft und per
Sigstore verifiziert, ebenso auf einem Entwickler-Mac; AniCraft, zuletzt
hinzugekommen, hat `setup` und seine Prüfung einmal bestanden, auf macOS. Das ist ein
Nachweis auf Protokollebene, keine native Abnahme: Die Stufen in
[Abnahme](docs/acceptance.md) führt der Betreiber selbst aus. Noch kein
Antigravity-, DeepSeek-Harness-, Cursor-, Copilot-, VS-Code- oder Windsurf-Host
hat das Plugin geladen. Der
[Verifikationsbericht](docs/verification.md) trennt, was für jedes Release
ausgeführt wurde, von dokumentarischen Belegen.

## Repository-Übersicht

| Pfad | Zuständigkeit |
|---|---|
| `skills/craft/` | Ein anleitender Skill, sechzehn App-Karten und zwei Workflows |
| `config/` | Geprüfter Startkatalog, Release-Manifest und Sigstore-Bundle-Speicher, inaktive Vorlagen, Beispiel-Lock und -Env |
| `storytold_tools/`, `storytold.py` | Deterministische CLI und optionale kurzlebige SDK-Prüfung |
| `scripts/`, `Makefile`, `.pre-commit-config.yaml` | Offline-Checks, Tests, abgesicherte Builds und Paketierung; die lokalen CI-, Sicherheits- und Git-Hook-Gates |
| `tests/` | Kern-Regressionstests, synthetisches SDK-Fixture, native Abnahmeszenarien |
| `docs/` | Architektur, Betrieb, Abnahme, Quellen und Verifikation |
| `plugins/storytold/` | Generierte gemeinsame Laufzeit und DeepSeek-Harness-Bundle, mit dem portablen Manifest und denen für Claude und Cursor; niemals direkt bearbeiten |
| `.claude-plugin/`, `.agents/plugins/`, `.cursor-plugin/` | Marketplaces für Claude Code (auch von Copilot CLI gelesen), Codex und Cursor, alle für diese eine Laufzeit |
| `.windsurf/`, `.gemini/` | Windsurf-Arbeitsbereichs-Verweise auf den `craft`-Skill; Einstellungen für Pull-Request-Reviews |
| `packaging/` | Version, Datei-Allowlists, die Vorlage für das Plugin-README und das gepinnte Agent-Plugins-Schema |
| `.github/workflows/` | Release-Aktualisierung auf Abruf, Signierung und Verifikation auf drei Betriebssystemen; kein CI-Workflow |

[Architektur](docs/architecture.md) hält fest, warum der native Plan Vorrang vor
der älteren Gateway-Referenz hat und welche Komponente wofür zuständig ist.

## Lizenz und Zugehörigkeit

Veröffentlicht unter der [MIT-Lizenz](LICENSE). Native Apps, SDKs, Schriften
und Medien werden nicht mitgeliefert und behalten ihre eigenen Lizenzen; siehe
den [Lizenzhinweis](LICENSE-NOTICE.md).

Storytold ist eine Devsolux-Integration. Es wird keine Zugehörigkeit zur oder
Billigung durch die Upstream-Organisation `storytold`, Anthropic oder OpenAI
behauptet.
