# Japanese references and scale audit

Reference review: 2026-11-23. The Japanese real-world references are the steel plate, blue water pipe and temporary roadwork-covering concept. The road base is an original functional play/display fixture, not a replica of a particular construction site.

| Element | Model mm | Implied full size at 1:64 | Reference / verdict |
|---|---|---|---|
| Steel plate plan | 47.625 × 23.8125 | 3048 × 1524 mm | Matches Japanese 5×10 plate plan; plausible at scale |
| Plate thickness | 1 | 64 mm | Actual reference 22 mm; deliberately 2.91× scale thickness for printing |
| Blue pipe OD | 2.8125 | 180 mm | Matches DN150 water-distribution PE pipe outside diameter |
| Collars | Ø3.6 × 2 long | Ø230.4 × 128 mm | Simplified connection cues; not a dimensionally verified fitting model |
| Work opening | 19 × 42 | 1.216 × 2.688 m | Original scene composition; no surveyed excavation dimensions, uncertain as a specific site replica |
| Excavation depth | 4.4 below deck | 281.6 mm | Deliberately shallow cutaway; not representative of prescribed pipe cover or an engineered excavation |
| Road width | 112 | 7.168 m | Chosen to match the existing model road width; original 2-lane scenery, not a surveyed road |
| Stripe width | 2 | 128 mm | Plausible visual line width; exact pattern/spacing is a toy layout, not a road-marking compliance claim |
| Raised base / approaches | 160 × 112 × 6.7 overall | Not interpreted literally | Functional floor-use support and approaches, exempt from literal terrain scale |

## Sources

- [ジェコス：敷鉄板](https://www.gecoss.co.jp/products_service/products/kozai/shikiteppan/) lists the 5×10 plate as 1524 × 3048 × 22 mm. The existing JP v2 miniature is preserved byte-for-byte; its bevel and enlarged lifting holes remain print-oriented simplifications.
- [クボタケミックス：水道配水用ポリエチレン管](https://www.kubota-chemix.co.jp/product/pickup/hppe.html) identifies the Japanese blue water-distribution pipe family. Its [installation manual, water PE section](https://www.kubota-chemix.co.jp/dcms_media/other/A21_%E6%96%BD%E5%B7%A5%E3%83%9E%E3%83%8B%E3%83%A5%E3%82%A2%E3%83%AB_%E6%B0%B4%E9%81%93PE.pdf) lists DN150 outside diameter 180 mm. The model uses that OD but makes the pipe solid and partly buried, with simplified collars.
- [国土交通省：土木工事安全施工技術指針掲載文](https://www.mlit.go.jp/notice/noticedata/sgml/012/74000345/74000345.html) discusses temporary road restoration and, in limited situations, steel-plate covering, transition treatment and prevention of plate movement. This is evidence of a real Japanese roadwork practice, **not engineering approval for this toy geometry**. The detachable plate and finger scoops deliberately prioritise play access.

## Release decisions

The scale-audit workflow caused the first ramp to be rejected: a 48 mm approach produced a negative bumper-clearance result for the assumed car. The released 64 mm approaches yield approximately 0.39 mm minimum sampled clearance. Exact toy dimensions were not supplied, so the physical route remains unverified.

Existing prints are preserved: no old source, road connector or plate was altered. The new tile is standalone, with no mechanical v5-road join. Original JP v2 plate SHA-256:

`c273ded45cf6c345637e88fd56a2db51f9fed366e5ef55ea90fc3ddc2df03a90`

The mechanism has no hinge, spring, magnet, loose fastener or inaccessible service cavity. Removal is a straight lift; optional coupon testing comes before the full road. This reduces complexity but does not certify finger safety, strength, fatigue or suitability for children. Plate flexure under wheel loads and the ability to grip its edge require a real print test.

See `output/scale_audit.json` for deterministic conversion/bed checks and `output/validation.json` for mesh, ramp, clearance, import and motion-check results. Release verdict: **ready for test print**.
