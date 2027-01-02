#!/usr/bin/env bash
# Запускает настоящий клиент Minecraft с модом (без монитора), заходит на локальный сервер и делает скриншоты.
set -x
ROOT=$PWD
SHOTS=$ROOT/shots; mkdir -p "$SHOTS"
JAR=$(realpath "$(ls build/libs/*.jar | grep -v -e sources -e dev | head -n 1)")

mkdir -p /tmp/server/mods && cd /tmp/server
curl -fsSL -o server.jar https://meta.fabricmc.net/v2/versions/loader/1.21.1/0.16.5/1.0.1/server/jar
curl -fsSL -o mods/fabric-api.jar "https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/0.102.0%2B1.21.1/fabric-api-0.102.0%2B1.21.1.jar"
cp "$JAR" mods/
echo "eula=true" > eula.txt
printf 'online-mode=false\nmax-tick-time=-1\ngamemode=creative\nspawn-protection=0\nview-distance=7\ndifficulty=easy\n' > server.properties
mkfifo cmd
java -Xmx3G -jar server.jar nogui < cmd > log.txt 2>&1 &
exec 3> cmd
for i in $(seq 1 120); do grep -q 'Done (' log.txt && break; sleep 3; done
s() { echo "$*" >&3; sleep 1; }

cd "$ROOT"
mkdir -p run
cat > run/options.txt <<OPT
onboardAccessibility:false
skipMultiplayerWarning:true
joinedFirstServer:true
tutorialStep:none
pauseOnLostFocus:false
renderDistance:7
chatVisibility:2
soundCategory_master:0.0
fov:0.0
lang:ru_ru
guiScale:2
OPT
# тени: ставим Iris и Sodium и включаем наш пак
if [ -f "$ROOT/.github/client-quick" ]; then
  I="1.8.1+1.21.1-fabric"; S="mc1.21.1-0.6.5-fabric"
  sed -i "s/version '1.7-SNAPSHOT'/version '1.8-SNAPSHOT'/" build.gradle
  cat >> build.gradle <<GR

repositories { maven { url = "https://api.modrinth.com/maven" } }
dependencies {
    modLocalRuntime "maven.modrinth:iris:$I"
    modLocalRuntime "maven.modrinth:sodium:$S"
    runtimeOnly "org.antlr:antlr4-runtime:4.13.1"
    runtimeOnly "io.github.douira:glsl-transformer:2.0.1"
    runtimeOnly "org.anarres:jcpp:1.4.14"
}
GR
  mkdir -p run/shaderpacks run/config
  cp eternalsnow-shadows.zip run/shaderpacks/
  printf 'shaderPack=eternalsnow-shadows.zip\nenableShaders=false\n' > run/config/iris.properties
fi
export DISPLAY=:99
Xvfb :99 -screen 0 1280x720x24 &
sleep 3
gradle runClient --no-daemon --args="--username Tester --width 1280 --height 720 --quickPlayMultiplayer localhost:25565" > client.log 2>&1 &
for i in $(seq 1 200); do grep -q 'Tester joined the game' /tmp/server/log.txt && break; sleep 3; done
sleep 60

shot() { sleep "${2:-6}"; import -window root "$SHOTS/$1.png"; }
s "op Tester"
s "gamerule sendCommandFeedback false"
s "gamerule logAdminCommands false"
s "gamerule announceAdvancements false"
s "gamerule doDaylightCycle false"
s "gamerule doMobSpawning false"
s "time set 2000"
shot 00_start 10

