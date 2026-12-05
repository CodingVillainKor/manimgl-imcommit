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

class baseTransformer(InteractiveScene, Scene2D):
    def construct(self):
        
        ## llm is the layers of module: the module has a self attention and FFN
        def get_selfattn():
            box = Rectangle(width=4, height=1.5).set_fill(color=BLACK, opacity=0.5)
            text = Text("Self-Attention", font_size=24).set_color(ORANGE)
            return VGroup(box, text)
        def get_ffn():
            box = Rectangle(width=4, height=1.5).set_fill(color=BLACK, opacity=0.5)
            text = Text("FFN", font_size=24).set_color(GREEN)
            return VGroup(box, text)

        def get_module():
            self_attn = get_selfattn()
            plus_sa = VGroup((t:=Text("+", font_size=24).set_color(GREY)), Circle(radius=0.2).set_color(GREY))
            ffn = get_ffn()
            plus_ffn = VGroup((t:=Text("+", font_size=24).set_color(GREY)), Circle(radius=0.2).set_color(GREY))
            sf = VGroup(self_attn, plus_sa, ffn, plus_ffn).arrange(UP, buff=0.2)

            skip_x = self_attn.get_left()[0] - 0.5
            in_pt = self_attn.get_bottom() + DOWN * 0.8
            br1 = self_attn.get_bottom() + DOWN * 0.4
            br2 = (plus_sa.get_top() + ffn.get_bottom()) / 2
            main_lines = VGroup(
                Line(in_pt, self_attn.get_bottom()),
                Line(self_attn.get_top(), plus_sa.get_bottom()),
                Line(plus_sa.get_top(), ffn.get_bottom()),
                Line(ffn.get_top(), plus_ffn.get_bottom()),
                Line(plus_ffn.get_top(), plus_ffn.get_top() + UP * 0.6),
            )
            skip_lines = VGroup(
                BrokenLine(
                    br1,
                    [skip_x, br1[1], 0],
                    [skip_x, plus_sa.get_y(), 0],
                    plus_sa.get_left(),
                ),
                BrokenLine(
                    br2,
                    [skip_x, br2[1], 0],
                    [skip_x, plus_ffn.get_y(), 0],
                    plus_ffn.get_left(),
                ),
            )
            lines = VGroup(main_lines, skip_lines).set_color(GREY_D).set_z_index(-1)
            
            module_in = VGroup(sf, lines)
            module_box = Rectangle(width = 6, height=6.3)
            return VGroup(module_in, module_box)

        
        module = get_module()

        self.playw(FadeIn(module))

        ## self attn, ffn
        self_attn = module[0][0][0]
        ffn = module[0][0][2]
        self.play(Flash(self_attn[1].get_corner(UL)))
        self.playw(Flash(ffn[1].get_corner(UL)))

        ## layers
        self.cf.save_state()
        self.cf.generate_target().reorient(0, 69, 0, (0.57, 2.83, 4.79), 27.76)
        self.play(MoveToTarget(self.cf))

        ## stack: 36 modules in series
        h = module[1].get_height()
        modules = VGroup(module, *[module.copy().shift(UP * h * i) for i in range(1, 36)])
        self.playw(LaggedStart(*[FadeIn(m) for m in modules[1:]], lag_ratio=0.15), run_time=3)

        ## layer idx
        labels = VGroup(
            *[Text(f"layer [{i}]", font_size=80).set_color(GREY_B).next_to(m[1], LEFT, buff=0.6) for i, m in enumerate(modules)]
        )
        self.playw(FadeIn(labels), wait=2)

        ## compute 0 -> 35, one by one
        # sa -> ffn -> next layer sa -> ...
        boxes = [b for m in modules for b in (m[0][0][0][0], m[0][0][2][0])]
        self.playw(
            LaggedStart(*[b.animate(rate_func=there_and_back).set_color(PURE_BLUE) for b in boxes], lag_ratio=0.5),
            run_time=4,
        )

        ## self.cf move in
        self.playw(self.cf.animate.shift(UP*216), run_time=5, wait=8)

        ## more intelligent? -> more layers (~48)
        more = VGroup(*[module.copy().shift(UP * h * i) for i in range(36, 49)])
        more_labels = VGroup(
            *[Text(f"layer [{i}]", font_size=80).set_color(GREY_B).next_to(m[1], LEFT, buff=0.6) for i, m in enumerate(more, 36)]
        )
        self.playw(
            LaggedStart(*[FadeIn(VGroup(m, l)) for m, l in zip(more, more_labels)], lag_ratio=0.15),
            run_time=2,
        )

        ## more steps: 33, 34, 35 -> 36~
        def compute(ms, run_time):
            bs = [b for m in ms for b in (m[0][0][0][0], m[0][0][2][0])]
            self.play(
                LaggedStart(*[b.animate(rate_func=there_and_back).set_color(PURE_BLUE) for b in bs], lag_ratio=0.5),
                run_time=run_time,
            )

        compute(modules[33:], 1.5)
        compute(more, 4)
        self.wait(4)

        self.embed()
        ## model size goes up
        self.playw(*[VGroup(m[1], m[0][0][0][0], m[0][0][2][0]).animate.set_color(RED) for m in more], wait=3)

        