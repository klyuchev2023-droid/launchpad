#!/usr/bin/env bash
# Запускает настоящий сервер с модом и проверяет, что мир и измерение бездны создаются.
set -e
JAR=$(realpath "$(ls build/libs/*.jar | grep -v -e sources -e dev | head -n 1)")
rm -rf /tmp/server && mkdir -p /tmp/server/mods && cd /tmp/server
curl -fsSL -o server.jar https://meta.fabricmc.net/v2/versions/loader/1.21.1/0.16.5/1.0.1/server/jar
curl -fsSL -o mods/fabric-api.jar "https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/0.102.0%2B1.21.1/fabric-api-0.102.0%2B1.21.1.jar"
cp "$JAR" mods/
echo "eula=true" > eula.txt
printf 'online-mode=false\nmax-tick-time=-1\n' > server.properties
mkfifo cmd
java -Xmx3G -jar server.jar nogui < cmd > log.txt 2>&1 &
PID=$!
exec 3> cmd
for i in $(seq 1 120); do
  grep -q 'Done (' log.txt && break
  kill -0 $PID 2>/dev/null || break
  sleep 3
done
if ! grep -q 'Done (' log.txt; then cat log.txt; echo "Сервер не запустился"; exit 1; fi
echo "execute in eternalsnow:abyss run forceload add -96 -96 95 95" >&3
sleep 60
# сколько камня бездны сгенерировалось (заодно проверка, что острова есть)
for x in -96 -64 -32 0 32 64; do
  echo "execute in eternalsnow:abyss run fill $x 30 0 $((x+31)) 157 7 minecraft:stone replace eternalsnow:abyss_stone" >&3
done
sleep 10
# постройки: каждая должна ставиться и находиться в мире
echo "forceload add -48 -48 47 47" >&3
sleep 30
STRUCTS="abandoned_fortress ice_tower labyrinth snow_village sunken_temple sky_islands"
for n in $STRUCTS; do
  echo "place structure eternalsnow:$n -16 100 -16" >&3
  sleep 3
  echo "locate structure eternalsnow:$n" >&3
  sleep 8
done
for b in eternal_winter glowing_forest crystal_caves; do
  echo "locate biome eternalsnow:$b" >&3
  sleep 10
done
sleep 20
# содержимое бездны
for n in abyss_citadel abyss_tower abyss_ruins abyss_crystal; do
  echo "execute in eternalsnow:abyss run place structure eternalsnow:$n 0 80 0" >&3
  sleep 4
  echo "execute in eternalsnow:abyss run locate structure eternalsnow:$n" >&3
  sleep 6
done
sleep 10
# новые постройки и дерево
for n in abyss_house abyss_camp abyss_well abyss_lake; do
  echo "execute in eternalsnow:abyss run place structure eternalsnow:$n 0 90 0" >&3
  sleep 4
done
# новые места бездны и их деревья
for b in abyss_thicket abyss_crystal_fields abyss_mushroom_valley; do
  echo "execute in eternalsnow:abyss run locate biome eternalsnow:$b" >&3
  sleep 10
done
x=-80
for t in verdant_tree thicket_tree crystal_tree glowshroom_tree; do
  # три попытки на каждое дерево: одна посадка изредка не проходит сама по себе
  for i in 1 2 3; do
    echo "execute in eternalsnow:abyss run fill $((x-3)) 199 -3 $((x+3)) 199 3 eternalsnow:abyss_grass" >&3
    sleep 1
    echo "execute in eternalsnow:abyss run place feature eternalsnow:$t $x 200 0" >&3
    sleep 2
    x=$((x+12))
  done
done
# шахта и подземелье ставятся и находятся
for n in abyss_mine abyss_dungeon; do
  echo "execute in eternalsnow:abyss run place structure eternalsnow:$n 40 90 40" >&3
  sleep 4
  echo "execute in eternalsnow:abyss run locate structure eternalsnow:$n" >&3
  sleep 8
done
# мебель: блоки ставятся и сервер не падает
x=0
for f in chair table lamp shelf; do
  echo "execute in eternalsnow:abyss run setblock $x 199 2 eternalsnow:oak_$f" >&3
  sleep 1
  x=$((x+1))
done
# мобы бездны и портал
for n in abyss_golem abyss_hound abyss_eye abyss_portal abyss_cow abyss_sheep abyss_pig abyss_chicken eternal_lord ice_king emerald_lord abyss_horse abyss_wolf abyss_rabbit abyss_fox abyss_dragon; do
  echo "execute in eternalsnow:abyss run summon eternalsnow:$n 0 100 0" >&3
  sleep 3
done
sleep 10
echo stop >&3
if ! timeout 150 tail --pid=$PID -f /dev/null; then
  echo "=== Сервер завис. Стек потоков ==="
  jstack $PID | grep -A40 -E '"Server thread"|"Worker-Main' | head -n 150 || true
  echo "=== Конец журнала ==="
  grep -m1 -A60 -E 'Exception|ERROR' log.txt || true
  tail -n 30 log.txt
  kill -9 $PID
  exit 1
fi
grep -E 'Successfully filled|No blocks|not loaded|Unknown|Incorrect' log.txt || true
if grep -E "Failed to load datapacks|Couldn't parse|Parsing error|Failed to parse|Encountered an unexpected exception|Missing element|Unbound values|Feature order cycle|Mixin apply failed" log.txt; then
  grep -E -B3 -A20 'ERROR|Exception' log.txt | head -n 200; exit 1
fi
grep -q 'Successfully filled' log.txt || { tail -n 80 log.txt; echo "В бездне не появились острова"; exit 1; }
grep -E 'Placed|Failed to place|Generated structure|The nearest|Could not|Failed to|no element' log.txt || true
[ "$(grep -c 'Generated structure' log.txt)" -ge 16 ] || { tail -n 120 log.txt; echo "Не все постройки поставились"; exit 1; }
[ "$(grep -c 'The nearest eternalsnow:' log.txt)" -ge 15 ] || { echo "Не всё находится в мире"; exit 1; }
[ "$(grep -c 'Summoned new' log.txt)" -ge 16 ] || { tail -n 80 log.txt; echo "Не все мобы призвались"; exit 1; }
grep -E 'eternalsnow:abyss_(thicket|crystal_fields|mushroom_valley)' log.txt || true
for t in verdant_tree thicket_tree crystal_tree glowshroom_tree; do
  grep -q "Placed \"eternalsnow:$t\"" log.txt || { tail -n 80 log.txt; echo "Дерево $t не выросло"; exit 1; }
done
[ "$(grep -cE 'The nearest eternalsnow:abyss_(thicket|crystal_fields|mushroom_valley)' log.txt)" -ge 3 ] || { echo "Не все новые места есть в мире"; exit 1; }
echo "Проверка сервера пройдена"
