# GS1 sales-round simulation (thread, 15 Dec 2026)
Ask: Elihu "לבנות סימולציה" after coordinator's GS1 review. deploy.ps1 was already sent by the coordinator (timeline 21:20), not mine.
Source: uploads/hearth/812792b3-... (GS1 JSON, 33 events e1-e33, products orange/clementine bag 3kg, strawberry basket weight 0, crateKg 25, spare target 3 each).
Checked from file: o1 final 3 oranges = 60, o2 = 20+50+15 = 85, o4 late 1 orange (club) approved; harvest 1 crate orange -> 8 bags, 1 crate clem -> 8, straw 4 baskets.
Spare packs e14-16: orange 4, clem 6, straw 3. o4 from spare -> orange spare 3.
Extra gap found: e33 verifies o2 payment AFTER FINISH_SALE (e32). o4 (20) never verified, no reminder.
Plan: Hebrew RTL artifact, engine in /home/user/sim (scratch). Don't touch pardes repo / Apps Script / sheet.
Sheet preset (bag 4kg, crate 22, prices blank) comes from coordinator review, not rechecked.
## Done 21:28
Page published: artifact slug 118980bd-4d7d-428b-b518-ea1b2cebfaf3 (title סימולציה של סבב מכירה), version 1797370064-a7bd.
Engine reproduces the file's 33 events exactly from default inputs (tested in node). End: total 165, verified 145, open 20 (o4). At close (e32): open 105.
Page opens at e18. Presets: GS1 / sheet (crate 22, bag 4kg, prices 0). JSON editor for custom events.
Source files lived in /home/user/sim (scratch, lost on reset); republish = re-read artifact first.
Open model decisions for Elihu: o4 unpaid no reminder at close; o2 payment verified after FINISH_SALE.
