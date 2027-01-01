# Choose the techniques an asset needs

Good materials and engine effects make a model look finished. Used everywhere, they cost memory and frame time and can fight the style. Decide what each asset needs while planning, confirm it when grey passes, and leave the rest out.

**Status.** The decision step is agreed. The recipes are **provisional** until they have been judged on finished assets in the target engine.

## Decide

Go down the table for each asset and write **use**, **later** or **not needed** with a short reason on its work sheet. "Not needed" is a good answer. The stage checker does not read this list, so the textured reviewer should ask for it.

| Technique | Use it when | Leave it out when |
| --- | --- | --- |
| Normal map | Grain, weave, pores or dents should catch the light within a plane | The detail is too small to see from the play camera, or it changes the outline, which needs geometry |
| Roughness, metal and occlusion maps | Parts of one surface shine differently, or hollows need soft shade | One value describes the whole surface |
| Procedural noise | Large areas repeat, or colour should drift over many metres | It would make a designed plane look dirty or busy |
| Subsurface scattering | Skin, wax or thin leaves are seen close, with light behind or beside them | The subject is distant, hard or covered |
| Instancing | Many copies of one piece are on screen | Each copy has its own shape or material |
| Vertex animation | Leaves, grass, cloth edges or banners should sway without a skeleton | The part touches a body or needs collision |
| Emissive | The thing really gives off light | It is only bright or pale |
| Bloom | A light source should glow slightly past its edge | It would blur planes or wash out nearby detail |

### Research, then prove it

Before settling how to do something, look up current best practice and promising newer methods. Do this for modelling and animation methods as well as materials and effects.

1. **Search first.** Read the engine's and tool's own documentation for the version in use, then recent talks, papers and working examples. Note the source and date of each. Do not rely on memory for anything that changes between versions.
2. **Shortlist two or three**, including the simplest one that could work. Check the licence, the cost and whether the engine version supports it.
3. **Prove the choice with a small test** on one real piece, against what the project does now.
4. **Write down the result**, including what was rejected and why, so nobody repeats the search. Look again when the engine version changes or the method falls short.

If a method has already been proved for this kind of asset, reuse it. Keep the search in proportion to the asset.

Test one technique at a time. Take a before and after picture from the play camera in the target engine, with the same light, exposure and frame. Keep it only if the difference is visible and wanted, and record its cost in frame time and memory.

## Surface maps

A model with a colour picture and one roughness number looks flat, however good the shape is. Check the exported file, not the Blender material:

```sh
python3 scripts/glb_maps.py house.glb --need normal roughness occlusion --only wood plaster stone
```

It lists the maps each used material carries. Name the materials that need maps with `--only`. It fails if a needed map is missing or blank, or if the mesh lacks the texture coordinates a map asks for. If the engine adds maps by material name after loading, check them there instead, because the file will rightly not have them.

- **Colour space.** Colour and emissive pictures are sRGB. Normal, roughness, metal and occlusion are plain numbers and must load as linear.
- **Channels.** glTF keeps occlusion in red, roughness in green and metal in blue. Its normal maps point green up. Flip green on a map made the other way.
- **Tangents.** A normal map needs them. Export them, let the engine make them, or use a shader that works them out. A loader may only make them when the file itself has a normal map, so check again if a map is added in code.
- **Mipmaps.** Smaller copies stop distant surfaces sparkling. Many loaders do not make them from PNG or JPEG. Ship compressed textures with mipmaps, or make them when the picture loads. As an example, Bevy 0.17 makes missing tangents for a glTF material with a normal map, but loads a PNG with a single level.
- **The faceted style.** Maps add grain inside a plane. Never paint or bake fake facets into them. On a planed model a normal map taken from the smooth master can soften the planes. That blend is still being tested.

## Ageing and weather by sliders

Drive ageing from a few shared values instead of placing marks by hand. Temperature, moisture, wind and wear decide **which** marks appear and change the material. Age decides **how much**. Wet places gain moss, damp and streaks. Hot, dry ones gain bleaching, dust and split timber. Wind wears the exposed side.

- **One shared set of values** for land, buildings and props. No asset defines its own.
- **Place each mark by cause**, such as shade, shelter, slope, open sky or passing feet.
- **Keep long-term age apart from season and weather.** Age is baked into the model or its maps. Snow, damp and leaf colour come and go, so they must be live. A season never mends a slate or restores bleached wood.
- **Put big changes in the shape and small ones in the material**, so the planes still read. Keep the structure sound.

The direction is agreed. The links between values and marks are **provisional** and only partly built.

## Free textures

Free sets are fine if their licence clearly allows the use. Read the licence on the source page each time. Keep a `SOURCE.txt` beside each set with its name, page address, licence and download date. Take only the maps and sizes the asset needs. Match the project's colours, and remove broad light and dark areas so repeats are harder to spot.

## Things that glow

Only real light sources glow, such as flames, lit windows, crystals and magic. Each one also lights what is around it. A glow that leaves its surroundings dark looks pasted on.

Put every source in the project on **one brightness scale**, so a candle, a hearth and a large spell glow in the right order. Set the scale before tuning single assets. Keep bloom subtle. Compare before and after at night, and check that it does not blur planes or overpower effects that are already approved.

## Judge it in the target engine

Blender is where you build and measure. The target engine decides. Repeat the review there with the project's own lights, tone mapping, exposure and play camera, by day and by night if players see both.

If the two disagree, compare light colour, exposure and tone mapping before changing the asset. In one test a yellow sun turned blue slate grey, and the texture was right all along.

## Time it honestly

A viewer without a window is not held to a screen. It can queue frames faster than the graphics card draws them, and then reports how fast it queued. One viewer reported 3 ms while the card took 49.

Wait for the card, so that no more than two frames are on their way, or read the card's own timers. Keep other work off the machine. Record the resolution, hardware, scene, number of frames, median, 95th percentile and worst frame. Discard earlier figures taken without the wait.
