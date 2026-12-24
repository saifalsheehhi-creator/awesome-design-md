# Global Sport × Designer Outlet: 60 s vertical commercial

Remotion + React + TypeScript, 1080×1920, 30 fps, 1800 frames. Composition: `Commercial`.

    npm install
    npx remotion render Commercial out/commercial.mp4

## Not in git
The repository is public, so store photos, rendered plates and audio masters are left out. The render needs:

- `public/img/`: cropped store photos and grain tiles
- `public/plates/*.mp4`: 3D shots, from `pipeline/scenes.py` (Blender `bpy`) and `pipeline/proxy.py`
- `public/master.wav`: final mix, from `pipeline/score.py` and `pipeline/mix.py`

The pipeline scripts use the working paths they were written with; adjust them before running elsewhere.

## Credits
- "Materials Variants Shoe" © 2021 Shopify, CC BY 4.0 (recoloured and relit)
- "Chronograph Watch" © 2025 Darmstadt Graphics Group GmbH, artist Eric Chadwick, CC BY 4.0 (relit)
- Orchestral samples: VSCO 2 Community Edition, CC0. The score is original.
- Fonts: Archivo and Montserrat, SIL Open Font License
