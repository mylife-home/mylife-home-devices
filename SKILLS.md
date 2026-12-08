# Working notes for Claude

Conventions and tooling for working on this repository with Claude Code.
Written in English on purpose; the project itself (READMEs, silkscreen, part
notes) stays in French.

## Ground rules

- **Never commit, push or create a PR.** Finished work is left in the working
  tree and announced. This repeats the workspace-level rule in
  `/home/vincent/workspace/CLAUDE.md`.
- **Vincent has no KiCad on the laptop he reads this from.** Every change must
  be shown as a rendered PNG (schematic, PCB, 3D view) before it is considered
  reviewed. "The file is updated" is not reviewable on its own.
- **Vincent is a software engineer, not an electronics engineer.** State the
  reasoning, the numbers and the datasheet limit behind a change, not just the
  conclusion. Flag anything that touches mains wiring explicitly.
- READMEs stay in French. This file stays in English.

## Toolchain

Nothing KiCad is installed on the workstation. `kicad-cli` runs in a container
pinned to the version that wrote the files.

```bash
docker pull kicad/kicad:8.0   # kicad-cli 8.0.9
```

```bash
sudo pacman -S --needed poppler   # pdftoppm, to turn exported PDFs into PNGs
```

The container ships the full stock symbol and footprint libraries under
`/usr/share/kicad`, but starts with an empty configuration, which makes ERC
report every stock symbol as "library not included". Seeding a persistent
`$HOME` with the stock tables removes that noise:

```bash
docker run --rm -v "$KICAD_HOME:/h" --user "$(id -u):$(id -g)" kicad/kicad:8.0 \
  sh -c 'mkdir -p /h/.config/kicad/8.0 && cp /usr/share/kicad/template/sym-lib-table /usr/share/kicad/template/fp-lib-table /h/.config/kicad/8.0/'
```

Run `kicad-cli` with the repository mounted **read-only** and the output
directory mounted separately, so a stray command cannot modify a design:

```bash
docker run --rm \
  -v "$PWD:/work:ro" -v "$OUTDIR:/out" -v "$KICAD_HOME:/h" \
  -w /work -e HOME=/h --user "$(id -u):$(id -g)" \
  kicad/kicad:8.0 kicad-cli "$@"
```

### Checks

```bash
kicad-cli sch erc --output /out/erc.rpt --severity-all <project>.kicad_sch
```

```bash
kicad-cli pcb drc --output /out/drc.rpt --severity-all <project>.kicad_pcb
```

### Renders

```bash
kicad-cli sch export pdf --output /out/sch.pdf <project>.kicad_sch
```

```bash
pdftoppm -r 200 -png /out/sch.pdf /out/sch
```

```bash
kicad-cli pcb export svg --output /out/pcb.svg --page-size-mode 2 \
  --layers F.Cu,B.Cu,Edge.Cuts,F.Silkscreen <project>.kicad_pcb
```

Hierarchical projects export one PDF page per sheet, root sheet first.

## File format versions

The repository mixes three KiCad generations. `kicad-cli` 8.0 **reads** all of
them, so checks and renders are safe everywhere. **Saving** through KiCad 8
migrates the file and rewrites it entirely, which produces a repository-wide
diff and loses the ability to open it in the original version.

| Project | Schematic version | KiCad |
|---|---|---|
| `epanel-io/` (all) | 20211123 | 6 |
| `epanel-energy-monitor/v1.1` | 20230121 | 7 |
| `epanel-energy-monitor/v1` and prototypes | 20211123 | 6 |
| `gate-driver/v1` | 20231120 | 8 |

Two ways to change a design, to be chosen explicitly per task:

- **Hand-edit the S-expression** and keep the `version` token untouched. The
  git diff stays small and readable, and the file still opens in the original
  KiCad. Netlist-level changes (adding a component, moving a net) are doable
  but laborious and error-prone, so every hand edit is followed by an ERC run
  and a render.
- **Migrate to KiCad 8** and edit normally. Honest big diff, one-time cost per
  project, and the file can no longer be opened by an older KiCad.

## Known trap: CRLF

The KiCad files in this repo use CRLF line endings. A Python script that reads
them as text and writes them back produces LF, so git reports every line of the
file as changed and the real edit is impossible to review. Edit in binary mode,
or convert back afterwards:

```
python3 -c "d=open(f,'rb').read().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n');open(f,'wb').write(d)"
```

Check with `git diff --numstat` against `git diff -w --numstat`: the two counts
must agree.

## Datasheets

Phoenix, Farnell, TME, RS, Octopart and LCSC all return 403 or time out for
automated fetches of their product pages. Farnell's PDF host does serve the
real Phoenix datasheet, with a long timeout, which carries the dimensional
drawing and the full list of mating parts:

```
curl -L --connect-timeout 60 --max-time 300 https://www.farnell.com/datasheets/<id>.pdf
```

The `<id>` is on the Farnell product page. Read the result with `pdftotext
-layout` for the tables, and crop the drawing with
`pdftoppm -png -r 500 -f <page> -l <page> -x .. -y .. -W .. -H ..`.

## Known trap: ERC noise

Two warning classes are expected on these files and are not defects:

- `Symbol 'X' has been modified in library 'Y'` — the symbol cached in the
  schematic differs from KiCad 8's stock library. The cached copy is what gets
  built, so this is cosmetic.
- `Symbol 'Conn_01x03_Male' not found in symbol library 'Connector'` — renamed
  in KiCad's stock library since these files were drawn.

Real findings to act on are `pin_not_connected`, `pin_not_driven`,
`power_pin_not_driven` (usually a missing `PWR_FLAG`) and everything DRC
reports.

## Editing values by hand

Hand-editing the KiCad 6 S-expression keeps the files openable in KiCad 6 and
the diff readable, instead of letting kicad-cli migrate the format.

A value lives in two places that must stay consistent: the symbol's `Value`
property in the sheet file, and the per-instance entry in the root sheet's
`symbol_instances` table, keyed by `/<sheet-uuid>/<symbol-uuid>`. A
hierarchical sheet used ten times holds its value once, so editing
`output.kicad_sch` changes all ten channels. The PCB carries the same value as
`fp_text value` on the `F.Fab` layer, and an `LCSC` property per footprint.
Sync them all, then export the BOM and read it back.

Project state does not belong here. Each device's own `README.md` is its design
journal, in French, as terse bullets.
