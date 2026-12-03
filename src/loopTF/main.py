from manimlib import *
from raenimgl import *
from random import seed

seed(41)
np.random.seed(41)


class ApplyWaveR(Homotopy):
    def __init__(self, mobject, direction=UP, amplitude=0.2, **kwargs):
        left_x, right_x = mobject.get_left()[0], mobject.get_right()[0]
        vect = amplitude * direction

        def homotopy(x, y, z, t):
            alpha = (right_x - x) / (right_x - left_x)
            nudge = there_and_back(t ** np.exp(2.0 * (alpha - 0.5)))
            return np.array([x, y, z]) + nudge * vect

        super().__init__(homotopy, mobject, **kwargs)

class intro(InteractiveScene, Scene2D):
    def construct(self):

        ## intro
        # inkling-2-mini: 24 layers = 4 blocks x 6 layers, middle blocks loop (x3)
        layer_groups = VGroup(
            *[
                VGroup(
                    *[
                        Rectangle(width=0.18, height=2.7).set_fill(GREY_B, 1).set_stroke(GREY_B, 1)
                        for _ in range(6)
                    ]
                ).arrange(RIGHT, buff=0.15)
                for _ in range(4)
            ]
        ).arrange(RIGHT, buff=1)
        layer_groups.set_z_index(1).set_opacity(0.5)
        layer_groups[0].set_opacity(0.2)
        layer_groups[-1].set_opacity(0.2)

        blocks = VGroup(
            *[
                SurroundingRectangle(lg, buff=0.15).set_fill(BLUE_E, 1).set_stroke(BLUE_C, 2)
                for lg in layer_groups
            ]
        ).set_z_index(2).set_opacity(0.5)
        blocks[0].set_opacity(0.2)
        blocks[-1].set_opacity(0.2)

        # lines: before blocks[0] to after blocks[-1] -> 4 + 1 lines
        lines = VGroup(
            Line(blocks[0].get_left() + LEFT * 0.5, blocks[0].get_left()).set_color(GREY_D),
            *[
                Line(blocks[i].get_right(), blocks[i+1].get_left()).set_color(GREY_D)
                for i in range(len(blocks)-1)
            ],
            Line(blocks[-1].get_right(), blocks[-1].get_right() + RIGHT * 0.5).set_color(GREY_D)
        )
        loop_line1 = BrokenLine(
            lines[2].get_center() + LEFT*0.1,
            lines[2].get_center() + LEFT*0.1 + DOWN * 2,
            lines[1].get_center() + DOWN * 2,
            lines[1].get_center(),
        )
        loop_line2 = BrokenLine(
            lines[3].get_center(),
            lines[3].get_center() + DOWN * 2,
            lines[2].get_center() + RIGHT*0.1 + DOWN * 2,
            lines[2].get_center() + RIGHT*0.1,
        ).set_color(GREY_D)
        self.cf.reorient(-32, 68, 0, (-1.01, 0.42, -0.50), 5.92)
        self.add(layer_groups, blocks, lines, loop_line1, loop_line2)

        self.embed()
        ## forward: block 0 -> block 1 (loop x3) -> block 2 -> block 3
        def run_block(i, run_time=0.35):
            self.play(
                LaggedStart(
                    *[l.animate(rate_func=there_and_back).set_fill(YELLOW, opacity=1) for l in layer_groups[i]],
                    lag_ratio=0.3,
                ),
                run_time=run_time,
            )

        num_loops = 5
        for _ in range(num_loops):
            run_block(1)
            self.play(
                ApplyWaveR(loop_line1, direction=OUT), run_time=0.35
            )
        self.wait(1)