# быстрый режим: Край сияния и мечи
if [ -f "$ROOT/.github/client-quick" ]; then
  U="execute in eternalsnow:aurora run"
  click() { xdotool mousemove 640 360 mousedown 3 sleep 0.15 mouseup 3; sleep 1; }
  hand() { s "item replace entity Tester weapon.mainhand with $1"; sleep 1; }
  aim() { s "execute as Tester at @s anchored eyes facing entity @e[type=eternalsnow:star_dragon,limit=1] feet run tp @s ~ ~ ~ facing entity @e[type=eternalsnow:star_dragon,limit=1] eyes"; sleep 1; }
  s "gamemode creative Tester"
  s "$U tp Tester 4000 200 4000"
  sleep 30
  s "$U fill 3970 179 3970 4030 179 4030 minecraft:smooth_stone"
  s "$U setblock 4000 179 4002 minecraft:magma_block"
  s "$U setblock 4000 180 4002 eternalsnow:star_dragon_egg"
  s "$U tp Tester 4000.5 180 4000.2 0 35"
  s "time set 6000"
  sleep 10
  hand eternalsnow:star_dragon_egg
  shot 10_egg 5
  hand minecraft:blaze_powder
  click; click
  shot 11_egg_cracks 2
  click
  sleep 6
  hand minecraft:air
  aim
  side() { s "data merge entity @e[type=eternalsnow:star_dragon,limit=1] {NoAI:1b,Rotation:[0f,0f]}"; s "execute at @e[type=eternalsnow:star_dragon,limit=1] run tp Tester ~$1 ~$2 ~ facing ~ ~$3 ~"; shot $4 3; s "data merge entity @e[type=eternalsnow:star_dragon,limit=1] {NoAI:0b}"; s "execute at @e[type=eternalsnow:star_dragon,limit=1] run tp Tester ~ ~ ~-2.5"; sleep 2; }
  side 2 0 0.2 12_baby
  hand minecraft:cooked_beef
  for i in 1 2 3 4; do aim; click; done
  aim
  shot 13_half 2
  for i in 1 2 3 4 5; do aim; click; done
  sleep 3
  side 8 1 1.5 14_adult
  hand minecraft:saddle
  aim; click
  sleep 1
  side 8 1 1.5 15_saddled
  hand minecraft:air
  aim; click
  sleep 2
  xdotool key F5
  shot 16_riding 4
  xdotool mousemove_relative --sync 0 -140
  xdotool keydown w; shot 17_flying 2; shot 18_flying 2; xdotool keyup w
  s "data get entity @e[type=eternalsnow:star_dragon,limit=1] Pos"
  shot 19_hover 12
  side_dummy=1
  s "data get entity Tester Pos"
  xdotool keydown shift; sleep 1; xdotool keyup shift
  xdotool key F5; xdotool key F5
  sleep 5
  cp client.log "$SHOTS/"; cp /tmp/server/log.txt "$SHOTS/server.log"
  echo stop >&3; sleep 10
  exit 0
  U="execute in eternalsnow:aurora run"
  s "fill -4 150 -4 4 150 4 minecraft:smooth_stone"
  s "gamemode creative Tester"
  s "tp Tester 0.5 151 0.5 0 0"
  sleep 15
  # вход через колодец
  s "fill -2 150 7 2 150 11 minecraft:stone"
  s "fill -1 151 8 1 151 10 minecraft:glowstone"
  s "setblock 0 151 9 minecraft:water"
  s "tp Tester 0.5 151 6.0 0 35"
  shot 01_well 8
  s "tp Tester 0.5 151.2 9.5 0 20"
  shot 02_arrived 45
  s "gamemode spectator Tester"
  s "effect give Tester minecraft:night_vision infinite 0 true"
  n=10
  for b in rose amber azure ash moss lunar coral night; do
    s "execute in eternalsnow:aurora positioned 0 80 0 run locate biome eternalsnow:aurora_$b"
    sleep 10
    line=$(grep "nearest eternalsnow:aurora_$b is at" /tmp/server/log.txt | tail -n 1)
    x=$(echo "$line" | sed -E 's/.*\[(-?[0-9]+), [^,]+, (-?[0-9]+)\].*/\1/')
    z=$(echo "$line" | sed -E 's/.*\[(-?[0-9]+), [^,]+, (-?[0-9]+)\].*/\2/')
    [ -z "$line" ] && continue
    s "$U tp Tester $x 160 $z"
    sleep 20
    s "execute in eternalsnow:aurora positioned $x 0 $z positioned over motion_blocking run tp Tester ~ ~12 ~ 35 22"
    shot ${n}_$b 15
    n=$((n+1))
  done
  # постройки
  s "$U tp Tester 2000 190 2000"
  sleep 20
  s "$U fill 1985 149 1985 2045 149 2030 minecraft:smooth_stone"
  x=1990
  for p in ruins tower house shrine; do
    s "$U place template eternalsnow:aurora_rose_$p $x 149 2000"
    x=$((x+14))
  done
  s "$U tp Tester 2016 166 1972 0 25"
  shot 30_structures 20
  # броня
  s "gamemode creative Tester"
  s "$U fill 2000 179 2000 2008 179 2008 minecraft:smooth_stone"
  s "$U tp Tester 2004 180 2004 180 5"
  for k in rose azure; do
    i=0
    for slot in head:helmet chest:chestplate legs:leggings feet:boots; do
      s "item replace entity Tester armor.${slot%:*} with eternalsnow:${k}_${slot#*:}"
    done
    s "item replace entity Tester weapon.mainhand with eternalsnow:${k}_sword"
    xdotool key F5; xdotool key F5
    shot 40_armor_$k 6
    xdotool key F5
  done
  for k in rose azure ash moss lunar coral night amber; do s "item replace entity Tester armor.head with minecraft:air"; break; done
  for slot in head chest legs feet; do s "item replace entity Tester armor.$slot with minecraft:air"; done
  for it in creator_sword eternity_blade; do
    s "item replace entity Tester weapon.mainhand with eternalsnow:$it"
    shot 50_${it}_first 5
    xdotool key F5; xdotool key F5
    shot 50_${it}_front 4
    xdotool key F5
  done
  # мобы Края сияния
  s "gamemode spectator Tester"
  s "$U fill 2090 179 2090 2120 179 2110 minecraft:smooth_stone"
  s "$U tp Tester 2105 183 2112 180 15"
  s "time set 6000"
  sleep 20
  x=2094
  for m in rose_deer amber_beetle azure_spirit ash_golem; do
    s "$U summon eternalsnow:$m $x 180 2102 {NoAI:1b,Rotation:[20f,0f]}"; x=$((x+7))
  done
  shot 70_mobs_a 12
  s "$U kill @e[type=!minecraft:player,x=2105,y=180,z=2100,distance=..30]"
  x=2094
  for m in moss_boar lunar_hare coral_crab night_walker; do
    s "$U summon eternalsnow:$m $x 180 2104 {NoAI:1b,Rotation:[20f,0f]}"; x=$((x+7))
  done
  shot 71_mobs_b 12
  s "$U kill @e[type=!minecraft:player,x=2105,y=180,z=2100,distance=..30]"
  s "$U summon eternalsnow:aurora_keeper 2105 180 2102 {NoAI:1b}"
  shot 72_keeper 12
  s "$U kill @e[type=eternalsnow:aurora_keeper]"
  # тени: столбы и крыша, утреннее солнце
  s "$U fill 2000 180 1996 2000 185 1996 eternalsnow:amber_log"
  s "$U fill 2006 180 1996 2006 184 1996 eternalsnow:amber_log"
  s "$U fill 1999 185 1995 2007 185 1997 eternalsnow:rose_planks"
  s "time set 3000"
  s "$U tp Tester 2004 186 2010 180 30"
  shot 60_no_shadows 12
  xdotool key k
  shot 61_shadows 30
  cp client.log "$SHOTS/"; cp /tmp/server/log.txt "$SHOTS/server.log"
  echo stop >&3; sleep 10
  exit 0
