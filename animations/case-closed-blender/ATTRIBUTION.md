# Character work

The facial color source is a newly generated sheet of fictional Indian family portraits. It contains four subjects for two characters at two different ages. No image of the original Instagram cast was used for texture or likeness. The figures, studio, wedding, props and cameras are native Blender elements.

The lead heads use landmarks from [Google AI Edge Face Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker/python). The facial mesh uses the triangle connectivity and a depth contribution from [MediaPipe’s canonical face](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/modules/face_geometry/data/canonical_face_model.obj), modified to fit these portraits, extend the cranium and support animated expressions. MediaPipe is licensed under Apache 2.0. The upstream license is enclosed.

The two leads use expression keys for smile and cheek lift, jaw and lower lip, eyelid closure, brow raising and horizontal gaze. Wedding guests share the simpler background character designs. The performance is a stylized approximation of speech. There is no performance capture or recorded actor footage.
