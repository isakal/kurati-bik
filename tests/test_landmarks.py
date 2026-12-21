from kurati_bik.landmarks import BONES, NUM_LANDMARKS, PARTS


def test_parts_are_the_five_cards():
    assert list(PARTS) == ["head", "left_arm", "right_arm", "left_leg", "right_leg"]


def test_indices_in_range():
    for indices in PARTS.values():
        assert all(0 <= i < NUM_LANDMARKS for i in indices)
    for bones in BONES.values():
        for a, b in bones:
            assert 0 <= a < NUM_LANDMARKS and 0 <= b < NUM_LANDMARKS


def test_left_and_right_do_not_overlap():
    assert not set(PARTS["left_arm"]) & set(PARTS["right_arm"])
    assert not set(PARTS["left_leg"]) & set(PARTS["right_leg"])
