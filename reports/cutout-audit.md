# Baseline cutout audit

Scored 831 catalog entries before the sample replacement. **698 entries flagged** across the room or the largest detail image. For entries without a dedicated detail image, the largest card fallback is the photo the detail view displays. The Records entries have no standalone product photo or layer to score and carry null scores.

An opaque studio photo counts as a failed transparency check even when the background may have been intentional. A bad verdict means at least one image failed a rule or has a visually confirmed problem. The sheets show the two roles on both backgrounds and the JSON records per-image measurements and problem labels.

Scoring uses up to 640 px per image and flags missing transparency, a light opaque border on at least 65% of one side, at least 40 light transition pixels covering 18% of the transition band, or distant semitransparent coverage of at least 3% of foreground. The shadow or reflection heuristic flags diffuse neutral pixels below the opaque body at 0.9% of foreground. Detached components are flagged when at least three clear the area cutoff and their collective foreground share is at least 0.25%. These heuristics can flag intentional parts or miss opaque reflections attached to the object. Both original toys-092 images were also reviewed visually.

## Room and detail (46)

- batch2-372, poster-001, poster-002, poster-003, poster-004, poster-005, poster-006, poster-007, poster-008, poster-009, poster-010, poster-011
- poster-012, poster-013, poster-016, poster-018, shoes-n014, shoes-n015, shoes-n024, shoes-n025, shoes-n028, shoes-n037, shoes-n038, shoes-n047
- shoes-n055, today-073, today-101, today-103, today-104, today-121, today-141, today-151, today-189, today-318, today-321, today-327
- today-328, today-364, today-369, today-427, toys-042, toys-044, toys-071, toys-092, toys-103, toys-109

## Room only (0)



## Detail only (652)

