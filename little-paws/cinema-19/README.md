# Little Paws Cinema 19 — integrated studio and pose review
Four extra editable studio camera presets paired to the original four pose
actions, 4:3 studio framing, and an expanded matte floor removing its visible
top edge. Original studio cameras remain; original marked dog collection
records and all original actions are exact. Blender 3.6.23.
The private animated master is byte identical to Cinema 18.

Use the named pose action and its corresponding `Cinema 19 | ...` camera in the
studio scene. Recreate the presets from Cinema 18 using
`blender -b Cinema18.blend --python build_pose_studio.py -- Cinema19.blend`.
`render_pose_studio.py` produces only four stills, not video.

The integrated review checks all 19 master scenes via diagnostic stills,
35 bones, 12 native grooms, 12,372 body-skin faces with no nonmanifold edges,
fresh append, manual expression controls, 678 stance pairs and 936 sole samples.
Overview gait contact values match Cinema 08 reference exactly. The Final Render
scene has an inherited first-sample outlier (frame 147), identical to the
same-scene Cinema 08 reference; this specific test is not a new regression or
claim that every frame is collision-free. Camera margins are sampled geometry
plus a coat envelope, checked in actual projection. No videos or private garden
scene files are published.
