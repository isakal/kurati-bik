"""MediaPipe Pose landmark indices and the skeleton we draw.

"Left" and "right" are the person's own sides, as MediaPipe reports them.
"""

NOSE = 0
LEFT_EAR, RIGHT_EAR = 7, 8
LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_ELBOW, RIGHT_ELBOW = 13, 14
LEFT_WRIST, RIGHT_WRIST = 15, 16
LEFT_PINKY, RIGHT_PINKY = 17, 18
LEFT_INDEX, RIGHT_INDEX = 19, 20
LEFT_THUMB, RIGHT_THUMB = 21, 22
LEFT_HIP, RIGHT_HIP = 23, 24
LEFT_KNEE, RIGHT_KNEE = 25, 26
LEFT_ANKLE, RIGHT_ANKLE = 27, 28
LEFT_HEEL, RIGHT_HEEL = 29, 30
LEFT_FOOT, RIGHT_FOOT = 31, 32

NUM_LANDMARKS = 33

# Landmarks that belong to each of the five card parts.
PARTS: dict[str, tuple[int, ...]] = {
    "head": tuple(range(0, 11)),
    "left_arm": (LEFT_SHOULDER, LEFT_ELBOW, LEFT_WRIST, LEFT_PINKY, LEFT_INDEX, LEFT_THUMB),
    "right_arm": (RIGHT_SHOULDER, RIGHT_ELBOW, RIGHT_WRIST, RIGHT_PINKY, RIGHT_INDEX, RIGHT_THUMB),
    "left_leg": (LEFT_HIP, LEFT_KNEE, LEFT_ANKLE, LEFT_HEEL, LEFT_FOOT),
    "right_leg": (RIGHT_HIP, RIGHT_KNEE, RIGHT_ANKLE, RIGHT_HEEL, RIGHT_FOOT),
}

# Bones drawn in the debug overlay, grouped by part so each part gets its own colour.
BONES: dict[str, tuple[tuple[int, int], ...]] = {
    "head": ((0, 1), (1, 2), (2, 3), (3, 7), (0, 4), (4, 5), (5, 6), (6, 8), (9, 10)),
    "torso": (
        (LEFT_SHOULDER, RIGHT_SHOULDER),
        (LEFT_SHOULDER, LEFT_HIP),
        (RIGHT_SHOULDER, RIGHT_HIP),
        (LEFT_HIP, RIGHT_HIP),
    ),
    "left_arm": (
        (LEFT_SHOULDER, LEFT_ELBOW),
        (LEFT_ELBOW, LEFT_WRIST),
        (LEFT_WRIST, LEFT_PINKY),
        (LEFT_WRIST, LEFT_INDEX),
        (LEFT_PINKY, LEFT_INDEX),
        (LEFT_WRIST, LEFT_THUMB),
    ),
    "right_arm": (
        (RIGHT_SHOULDER, RIGHT_ELBOW),
        (RIGHT_ELBOW, RIGHT_WRIST),
        (RIGHT_WRIST, RIGHT_PINKY),
        (RIGHT_WRIST, RIGHT_INDEX),
        (RIGHT_PINKY, RIGHT_INDEX),
        (RIGHT_WRIST, RIGHT_THUMB),
    ),
    "left_leg": (
        (LEFT_HIP, LEFT_KNEE),
        (LEFT_KNEE, LEFT_ANKLE),
        (LEFT_ANKLE, LEFT_HEEL),
        (LEFT_HEEL, LEFT_FOOT),
        (LEFT_ANKLE, LEFT_FOOT),
    ),
    "right_leg": (
        (RIGHT_HIP, RIGHT_KNEE),
        (RIGHT_KNEE, RIGHT_ANKLE),
        (RIGHT_ANKLE, RIGHT_HEEL),
        (RIGHT_HEEL, RIGHT_FOOT),
        (RIGHT_ANKLE, RIGHT_FOOT),
    ),
}
