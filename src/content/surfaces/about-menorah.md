---
# The columns and links of the page. In the body below, `[words]{#id}` marks words that links join to lamps, parts of the model and Bible passages.
title: About Menorah
columns:
  - kind: text
    id: tx
    title: Text
    items:
      - { id: body, body: true, title: About Menorah }
  - kind: xref
    id: xr
    title: Cross-References
    items:
      - { id: x-ex25, ref: 'Exodus 25:31-40', note: The pattern }
      - { id: x-ex37, ref: 'Exodus 37:17-24', note: Bezalel makes it }
      - { id: x-lev24, ref: 'Leviticus 24:1-4', note: 'The light, from evening until morning' }
      - { id: x-num8, ref: 'Numbers 8:1-4', note: The seven lamps are set up }
      - { id: x-1sam3, ref: '1 Samuel 3:3', note: The lamp of God }
      - { id: x-1kings7, ref: '1 Kings 7:49', note: Ten lampstands in Solomon’s Temple }
      - { id: x-zech4, ref: 'Zechariah 4:2-14', note: Zechariah’s vision }
      - { id: x-rev1, ref: 'Revelation 1:12-20', note: 'Seven lampstands, the seven churches' }
  - kind: image
    id: img
    title: Menorah
    items:
      - id: menorah
        src: texts/about-menorah/menorah.webp
        size: [1193, 1687]
        caption: The Temple’s menorah, a replica by The Temple Institute, Jerusalem
        credit: Ariely, Wikimedia Commons, public domain
        # Lamps are numbered from left to right; 4 is the middle one.
        regions:
          - { id: arms, box: [0.06, 0.245, 0.89, 0.3], label: The six arms, point: [0.23, 0.44] }
          - { id: shaft, box: [0.455, 0.245, 0.1, 0.525], label: The middle arm, point: [0.505, 0.5] }
          - { id: base, box: [0.215, 0.775, 0.617, 0.192], label: The stand base }
          - { id: lamp-1, box: [0.017, 0.048, 0.102, 0.057], label: Lamp 1 }
          - { id: lamp-2, box: [0.139, 0.044, 0.12, 0.057], label: Lamp 2 }
          - { id: lamp-3, box: [0.289, 0.041, 0.104, 0.058], label: Lamp 3 }
          - { id: lamp-4, box: [0.444, 0.04, 0.105, 0.058], label: The middle lamp }
          - { id: lamp-5, box: [0.587, 0.037, 0.12, 0.057], label: Lamp 5 }
          - { id: lamp-6, box: [0.734, 0.036, 0.114, 0.054], label: Lamp 6 }
          - { id: lamp-7, box: [0.872, 0.036, 0.114, 0.054], label: Lamp 7 }
  - kind: anatomy
    id: an
    title: Anatomy
    # Only the parts named here, without the rest of the body.
    isolate: true
    items:
      - id: tract
        label: Digestive tract
        latin: canalis digestorius
        select: ['ZA:Gingiva', 'TA98TONGUE:male:mucosa', 'ZA:Soft palate', 'ZA:Uvula of palate', 'ZA:Superior pharyngeal constrictor.l', 'ZA:Superior pharyngeal constrictor.r', 'ZA:Middle pharyngeal constrictor.l', 'ZA:Middle pharyngeal constrictor.r', 'ZA:Inferior pharyngeal constrictor.l', 'ZA:Inferior pharyngeal constrictor.r', 'ZA:Oesophagus', 'ZA:Stomach', 'ZA:Duodenum', 'ZA:Jejunum', 'LOCAL:male:small_intestine_illium', 'HA:large-intestine']
      - { id: buccal, label: Buccal cavity, latin: cavitas oris, select: ['ZA:Gingiva', 'TA98TONGUE:male:mucosa', 'ZA:Soft palate', 'ZA:Uvula of palate'] }
      - { id: nostrils, label: Nostrils, latin: nares, select: ['ZA:collection:Nasal region'], view: inferior, skin: true }
      # The two ducts of an eye are one piece in the model: a cut leaves the lower or the upper one.
      - { id: lower-ducts, label: Lower lacrimal ducts, latin: canaliculi lacrimales, select: ['ZA:collection:Lacrimal canliculus'], view: front, cut: { plane: axial, at: 0.55, flip: true } }
      - { id: higher-ducts, label: Higher lacrimal ducts, latin: canaliculi lacrimales, select: ['ZA:collection:Lacrimal canliculus'], view: front, cut: { plane: axial, at: 0.55 } }
      - id: flow
        label: The flow into one duct
        skin: true
        select: ['ZA:Gingiva', 'TA98TONGUE:male:mucosa', 'ZA:Soft palate', 'ZA:Uvula of palate', 'ZA:collection:Nasal region', 'ZA:collection:Lacrimal canliculus', 'ZA:collection:Lacrimal sac', 'ZA:collection:Nasolacrimal duct', 'ZA:Superior pharyngeal constrictor.l', 'ZA:Superior pharyngeal constrictor.r', 'ZA:Middle pharyngeal constrictor.l', 'ZA:Middle pharyngeal constrictor.r', 'ZA:Inferior pharyngeal constrictor.l', 'ZA:Inferior pharyngeal constrictor.r', 'ZA:Oesophagus']
      - { id: oesophagus, label: Esophagus, latin: oesophagus, select: ['ZA:Oesophagus'] }
      - { id: stomach, label: Stomach, latin: gaster, select: ['ZA:Stomach'], view: front }
