---
# The columns and links of the page. In the body below, `[words]{#id}` marks words that links join to parts of the model.
title: The Human Body
columns:
  - kind: text
    id: tx
    title: Text
    items:
      - { id: body, body: true, title: The Human Body }
  - kind: anatomy
    id: an
    title: Anatomy
    items:
      - { id: skull, label: Skull, latin: 'cranium', select: ['ZA:collection:Cranium'] }
      - { id: spine, label: Spine, latin: 'columna vertebralis', select: ['TA98BODY:A02.2.00.001'], view: back }
      - { id: ribs, label: Ribs, latin: 'costae', select: ['TA98BODY:A02.3.01.001'] }
      - { id: sternum, label: Breastbone, latin: 'sternum', select: ['ZA:collection:Sternum'], view: front }
      - { id: femur, label: Thigh bone, latin: 'femur', select: ['TA98BODY:A02.5.04.001'], view: front }
      - { id: stapes, label: Stirrup, latin: 'stapes', select: ['ZA:Stapes.l'] }
      - { id: biceps, label: Biceps, latin: 'm. biceps brachii', select: ['TA98MAJORMUSCLE:A04.6.02.013'], view: front }
      - { id: triceps, label: Triceps, latin: 'm. triceps brachii', select: ['TA98MAJORMUSCLE:A04.6.02.019'], view: back }
      - { id: gluteus, label: Gluteus maximus, latin: 'm. gluteus maximus', select: ['ZA:Gluteus maximus muscle.l', 'ZA:Gluteus maximus muscle.r'], view: back }
      - { id: achilles, label: Achilles tendon, latin: 'tendo calcaneus', select: ['ZA:Calcaneal tendon.l', 'ZA:Calcaneal tendon.r'], view: back }
      - { id: heart, label: Heart, latin: 'cor', select: ['TA98HEART:male:whole'] }
      - { id: cavae, label: Venae cavae, latin: 'venae cavae', select: ['BDM:male:human_20_male_cardiovascular_system-superior_vena_cava_ID', 'BDM:male:human_20_male_cardiovascular_system-inferior_vena_cava_ID'], view: front, around: [skeletal, cardiac] }
      - { id: atrium, label: Right atrium, latin: 'atrium dextrum', select: ['BDH:male:human_20_male_cardiovascular_system-right_atrium_ID'], around: [skeletal, cardiac] }
      - { id: pulmonary, label: Pulmonary trunk, latin: 'truncus pulmonalis', select: ['BDM:male:human_20_male_cardiovascular_system-pulmonary_trunk_ID'], around: [skeletal, cardiac] }
      - { id: ventricle, label: Left ventricle, latin: 'ventriculus sinister', select: ['BDH:male:human_20_male_cardiovascular_system-left_ventricle_ID'], around: [skeletal, cardiac] }
      - { id: aorta, label: Aorta, latin: 'aorta', select: ['BDM:male:human_20_male_cardiovascular_system-aortic_arch_ID', 'BDM:male:human_20_male_cardiovascular_system-thoracic_aorta_ID', 'BDM:male:human_20_male_cardiovascular_system-abdominal_aorta_ID'], around: [skeletal, cardiac] }
      - { id: trachea, label: Windpipe, latin: 'trachea', select: ['LOCAL:male:trachea'], view: front }
      - { id: lungs, label: Lungs, latin: 'pulmones', select: ['TA98PULMONARY:male:whole'], view: front }
      - { id: diaphragm, label: Diaphragm, latin: 'diaphragma', select: ['ZA:Diaphragm'] }
      - { id: gullet, label: Gullet, latin: 'oesophagus', select: ['ZA:Oesophagus'] }
      - { id: stomach, label: Stomach, latin: 'gaster', select: ['ZA:Stomach'] }
      - { id: small-intestine, label: Small intestine, latin: 'intestinum tenue', select: ['ZA:Duodenum', 'ZA:Jejunum', 'LOCAL:male:small_intestine_illium'], view: front }
      - { id: large-intestine, label: Large intestine, latin: 'intestinum crassum', select: ['HA:large-intestine'], view: front }
      - { id: liver, label: Liver, latin: 'hepar', select: ['ZA:Liver'], view: front }
      - { id: gallbladder, label: Gallbladder, latin: 'vesica biliaris', select: ['ZA:Gallbladder'], around: [skeletal, digestive] }
      - { id: pancreas, label: Pancreas, latin: 'pancreas', select: ['ZA:Pancreas'], view: front }
      - { id: kidneys, label: Kidneys, latin: 'renes', select: ['ZA:Kidney.l', 'ZA:Kidney.r'], view: back }
      - { id: ureters, label: Ureters, latin: 'ureteres', select: ['TA98URETER:A08.2.01.001'], view: front, around: [skeletal, urinary] }
      - { id: bladder, label: Bladder, latin: 'vesica urinaria', select: ['ZA:Urinary bladder'], view: front, around: [skeletal, urinary] }
      - { id: brain, label: Brain, latin: 'encephalon', select: ['ZA:collection:Brain'], view: side }
      - { id: cerebellum, label: Cerebellum, latin: 'cerebellum', select: ['ZA:collection:Cerebellum'], view: side, around: [skeletal, nervous] }
      - { id: sciatic, label: Sciatic nerve, latin: 'n. ischiadicus', select: ['ZA:Sciatic nerve.l', 'ZA:Sciatic nerve.r'], view: back }
