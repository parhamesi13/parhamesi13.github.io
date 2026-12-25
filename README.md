# Bitewise

A food diary that runs in the browser and keeps everything on your own phone.

Product data comes from [Open Food Facts](https://world.openfoodfacts.org), available under the Open Database License.
Barcode reading uses [zxing-wasm](https://github.com/Sec-ant/zxing-wasm) (MIT). The typeface is Geist (SIL Open Font License).

## Exercises and coaching

Exercise names, muscles, equipment and instructions are adapted from [exercises-dataset](https://github.com/hasaneyldrm/exercises-dataset) (MIT, see LICENSE-exercises.txt). Its images and animations are not included.

The line drawings in `demo/` and some instructions are adapted from [Everkinetic](https://github.com/everkinetic/data) by Greg Priday, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). They were recolored, resized and converted to WebP, and are shared under the same license.

The diet and coaching rules follow [agent-skills](https://github.com/JayRHa/agent-skills) by Jannik Reinhard and [nutrition-coach](https://github.com/NataMoroz/nutrition-coach) by Nataliia Moroz (both MIT).

The pictures of the coach and the people were made by Parham. `tools/art/tiger.py` cuts out the coach and the exercises, and `tools/art/people.py` cuts out the body types and the muscle map. Run `python3 tools/version.py` before publishing, so phones fetch the new files.