links:
  - { from: w-tract, to: tract, type: shown-on-body }
  - { from: w-buccal, to: buccal, type: shown-on-body }
  - { from: w-nostrils, to: nostrils, type: shown-on-body }
  - { from: w-lower, to: lower-ducts, type: shown-on-body }
  - { from: w-higher, to: higher-ducts, type: shown-on-body }
  - { from: w-flow, to: flow, type: shown-on-body }
  - { from: w-esophagus, to: oesophagus, type: shown-on-body }
  - { from: w-stomach, to: stomach, type: shown-on-body }
  - { from: w-base, to: base, type: shown-in-picture }
  - { from: w-lamp-4, to: lamp-4, type: shown-in-picture }
  - { from: w-lamps-35, to: lamp-3, type: shown-in-picture }
  - { from: w-lamps-35, to: lamp-5, type: shown-in-picture }
  - { from: w-lamps-26, to: lamp-2, type: shown-in-picture }
  - { from: w-lamps-26, to: lamp-6, type: shown-in-picture }
  - { from: w-lamps-17, to: lamp-1, type: shown-in-picture }
  - { from: w-lamps-17, to: lamp-7, type: shown-in-picture }
  - { from: w-curved, to: arms, type: shown-in-picture }
  - { from: w-shaft, to: shaft, type: shown-in-picture }
  - { from: lamp-4, to: buccal, type: corresponds-to }
  - { from: lamp-3, to: nostrils, type: corresponds-to }
  - { from: lamp-5, to: nostrils, type: corresponds-to }
  - { from: lamp-2, to: lower-ducts, type: corresponds-to }
  - { from: lamp-6, to: lower-ducts, type: corresponds-to }
  - { from: lamp-1, to: higher-ducts, type: corresponds-to }
  - { from: lamp-7, to: higher-ducts, type: corresponds-to }
  - { from: shaft, to: oesophagus, type: corresponds-to }
  - { from: base, to: stomach, type: corresponds-to }
  - { from: w-menorah, to: x-ex25, type: cross-reference }
  - { from: w-menorah, to: x-ex37, type: cross-reference }
  - { from: w-temple, to: x-1kings7, type: cross-reference }
  - { from: w-seven, to: x-num8, type: cross-reference }
  - { from: w-seven, to: x-zech4, type: cross-reference }
  - { from: w-seven, to: x-rev1, type: cross-reference }
  - { from: w-burning, to: x-lev24, type: cross-reference }
  - { from: w-ner, to: x-1sam3, type: cross-reference }
---

The [menorah]{#w-menorah} of the [Temple]{#w-temple}, set beside the human digestive tract. Click a tinted word, a box in the picture or a name beside the model, and the model turns to that part.

**Table of Correspondence**

| Dimensions | Human Body | Temple’s Menorah |
| --- | --- | --- |
| Anatomical location | [Digestive tract]{#w-tract} | Head of God; nourishment-ingesting organ |
| Main nourishing gate | [Buccal cavity]{#w-buccal} | [Middle lamp]{#w-lamp-4} |
| Secondary nourishing gates | [Nostrils]{#w-nostrils} | [2 lamps]{#w-lamps-35} adjacent to the middle |
| Tertiary nourishing gates | [Lower lacrimal ducts]{#w-lower} | [2 lamps]{#w-lamps-26} distally adjacent to the previous |
| Quaternary nourishing gates | [Higher lacrimal ducts]{#w-higher} | [2 lamps]{#w-lamps-17} distally adjacent to the previous |
| Importance | The human gains vitality by eating and breathing | The Roman-Jewish historian Flavius Josephus states that three of the [seven lamps]{#w-seven} were allowed to burn during the day also |
| Fuel of God: nature | Humans consume solid, liquid and gas | God consumes plasma (korban olah, holocaust) |
| Fuel of God: liquid-like | The unrestricted flow of liquid has a curved trajectory | The [arms are curved]{#w-curved}, fire mimics plasma |
| Flow | The buccal cavity, nostrils and lacrimal ducts [flow]{#w-flow} into the [esophagus]{#w-esophagus} | The arms are attached to the [middle arm]{#w-shaft} |
| End of the flow | [Stomach]{#w-stomach} | [Stand base]{#w-base} |
| Dimensional folding 1 | From multiple ducts into 1 duct | From multiple arms into 1 arm |
| Dimensional folding 2 | | From 1 arm to 1 point |

**Fire Miracle**

This fire miracle happened daily. According to one opinion in the Talmud, only the center lamp was left [burning all day]{#w-burning}, into which as much oil was put as into the others. Although all the other lights were extinguished, that light continued burning oil, in spite of the fact that it had been kindled first. This miracle, according to the Talmud, was taken as a sign that the Shechinah rested among Israel. This lamp was also referred to as the [ner Elohim (lamp of God)]{#w-ner}, mentioned in 1 Samuel 3:3. According to the Talmud, the miracle of the *ner hama’aravi* ended after the High Priesthood of Simon the Just in the 3rd or 4th century BCE.

**References**

- Text: [Menorah](https://ctzurcanu.github.io/ritual/temple/menorah/), from *Ritual* by Christian Tzurcanu. The Fire Miracle comes from Wikipedia, [Temple menorah](https://en.wikipedia.org/wiki/Menorah_(Temple)), CC BY-SA 4.0, which cites the Talmud: Shabbat 22b, Menachot 86b, Yoma 39a.
- Photo of the menorah: [Ariely, Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Menorah_0307.jpg), public domain; its background was removed for this site, along the outline that GalaxyNite drew for an earlier version there.
- 3D model: [Human Atlas](https://ctzurcanu.github.io/human-atlas/) by Christian Tzurcanu, GPL-3.0; its data come from [many sources, each with its own licence](https://github.com/ctzurcanu/human-atlas/blob/main/ATTRIBUTION.md). It shows the buccal cavity by the gums, tongue and soft palate around it, the nostrils by the skin of the nose, and the throat by the muscles of its wall. The lower and higher ducts of an eye are one piece there, so a level cut separates them.