links:
  - { from: w-skull, to: skull, type: shown-on-body }
  - { from: w-spine, to: spine, type: shown-on-body }
  - { from: w-ribs, to: ribs, type: shown-on-body }
  - { from: w-sternum, to: sternum, type: shown-on-body }
  - { from: w-femur, to: femur, type: shown-on-body }
  - { from: w-stapes, to: stapes, type: shown-on-body }
  - { from: w-biceps, to: biceps, type: shown-on-body }
  - { from: w-triceps, to: triceps, type: shown-on-body }
  - { from: w-gluteus, to: gluteus, type: shown-on-body }
  - { from: w-achilles, to: achilles, type: shown-on-body }
  - { from: w-heart, to: heart, type: shown-on-body }
  - { from: w-cavae, to: cavae, type: shown-on-body }
  - { from: w-atrium, to: atrium, type: shown-on-body }
  - { from: w-pulmonary, to: pulmonary, type: shown-on-body }
  - { from: w-ventricle, to: ventricle, type: shown-on-body }
  - { from: w-aorta, to: aorta, type: shown-on-body }
  - { from: w-trachea, to: trachea, type: shown-on-body }
  - { from: w-lungs, to: lungs, type: shown-on-body }
  - { from: w-diaphragm, to: diaphragm, type: shown-on-body }
  - { from: w-gullet, to: gullet, type: shown-on-body }
  - { from: w-stomach, to: stomach, type: shown-on-body }
  - { from: w-small-intestine, to: small-intestine, type: shown-on-body }
  - { from: w-large-intestine, to: large-intestine, type: shown-on-body }
  - { from: w-liver, to: liver, type: shown-on-body }
  - { from: w-gallbladder, to: gallbladder, type: shown-on-body }
  - { from: w-pancreas, to: pancreas, type: shown-on-body }
  - { from: w-kidneys, to: kidneys, type: shown-on-body }
  - { from: w-ureters, to: ureters, type: shown-on-body }
  - { from: w-bladder, to: bladder, type: shown-on-body }
  - { from: w-brain, to: brain, type: shown-on-body }
  - { from: w-cerebellum, to: cerebellum, type: shown-on-body }
  - { from: w-sciatic, to: sciatic, type: shown-on-body }
---

A short tour of the body. Click a tinted word, or a name beside the model, and the model turns to that part; click the name again for the whole body. Drag the model to turn it, scroll to come closer.

**Bones**

An adult has 206 bones. The [skull]{#w-skull} guards the brain. The [spine]{#w-spine} carries the head and trunk, and the spinal cord runs down inside it. Twelve pairs of [ribs]{#w-ribs} curve forward from the spine, most of them to the [breastbone]{#w-sternum}, and make a cage around the heart and lungs. The [thigh bone]{#w-femur} is the longest and strongest bone, about a quarter of a person’s height. The smallest is the [stirrup]{#w-stapes}, one of three tiny bones that carry sound through the middle ear.

**Muscles**

Muscles can only pull, so many work in pairs: the [biceps]{#w-biceps} bends the elbow and the [triceps]{#w-triceps} straightens it. The [gluteus maximus]{#w-gluteus} straightens the hip when we climb or stand up. The calf muscles pull on the heel through the [Achilles tendon]{#w-achilles} and lift us onto our toes.

**Heart and blood**

The [heart]{#w-heart} is about the size of a fist and beats some 100,000 times a day. It is two pumps side by side. Blood from the body comes back through the two [venae cavae]{#w-cavae} into the [right atrium]{#w-atrium}, and the right ventricle sends it through the [pulmonary trunk]{#w-pulmonary} to the lungs. It returns full of oxygen to the left side, where the [left ventricle]{#w-ventricle}, with the thickest wall, drives it into the [aorta]{#w-aorta} and on to the whole body.

**Breath**

Air goes down the [windpipe]{#w-trachea}, which rings of cartilage hold open, and divides between the two [lungs]{#w-lungs}. Below them lies the [diaphragm]{#w-diaphragm}, a dome of muscle: when it tightens it flattens, and air is drawn in.

**Food**

Food passes down the [gullet]{#w-gullet} to the [stomach]{#w-stomach}, which churns it with acid, and then into the [small intestine]{#w-small-intestine}, about three metres long in a living person, where nearly all of the nourishment is taken up. The [large intestine]{#w-large-intestine} takes back most of the water that is left. The [liver]{#w-liver}, the largest gland, makes bile to break up fat, and the [gallbladder]{#w-gallbladder} stores it. The [pancreas]{#w-pancreas}, behind the stomach, makes digestive juice, and insulin, which governs the sugar in the blood.

**Water**

The two [kidneys]{#w-kidneys} filter 150 to 180 litres of fluid out of the blood every day and give back about 99 parts in a hundred. The rest runs down the [ureters]{#w-ureters} to the [bladder]{#w-bladder}.

**Nerves**

The [brain]{#w-brain} is where we feel, think and decide. Behind and below, the [cerebellum]{#w-cerebellum} keeps movement smooth and balanced. Nerves join the brain and spinal cord to the rest of the body; the [sciatic nerve]{#w-sciatic} runs from the lower back through the hip and down the back of the thigh.

**References**

- Facts and figures: [Anatomy and Physiology 2e](https://openstax.org/books/anatomy-and-physiology-2e/pages/1-introduction), OpenStax, CC BY 4.0; the wording is this site’s own.
- Latin names: *Terminologia Anatomica*, 1998.
- 3D model: [Human Atlas](https://ctzurcanu.github.io/human-atlas/) by Christian Tzurcanu, GPL-3.0. Its anatomical data come from [many sources, each with its own licence](https://github.com/ctzurcanu/human-atlas/blob/main/ATTRIBUTION.md).