fi

A="execute in eternalsnow:abyss run"
T="$A place template eternalsnow"
view() { s "execute in eternalsnow:abyss positioned $1 0 $2 positioned over world_surface run tp Tester ~ ~${3:-14} ~ ${4:-35} ${5:-30}"; }
s "gamemode spectator Tester"
s "effect give Tester minecraft:night_vision infinite 0 true"
s "$A tp Tester 0 200 0 0 30"
sleep 45
view 0 0
shot 01_abyss 30

n=2
for b in abyss_thicket abyss_crystal_fields abyss_mushroom_valley; do
  s "execute in eternalsnow:abyss positioned 0 80 0 run locate biome eternalsnow:$b"
  sleep 8
  line=$(grep "nearest eternalsnow:$b is at" /tmp/server/log.txt | tail -n 1)
  x=$(echo "$line" | sed -E 's/.*\[(-?[0-9]+), [^,]+, (-?[0-9]+)\].*/\1/')
  z=$(echo "$line" | sed -E 's/.*\[(-?[0-9]+), [^,]+, (-?[0-9]+)\].*/\2/')
  s "$A tp Tester $x 200 $z"
  sleep 25
  view $x $z 8 35 25
  shot 0${n}_$b 20
  n=$((n+1))
done

# дракон: неподвижный крупным планом, потом живой бой
s "$A tp Tester 600 228 600 0 8"
sleep 15
s "$A summon eternalsnow:abyss_dragon 600 226 612 {NoAI:1b,Rotation:[150f,0f]}"
shot 10_dragon 12
s "$A kill @e[type=eternalsnow:abyss_dragon]"
s "$A fill 590 219 590 610 219 610 minecraft:glass"
s "gamemode creative Tester"
s "$A tp Tester 600 220 600 0 -15"
s "$A summon eternalsnow:abyss_dragon 600 232 616"
for i in 1 2 3 4 5 6; do
  s "execute in eternalsnow:abyss as Tester at Tester run tp Tester ~ ~ ~ facing entity @e[type=eternalsnow:abyss_dragon,limit=1]"
  shot 1${i}_fight 4
