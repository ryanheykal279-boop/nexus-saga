#!/usr/bin/env bash
# Plate assembly only. Preserve proportions and the complete area of each RGB render.
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p review
export MAGICK_THREAD_LIMIT=2
bg='#211927'
gold='#EDB67D'
cream='#F7EFE6'
muted='#D4BFCB'
plate() {
    local id=$1 title=$2 note=$3 cols=$4 h=$5
    shift 5
    local -a row=()
    local count=0 w=0 src f label item
    (( $# % cols == 0 ))
    for item in "$@"; do
        f=${item%%:*}
        label=${item#*:}
        if (( count == 0 )); then
            read -r a b < <(identify -format '%w %h\n' "$f")
            w=$(( (a*h+b/2)/b ))
        fi
        if (( count % cols == 0 )); then row+=('('); fi
        row+=('(' "$f" -alpha off -resize "${w}x${h}" -gravity center -background '#F0EDE9' -extent "${w}x${h}" \
          -gravity South -background "$bg" -splice 0x62 -fill "$cream" -font DejaVu-Sans -pointsize 24 \
          -annotate +0+18 "$label" -bordercolor "$bg" -border 3x3 ')')
        count=$((count+1))
        if (( count % cols == 0 )); then row+=(+append ')'); fi
    done
    local width=$((cols*(w+6)))
    convert -size "${width}x150" "xc:$bg" -gravity NorthWest -font DejaVu-Sans-Bold -fill "$gold" -pointsize 20 \
       -annotate +24+24 'NEOFRAME STUDIO     /     NEXUS SAGA                                    HANA     ·     SINCERITY' \
       -gravity NorthEast -annotate +24+24 "003.4     /     ${id:0:2}" \
       -gravity NorthWest -fill "$cream" -font DejaVu-Serif -pointsize 52 -annotate +21+66 "$title" \
       "${row[@]}" '(' -size "${width}x68" "xc:$bg" -gravity West -font DejaVu-Sans -pointsize 22 \
         -fill "$muted" -annotate +20+0 "$note" ')' -append -bordercolor "$bg" -border 15x8 \
         -sampling-factor 4:4:4 -quality 94 "review/$id.jpg"
}
plate 01-hero 'Hana   /   Mekanik dan Harimau Malaya' 'Blender Cycles   ·   Potret sudut rendah   ·   Cahaya tepi hangat   ·   Untuk semakan founder' 2 1240 \
  renders/mechanic-hero.png:Mekanik renders/masked-hero.png:'Harimau Malaya'
plate 02-stage 'Hana   /   Siluet pentas' 'Blender Cycles   ·   Kamera ortografik 190 cm   ·   Pencahayaan pentas' 2 1400 \
  renders/mechanic-stage.png:Mekanik renders/masked-stage.png:'Harimau Malaya'
portraits=()
bodies=()
lights=()
profiles=()
forms=()
for v in mechanic masked; do
    r=renders/$v
    if [[ $v == mechanic ]]; then
        who=Mekanik
        front=checks/D/mechanic-body.png
        back=checks/D/mechanic-back.png
        q=checks/D/mechanic-three_quarter.png
        turn=$r-turn.png
        detail=Sanggul
    else
        who='Harimau Malaya'
        front=$r-front.png
        back=$r-back.png
        q=$r-three_quarter.png
        turn=checks/E/masked-turn.png
        detail=Hud
    fi
    portraits+=("../0033/control/$v-portrait.png:003.2" "../0033/B/$v-front.png:003.3  B" "../0033/C/$v-front.png:003.3  C" "$r-portrait.png:003.4")
    bodies+=("../../review/refined/$v-front.png:003.2" "renders/0033-B/$v-front.png:003.3  B" "renders/0033-C/$v-front.png:003.3  C" "$front:003.4")
    lights+=("$r-portrait.png:Kiri 32°" "$r-mirror.png:Kanan 32°" "$r-rake.png:Kanan 72°")
    profiles+=("$turn:Tiga suku" "$r-profile.png:Profil" "$r-bun.png:$detail")
    forms+=("$front:Hadapan" "$r-left.png:Kiri Hana" "$back:Belakang" "$r-right.png:Kanan Hana" "$q:Tiga suku")
done
plate 03-portraits 'Wajah dan visor   /   Tiga fasa' 'Kamera 44 cm   ·   Cahaya kiri 32°   ·   Semua sumber 1024 × 1024 px' 4 540 "${portraits[@]}"
plate 04-figure 'Kostum   /   Tiga fasa' 'Kamera 190 cm   ·   Cahaya kiri 32°   ·   Paparan disamakan saiz tanpa pemotongan' 4 810 "${bodies[@]}"
plate 05-rotation 'Lima sudut   /   Cahaya tetap' 'Pandangan dari kiri dan kanan Hana   ·   Belakang lebih gelap dengan lampu di hadapan' 5 746 "${forms[@]}"
plate 06-detail 'Potret   /   Sudut dan struktur' 'Tiga suku dan profil dengan cahaya hadapan   ·   Lajur ketiga dengan lampu di belakang Hana' 3 680 "${profiles[@]}"
plate 07-light 'Tindak balas terhadap cahaya' 'Kamera dan pose tetap   ·   Arah lampu dari sudut pemerhati   ·   8 sampel setiap piksel' 3 660 "${lights[@]}"
plate 08-surface 'Jubah dan jaringan segi tiga' 'Lampu menghadap belakang jubah   ·   Wireframe Cycles tanpa selubung dakwat' 4 928 \
  renders/mechanic-rear_fill.png:Mekanik renders/mechanic-wireframe.png:'204 276 segi tiga' \
  renders/masked-rear_fill.png:'Harimau Malaya' renders/masked-wireframe.png:'142 574 segi tiga'
plate 09-controls 'Ekspresi   /   Had kawalan' 'Lima kawalan   ·   Empat pemberat mata 0.25 dan Mouth 0.75. Panel terakhir melanggar had dan menunjukkan kegagalan.' 4 492 \
  renders/mechanic-portrait.png:Neutral renders/expressions/Focused.png:Focused renders/expressions/Determined.png:Determined \
  renders/expressions/Calm.png:Calm renders/expressions/Blink.png:Blink renders/expressions/Mouth.png:Mouth \
  renders/expressions/five.png:'Lima kawalan' renders/expressions/unsupported.png:'GAGAL   /   Calm 1 + Blink 1'
plate 10-shoulder 'Bahu kanan   /   Pelarasan perisai' 'Kamera dan cahaya sama   ·   Periksa kain yang menembusi dua jalur gangsa di kiri bawah' 2 760 \
  checks/E/before-turn.png:'Pemulihan   /   760 px' checks/E/masked-turn.png:'Master E   /   1024 px'
