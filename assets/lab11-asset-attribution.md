# Lab 11 carpet photograph and camera pixels

The carpet image in this laboratory is **Carpet 015** from **ambientCG**. The original provider identifies the asset as a red carpet captured using **surface photogrammetry**, representing approximately 40 cm × 40 cm. It is a processed photographic surface scan, not a generated or procedural carpet.

- Original asset: https://ambientcg.com/view?id=Carpet015
- Official download: https://ambientcg.com/get?file=Carpet015_1K-JPG.zip
- Original file within the archive: `Carpet015_1K-JPG_Color.jpg`
- License: **Creative Commons CC0 1.0 Universal**, https://creativecommons.org/publicdomain/zero/1.0/
- Provider's license statement: https://docs.ambientcg.com/license/
- Local image: `lab11-carpet.jpg`, copied without modification from the original 1024 × 1024 RGB JPEG.
- Original JPEG SHA-256: `3d0af57bf282a8b4fe61641d3b482052df3f9ead626b8db85524dbf61d9b74da`

Suggested credit: “Carpet 015” from ambientCG, surface photogrammetry, CC0 1.0 Universal. Credit is voluntary under CC0; provenance is retained here for reproducibility.

## Shared camera sample

`lab11-texture-data.js` contains a 32 × 32 RGB sample obtained by applying Pillow's BOX downsampling to the original color image. Browser and Node simulations use these identical integer RGB values. SHA-256 of the 3,072 RGB bytes: `4332ddd9e338c007b812283b701c0c185e506f6b2258250237ea101b2115ee35`.

The ordinary floor is a deliberately synthetic, uniform neutral surface with RGB (223, 226, 229). It is not represented as a second photograph. The camera simulator composes a local surface image; the fixed classifier receives image features, not the simulator's surface identity. The photographic texture is an input asset, not evidence that a general visual recognition system has been trained.

## Reference

[1] ambientCG, “Carpet 015,” *ambientCG*. [Online]. Available: https://ambientcg.com/view?id=Carpet015. License: CC0 1.0 Universal.