done
s "$A kill @e[type=eternalsnow:abyss_dragon]"
sleep 4

# мебель: комната на высоте
s "gamemode spectator Tester"
s "$A tp Tester 300 203 296 0 20"
sleep 15
s "$A fill 294 199 296 306 199 308 minecraft:smooth_stone"
s "$A fill 294 200 304 306 204 304 minecraft:white_concrete"
x=295
for w in oak verdant; do
  s "$A setblock $x 200 301 eternalsnow:${w}_chair[facing=north]"
  s "$A setblock $((x+2)) 200 302 eternalsnow:${w}_table"
  s "$A setblock $((x+2)) 201 302 eternalsnow:${w}_lamp"
  s "$A setblock $((x+4)) 201 303 eternalsnow:${w}_shelf[facing=north]{Items:[{Slot:0b,id:\"minecraft:diamond\",count:1},{Slot:1b,id:\"eternalsnow:starsteel_sword\",count:1},{Slot:2b,id:\"minecraft:apple\",count:1}]}"
  x=$((x+6))
done
s "$A tp Tester 300 202 297 0 18"
shot 20_furniture 10

# сесть на стул правым кликом и посмотреть со стороны
s "gamemode creative Tester"
s "$A tp Tester 295.5 200 299.6 0 29"
sleep 3
xdotool mousemove 640 360 sleep 0.5 mousedown 3 sleep 0.3 mouseup 3
sleep 2
xdotool key F5; sleep 0.5; xdotool key F5
shot 21_sitting 4
xdotool key F5
s "ride Tester dismount"

# предметы в руке, от первого и от третьего лица
s "$A fill 294 200 296 306 204 303 minecraft:air"
s "$A tp Tester 300 200 300 180 0"
n=30
for it in abyssite_sword abyssite_pickaxe starsteel_axe starsteel_hoe starsteel_shovel dragon_horn; do
  s "item replace entity Tester weapon.mainhand with eternalsnow:$it"
  shot ${n}_$it 4
  xdotool key F5; xdotool key F5
  shot ${n}_${it}_side 3
  xdotool key F5
  n=$((n+1))
done

# шахта и подземелье изнутри: шаблоны ставятся без поворота в известном месте
s "gamemode spectator Tester"
s "$A tp Tester 914 130 890"
sleep 20
s "$T:abyss_mine 900 100 900"
s "$A tp Tester 902 126 898 -40 25"
shot 40_mine_house 12
s "$A tp Tester 914.5 101 905 0 5"
shot 41_mine_tunnel 8
s "$A tp Tester 1107 130 1160"
sleep 20
s "$T:abyss_dungeon 1100 100 1100"
s "$A tp Tester 1107.5 122 1152 180 20"
shot 42_dungeon_top 12
s "$A tp Tester 1107.5 102 1135 180 10"
shot 43_dungeon_traps 8
s "$A tp Tester 1107.5 103 1124 180 5"
shot 44_dungeon_hall 8
s "$A tp Tester 1107.5 103 1108.5 180 12"
shot 45_dungeon_treasure 8

cp client.log /tmp/server/log.txt "$SHOTS/" 2>/dev/null
cp /tmp/server/log.txt "$SHOTS/server.log"
ls -la "$SHOTS"
grep -nE "ERROR|Exception|Missing textur|Unable to load|Failed to load|Using missing|crash" "$SHOTS/client.log" | head -n 80
echo stop >&3
sleep 10
true
