# Cross-app work uses durable files

Assign one owner to each transformation; later stages consume the prior result.
The host coordinates normal tool calls. There is no shared in-memory document ID,
transaction, router service, second model, or home-grown queue.

## Photo → layout → PDF

PhotoCraft owns pixel edits and exports a new PNG. Verify dimensions, format and
visual appearance on disk. DesignCraft consumes that exact PNG and owns the page
layout; verify links, story/overset state and its exported PDF. Since DesignCraft
0.21.1 a placed PNG is linked, not embedded, so the saved layout needs that PNG
unchanged at its path; hand over a self-contained layout only as a copy with
embedded links (see the DesignCraft card). PdfCraft inspects
or audits the PDF when appropriate; it does not repeat the pixel/layout decisions.
Retain paths, hashes and warnings for every intermediate. An audit is not approval.

## Motion → movie (optional audio)

EffectCraft owns the motion composition and exports real media. Verify frame
rate, duration, alpha expectations and a visual frame. FilmCraft imports that
media and owns timeline assembly and final export. Choose either FilmCraft or
SoundCraft as final audio-mix owner, not both. Verify timing, media references,
audio channels/rate and offline-media warnings before final delivery. Since FilmCraft
0.21.0 a project stores media paths relative to its own folder (0.21.1 also keeps the
absolute path as a fallback), so move or copy a project together with its media.

## Workbook → presentation

GridCraft is the sole authority for formula calculation and typed cell values.
Export a bounded, verified data artifact and preserve provenance and error values.
Since GridCraft 0.20.0 a CSV write may start with a `sep=` line and a CSV save rounds
General numbers to 15 significant digits; use file.exportCsv {values: true} when full
precision matters and expect that line in the consumer.
DeckCraft consumes that artifact to build the requested slides, then saves and
exports them. Do not ask another model to recalculate the accounting truth.

## Interface design → raster, layout or PDF

FigCraft owns frames, components and prototypes and exports PNG, SVG or PDF
only when `path` is set. Verify dimensions, frame count and the colour profile
on disk (Display P3 converts to sRGB in SVG and PDF). PhotoCraft or VectorCraft
may then own pixel or path edits of that export, DesignCraft the page layout and
PdfCraft the PDF audit; none of them reopens the `.figcraft` document, and an
experimental `.fig` export is not proof of a Figma round trip.

## Procedural material → painted textures

MaterialCraft owns the node graph and exports maps with outputs_export. Verify graph,
cook errors and each map on disk. TextureCraft owns the painted mesh and imports those
maps with resource_import. Hand over only the exported maps: at the pinned pair
TextureCraft cannot load what MaterialCraft writes as a linked material (TextureCraft 0.7
reads only version 3 `.mcmat` files and cooks with `materialcraft-cli export --profile maps`;
MaterialCraft 0.4 writes version 2 and its `export` has no `--profile`), so material_load
of its `.mcmat` is refused and of its `.mcraft` fails in a cook inside `materialcraft-cli`,
which runs outside TextureCraft's roots (see both cards; read in source for TextureCraft
0.7.1). MaterialCraft 0.5.0 writes version 3 and takes `--profile maps`, so those reasons no
longer hold in source at that pin, but the linked route has not been exercised; keep to
exported maps. The exported-map route was observed in the 2026-11-13 acceptance runs: a height map
from outputs_export, imported with resource_import and used as a height layer, reached the
saved `.tcraft` byte-identical. Verify the layer, session_inspect and every exported
texture; neither app reopens the other's file.

## Vector artwork → animation → movie

VectorCraft owns the static artwork and exports SVG to outputs/; verify it renders and
lists the expected artboard. Stage that SVG into the workspace for AniCraft, which imports it
with file.import (one layer, or match_stage to take the SVG's size) and owns the timeline,
keyframes and tweens. Save the `.anicraft` and export a numbered PNG sequence
(file.export_png_sequence into a new folder under outputs/) or, with ffmpeg installed, an MP4 or
WebM (file.export_video). Verify frame count, dimensions, frame rate and a few rendered frames.
EffectCraft imports the sequence as one clip only with `sequence: true`; FilmCraft imports the
movie and owns final assembly and audio, unless SoundCraft is the chosen mix owner. Neither app
reopens the `.anicraft`. This route follows each app's documented formats and has not yet been
exercised end to end.

If a stage fails, stop dependent work. Report the last verified file and the
unverified/failed stage. No app can roll back another app's files automatically.
