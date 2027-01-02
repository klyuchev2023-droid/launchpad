"""Сжимает большие картинки без изменения размера: палитра до 256 цветов + oxipng. Мелкие только без потерь."""
import glob, os
import imagequant, oxipng
from PIL import Image

T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures'
before = after = 0
for f in glob.glob(T + '/**/*.png', recursive=True):
    size = os.path.getsize(f)
    before += size
    if size > 60000:
        im = imagequant.quantize_pil_image(Image.open(f).convert('RGBA'), dithering_level=0.7, max_colors=256)
        im.save(f + '.tmp.png', optimize=True)
        if os.path.getsize(f + '.tmp.png') < size * 0.9:
            os.replace(f + '.tmp.png', f)
        else:
            os.remove(f + '.tmp.png')
    oxipng.optimize(f, level=4, strip=oxipng.StripChunks.safe())
    after += os.path.getsize(f)
print(before // 1024, '->', after // 1024, 'KB')
