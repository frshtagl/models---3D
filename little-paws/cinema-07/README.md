# Little Paws | Cinema 07 — fine layered coat

Blender 3.6.23 cumulative revision of Cinema 06. The original mesh, 35-bone skeleton, eye/lid animation, claws, pad geometry, nine existing grooms and tail-tip fibers are retained. It adds three separately editable native HAIR particle systems:

- **Dense short body underfur:** blanket of finer low-profile fibers, tapered away from the lower limbs and the existing chest bib.
- **Fine dorsal paw fleece:** short close-spaced fibers on the toe tops and lateral surfaces; explicit weight-bearing sole exclusion and shorter fibers near pad boundaries.
- **Short facial underfur:** localized plush brow and cheek coverage with conservative orbital, nose and mouth exclusion.

Five existing body/head/muzzle systems have finer radii, denser guides and more interpolated children, reduced clumping, finer root-to-tip pigment and a blend of directional keratin scattering and existing diffuse shading. The four ear/tail systems are unchanged. Twelve native systems now specify 33,470 guides and 644,130 nominal guides-plus-render-children (previously 18,550 and 281,230); these are configuration counts, not a claim of exact visible fibers. Density masks, display settings and camera visibility affect actual rendered count.

All geometry, original vertex group names/weights, previous groom seeds and density/length groups are identical after reopening both files. The 19 original animated scenes, sampled rig and blink states were checked. New mask audits verify no paw weight-bearing vertex receives new density, and full 4,000-guide rest inspection gives minimum actual dorsal paw guide height 0.06473 BU, above the existing pad contact surfaces (this is a guide test, not a guarantee for every rendered interpolated strand). All 2,400 new facial guides were also examined at rest against both exposed eye globes; zero sampled guide keys intruded into either exposed globe. Full-body and macro face/paw comparison stills are saved privately.

To reproduce on the previous version:
```sh
blender -b Little_Paws_Cinema_06_Library.blend --python-exit-code 7 --python upgrade_coat.py -- Little_Paws_Cinema_07_Library.blend
```

All materials are original procedural nodes. The 19-scene animated garden master is not distributed in this repository.
