#!/usr/bin/env bash
# Lay out untouched Cycles PNGs with shared headings and margins for review.
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p review
export MAGICK_THREAD_LIMIT=2
font=DejaVu-Sans
bold=DejaVu-Sans-Bold
bg='#20192b'
cream='#F3EEE9'
gold='#EDB478'
edge=560
make_plate() {
    local name=$1 title=$2 note=$3 columns=$4
    shift 4
    local width=$((columns*(edge+4))) i text pane
    local -a items=()
    local count=0
    (( $# % columns == 0 ))
    for i in "$@"; do
        if (( count % columns == 0 )); then items+=('('); fi
        pane=${i%%:*}
        text=${i#*:}
        items+=('(' "$pane" -background "$cream" -alpha remove -alpha off -resize "${edge}x${edge}" \
           -background "$bg" -gravity South -splice 0x52 -fill "$cream" -font "$font" -pointsize 22 \
           -annotate +0+14 "$text" -bordercolor "$bg" -border 2x2 ')')
        count=$((count+1))
        if (( count % columns == 0 )); then items+=(+append ')'); fi
    done
    convert -size "${width}x116" "xc:$bg" -gravity NorthWest -font "$bold" -fill "$gold" -pointsize 18 \
        -annotate +22+20 "NEOFRAME STUDIO     /     NEXUS SAGA      003.3                                        HANA     ·     SINCERITY" \
        -pointsize 37 -fill "$cream" -annotate +20+51 "$title" \
        "${items[@]}" '(' -size "${width}x54" "xc:$bg" -gravity West -fill "$gold" -font "$font" \
        -pointsize 19 -annotate +22+0 "$note" ')' -append -sampling-factor 4:4:4 -quality 95 "review/$name.jpg"
}

styles=(A B C)
titles=('A   /   Cel bersih' 'B   /   Tiga tona' 'C   /   Ilusi lukisan tangan')
cover=()
for variant in mechanic masked; do
    if [[ $variant == mechanic ]]; then who=Mekanik; else who=Bertopeng; fi
    views=("control/$variant-portrait.png:003.2   /   Hadapan" "control/$variant-close_turn.png:003.2   /   Tiga suku" "control/$variant-profile.png:003.2   /   Profil")
    lights=()
    for i in 0 1 2; do
        base="${styles[$i]}/$variant"
        label=${titles[$i]}
        cover+=("$base-bust.png:$label")
        views+=("$base-front.png:$label" "$base-turn.png:$label" "$base-profile.png:$label")
        lights+=("$base-front.png:${styles[$i]}   /   Kiri 32°" "$base-mirror.png:${styles[$i]}   /   Kanan 32°" "$base-rake.png:${styles[$i]}   /   Kanan 72°")
    done
    make_plate "$variant" "$who    /    Kawalan 003.2 dan tiga eksperimen" "Blender Cycles   ·   Kamera ortografik 44 cm   ·   Cahaya dari kiri pemerhati   ·   Sumber 1024 × 1024 px" 3 "${views[@]}"
    make_plate "$variant-light" "$who    /    Arah cahaya" "Kamera kekal di hadapan   ·   Azimut dari sudut pandang pemerhati   ·   8 sampel setiap piksel" 3 "${lights[@]}"
done
make_plate "overview" "Hana    /    Tiga pendekatan anime" "Mekanik dan bertopeng   ·   Kamera ortografik 60 cm   ·   Cahaya dari kiri pemerhati   ·   Blender 4.3.2" 3 "${cover[@]}"
make_plate "hair" "Sanggul    /    Pandangan belakang serong" "Kamera 144°   ·   Arah cahaya tetap   ·   Blender Cycles" 3 A/mechanic-bun.png:"${titles[0]}" B/mechanic-bun.png:"${titles[1]}" C/mechanic-bun.png:"${titles[2]}"
