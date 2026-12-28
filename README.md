# Bitewise

Bitewise is a food diary and coach that runs in the browser and can be added to the home screen of a phone. It is live at https://parhamesi13.github.io

## What it does

- **Food diary.** Type any food, brand or dish and it shows up while you type, in English or Persian. Or scan a barcode, copy a label or take a photo. Log it in grams, ounces, pounds, scoops, cups, spoons or pieces, or add your own food. It adds up calories, protein, carbs and fat, and gives every food a score.
- **Diet plan.** It works out a daily goal from age, height, weight, activity and goal, then offers 4 or 5 meals for every time you eat. You can leave out foods such as nuts, dairy or gluten.
- **Workout plan.** It makes a week of training for a gym, dumbbells or no equipment, built around the look you want and the areas you choose. The coach, a tiger in a black and blue suit, shows the moves.
- **Two coaches.** One for food and one for training. They answer common questions on the phone itself.
- **Progress.** Streak, calories, weight, and a map of the muscles you trained in the last 7 days.

## Privacy

Everything you enter stays on your own phone. There is no account and no server of ours. Food search uses lists that come with the app. Scanning a barcode, or tapping Search more products online, asks Open Food Facts. Food photos, the body scan and free questions to the coach are optional and go to Google AI with your own key, and the app says so first. After the first visit the app also opens without internet.

Bitewise gives general advice for healthy adults. It is not medical care.

## How it is built

Plain HTML, CSS and JavaScript, with no framework and no build step. The diary is kept in IndexedDB, and a service worker keeps the app on the phone.

- `app.js` is the diary, `coach.js` is the plans and the coaches, `sw.js` is the offline part.
- `foods/` holds the food lists: `basics.txt` is always on the phone, and `p/` has one small file for each beginning of a word, fetched when it is needed. `tools/foods/` makes them, and says where the data comes from.
- `tools/art/` cuts the pictures of the coach and the people out of the original sheets.
- Run `python3 tools/version.py` before publishing, so phones fetch the new files.

## Copyright

Copyright © 2026 Parham. All rights reserved.

The code, the design, the Bitewise name and logo, the coach and the pictures of the people may not be copied, changed, reused or published without written permission. You are welcome to use the app at the address above.

The parts below belong to others and keep their own licenses.

- Exercise names, muscles, equipment and instructions are adapted from [exercises-dataset](https://github.com/hasaneyldrm/exercises-dataset) (MIT, see `LICENSE-exercises.txt`). Its images and animations are not included.
- The line drawings in `demo/` and some instructions are adapted from [Everkinetic](https://github.com/everkinetic/data) by Greg Priday, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). They were recolored, resized and converted to WebP, and are shared under the same license.
- The diet and coaching rules follow [agent-skills](https://github.com/JayRHa/agent-skills) by Jannik Reinhard and [nutrition-coach](https://github.com/NataMoroz/nutrition-coach) by Nataliia Moroz (both MIT).
- Product data comes from [Open Food Facts](https://world.openfoodfacts.org). The product lists in `foods/p/` and `foods/p.json` are made from it and are shared under the same [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/), see `foods/LICENSE.txt`.
- Everyday foods come from [USDA FoodData Central](https://fdc.nal.usda.gov) (public domain).
- Barcode reading uses [zxing-wasm](https://github.com/Sec-ant/zxing-wasm) (MIT). The typeface is Geist (SIL Open Font License).
