#!/bin/bash
# usage: export.sh probe_sensor_A|probe_power_B  -> docs/<name>/ (schematic PDF, renders, fab files, BOM, STEP)
CLI="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
cd "$(dirname "$0")/.."
N=$1; D=docs/$N; mkdir -p $D/fab
"$CLI" sch export pdf -o $D/${N}_schematic.pdf $N/$N.kicad_sch 2>&1 | tail -1
"$CLI" sch export bom --fields "Reference,Value,Footprint,\${QUANTITY}" --labels "Refs,Value,Footprint,Qty" --group-by "Value,Footprint" -o $D/${N}_bom.csv $N/$N.kicad_sch 2>&1 | tail -1
"$CLI" pcb export pdf --mode-single -l "F.Cu,F.Fab,Edge.Cuts" -o $D/${N}_outer_face.pdf $N/$N.kicad_pcb 2>&1 | tail -1
"$CLI" pcb export pdf --mode-single --mirror -l "B.Cu,B.Fab,Edge.Cuts" -o $D/${N}_inner_face.pdf $N/$N.kicad_pcb 2>&1 | tail -1
"$CLI" pcb render --side top --width 1100 --height 900 --zoom 0.9 -o $D/${N}_outer_face.png $N/$N.kicad_pcb 2>&1 | tail -1
"$CLI" pcb render --side bottom --width 1100 --height 900 --zoom 0.9 -o $D/${N}_inner_face.png $N/$N.kicad_pcb 2>&1 | tail -1
"$CLI" pcb export gerbers -o $D/fab/ -l "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts" $N/$N.kicad_pcb 2>&1 | tail -1
"$CLI" pcb export drill -o $D/fab/ $N/$N.kicad_pcb 2>&1 | tail -1
"$CLI" pcb export pos --format csv --units mm --side both -o $D/fab/${N}_pos.csv $N/$N.kicad_pcb 2>&1 | tail -1
"$CLI" pcb export step --subst-models --user-origin 100x137mm --force -o $D/$N.step $N/$N.kicad_pcb 2>&1 | tail -1
ls $D $D/fab | tr '\n' ' '