- accessory-001, batch2-002, batch2-003, batch2-004, batch2-005, batch2-007, batch2-008, batch2-009, batch2-010, batch2-011, batch2-012, batch2-013
- batch2-014, batch2-015, batch2-016, batch2-033, batch2-034, batch2-035, batch2-036, batch2-037, batch2-038, batch2-039, batch2-040, batch2-055
- batch2-056, batch2-057, batch2-073, batch2-074, batch2-075, batch2-076, batch2-077, batch2-078, batch2-079, batch2-080, batch2-081, batch2-082
- batch2-083, batch2-084, batch2-085, batch2-086, batch2-087, batch2-088, batch2-089, batch2-090, batch2-091, batch2-092, batch2-093, batch2-094
- batch2-095, batch2-096, batch2-097, batch2-098, batch2-099, batch2-100, batch2-101, batch2-102, batch2-103, batch2-104, batch2-112, batch2-113
- batch2-114, batch2-115, batch2-116, batch2-117, batch2-118, batch2-119, batch2-121, batch2-122, batch2-123, batch2-124, batch2-126, batch2-127
- batch2-128, batch2-129, batch2-151, batch2-152, batch2-153, batch2-154, batch2-155, batch2-156, batch2-157, batch2-158, batch2-159, batch2-160
- batch2-161, batch2-162, batch2-163, batch2-164, batch2-165, batch2-166, batch2-167, batch2-168, batch2-169, batch2-170, batch2-171, batch2-172
- batch2-174, batch2-175, batch2-176, batch2-177, batch2-178, batch2-179, batch2-180, batch2-181, batch2-182, batch2-183, batch2-184, batch2-185
- batch2-186, batch2-187, batch2-188, batch2-189, batch2-194, batch2-195, batch2-196, batch2-197, batch2-199, batch2-203, batch2-204, batch2-205
- batch2-206, batch2-207, batch2-208, batch2-209, batch2-210, batch2-211, batch2-230, batch2-231, batch2-232, batch2-234, batch2-235, batch2-236
- batch2-237, batch2-240, batch2-241, batch2-242, batch2-243, batch2-244, batch2-245, batch2-246, batch2-247, batch2-249, batch2-250, batch2-251
- batch2-252, batch2-253, batch2-254, batch2-255, batch2-256, batch2-257, batch2-258, batch2-259, batch2-260, batch2-261, batch2-262, batch2-263
- batch2-264, batch2-265, batch2-266, batch2-267, batch2-268, batch2-270, batch2-271, batch2-272, batch2-273, batch2-274, batch2-275, batch2-276
- batch2-277, batch2-278, batch2-279, batch2-280, batch2-281, batch2-282, batch2-283, batch2-284, batch2-285, batch2-286, batch2-287, batch2-288
- batch2-289, batch2-290, batch2-292, batch2-293, batch2-294, batch2-295, batch2-296, batch2-297, batch2-298, batch2-299, batch2-300, batch2-301
- batch2-302, batch2-303, batch2-304, batch2-305, batch2-306, batch2-307, batch2-308, batch2-309, batch2-310, batch2-311, batch2-312, batch2-314
- batch2-315, batch2-316, batch2-317, batch2-318, batch2-319, batch2-320, batch2-321, batch2-322, batch2-323, batch2-324, batch2-325, batch2-328
- batch2-329, batch2-330, batch2-331, batch2-332, batch2-333, batch2-334, batch2-335, batch2-336, batch2-337, batch2-338, batch2-339, batch2-340
- batch2-341, batch2-342, batch2-343, batch2-344, batch2-345, batch2-346, batch2-347, batch2-348, batch2-349, batch2-350, batch2-351, batch2-352
- batch2-353, batch2-354, batch2-355, batch2-358, batch2-359, batch2-360, batch2-361, batch2-362, batch2-363, batch2-364, batch2-365, batch2-366
- batch2-367, batch2-368, batch2-369, batch2-370, batch2-371, batch2-373, batch2-374, batch2-375, batch2-376, batch2-377, batch2-378, batch2-379
- batch2-380, batch2-381, batch2-382, batch2-383, batch2-384, batch2-385, batch2-386, batch2-387, cr-006, cr-010, poster-014, poster-015
- poster-017, poster-019, poster-020, poster-021, poster-022, poster-023, poster-024, poster-025, poster-026, shoes-n001, shoes-n002, shoes-n003
- shoes-n004, shoes-n005, shoes-n006, shoes-n007, shoes-n008, shoes-n009, shoes-n010, shoes-n011, shoes-n012, shoes-n013, shoes-n016, shoes-n017
- shoes-n018, shoes-n019, shoes-n020, shoes-n021, shoes-n022, shoes-n023, shoes-n026, shoes-n027, shoes-n029, shoes-n030, shoes-n031, shoes-n032
- shoes-n033, shoes-n034, shoes-n035, shoes-n036, shoes-n039, shoes-n040, shoes-n041, shoes-n042, shoes-n043, shoes-n044, shoes-n045, shoes-n046
- shoes-n048, shoes-n049, shoes-n050, shoes-n051, shoes-n052, shoes-n053, shoes-n054, shoes-n056, shoes-n057, shoes-n058, shoes-n059, shoes-n060
- shoes-n061, today-074, today-075, today-076, today-077, today-078, today-079, today-080, today-081, today-082, today-083, today-084
- today-085, today-086, today-087, today-088, today-089, today-090, today-091, today-092, today-093, today-094, today-095, today-096
- today-097, today-098, today-099, today-100, today-102, today-105, today-106, today-107, today-108, today-109, today-110, today-111
- today-112, today-113, today-114, today-115, today-116, today-117, today-118, today-119, today-120, today-122, today-124, today-125
- today-126, today-127, today-128, today-129, today-130, today-131, today-132, today-133, today-134, today-135, today-136, today-137
- today-138, today-139, today-140, today-142, today-143, today-144, today-145, today-146, today-147, today-148, today-149, today-150
- today-152, today-225, today-226, today-227, today-228, today-229, today-230, today-231, today-232, today-233, today-234, today-235
- today-236, today-237, today-238, today-239, today-240, today-241, today-242, today-243, today-244, today-245, today-246, today-247
- today-248, today-249, today-250, today-251, today-252, today-253, today-254, today-255, today-256, today-257, today-258, today-259
- today-260, today-261, today-262, today-264, today-265, today-266, today-267, today-268, today-269, today-270, today-271, today-272
- today-273, today-311, today-312, today-313, today-314, today-315, today-316, today-317, today-319, today-320, today-322, today-323
- today-324, today-325, today-326, today-329, today-330, today-331, today-332, today-333, today-334, today-335, today-336, today-337
- today-363, today-365, today-366, today-367, today-368, today-370, today-371, today-372, today-388, today-389, today-390, today-391
- today-392, today-393, today-394, today-395, today-396, today-397, today-398, today-399, today-400, today-401, today-402, today-403
- today-404, today-405, today-406, today-407, today-408, today-409, today-410, today-411, today-412, today-413, today-414, today-415
- today-416, today-417, today-418, today-419, today-420, today-421, today-422, today-423, today-424, today-425, today-426, today-455
- today-456, today-457, today-458, today-459, today-460, today-461, today-462, today-463, today-464, today-465, today-466, today-467
- today-468, today-469, today-486, today-495, today-496, today-497, today-498, today-499, toys-001, toys-002, toys-003, toys-004
- toys-005, toys-006, toys-007, toys-008, toys-009, toys-010, toys-011, toys-012, toys-013, toys-014, toys-015, toys-016
- toys-017, toys-018, toys-019, toys-020, toys-021, toys-022, toys-023, toys-025, toys-027, toys-028, toys-029, toys-030
- toys-031, toys-032, toys-033, toys-034, toys-035, toys-036, toys-037, toys-038, toys-039, toys-040, toys-041, toys-043
- toys-045, toys-046, toys-047, toys-048, toys-049, toys-050, toys-051, toys-052, toys-053, toys-054, toys-055, toys-056
- toys-057, toys-058, toys-059, toys-060, toys-061, toys-062, toys-063, toys-064, toys-065, toys-066, toys-067, toys-068
- toys-069, toys-070, toys-072, toys-073, toys-074, toys-075, toys-076, toys-077, toys-078, toys-079, toys-080, toys-081
- toys-082, toys-083, toys-084, toys-085, toys-086, toys-087, toys-088, toys-089, toys-090, toys-091, toys-093, toys-094
- toys-095, toys-096, toys-097, toys-098, toys-099, toys-100, toys-101, toys-102, toys-104, toys-105, toys-106, toys-107
- toys-108, toys-110, toys-111, toys-112
