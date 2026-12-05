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
        # inkling-2-mini: 24 layers = 4 blocks x 6 layers, middle two blocks (layers 6~17) loop together (x3)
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
        # one loop over blocks 1, 2
        loop_line = BrokenLine(
            lines[3].get_center(),
            lines[3].get_center() + DOWN * 2,
            lines[1].get_center() + DOWN * 2,
            lines[1].get_center(),
        ).set_color(GREY_D)
        self.cf.reorient(-32, 68, 0, (-1.01, 0.42, -0.50), 5.92)
        self.add(layer_groups, blocks, lines, loop_line)

        self.embed()
        ## forward: block 0 -> [block 1 -> block 2] (loop) -> block 3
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
            run_block(2)
            self.play(
                ApplyWaveR(loop_line, direction=OUT), run_time=0.35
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

class LoopTF(InteractiveScene, Scene2D):
    def construct(self):
        self.cf.shift(DOWN*0.5)
        ## start of the loopTF scene
        # same setting as intro: 24 layers = 4 blocks x 6 layers, middle blocks loop
        layer_groups = VGroup(
            *[
                VGroup(
                    *[
                        Rectangle(width=0.18, height=2.7).set_fill(GREY_B, 1).set_stroke(GREY_B, 1)
                        for _ in range(6)
                    ]
                ).arrange(RIGHT, buff=0.22)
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

        lines = VGroup(
            Line(blocks[0].get_left() + LEFT * 0.5, blocks[0].get_left()).set_color(GREY_D),
            *[
                Line(blocks[i].get_right(), blocks[i+1].get_left()).set_color(GREY_D)
                for i in range(len(blocks)-1)
            ],
            Line(blocks[-1].get_right(), blocks[-1].get_right() + RIGHT * 0.5).set_color(GREY_D)
        )
        # one loop over blocks 1, 2 (layers 6~17)
        loop_line = BrokenLine(
            lines[3].get_center(),
            lines[3].get_center() + DOWN * 2,
            lines[1].get_center() + DOWN * 2,
            lines[1].get_center(),
        ).set_color(GREY_D)

        # layer idx: [i] above each layer, "Layer:" at far left
        layers = VGroup(*[l for lg in layer_groups for l in lg])
        label_y = blocks.get_top()[1] + 0.2
        layer_labels = VGroup(
            *[
                Text(f"[{i}]", font_size=18).set_color(GREY_B).move_to([l.get_x(), label_y, 0], aligned_edge=DOWN)
                for i, l in enumerate(layers)
            ]
        )
        layer_title = Text("Layer:", font_size=20).set_color(GREY_B).next_to(layer_labels[0], LEFT, buff=0.3).align_to(layer_labels[0], DOWN)

        self.addw(layer_groups, blocks, lines, loop_line, layer_labels, layer_title, wait=2.5)

        ## indicate blocks
        for i in [0, 1, 2, 1, 2, 1, 2, 3]:
            self.play(Indicate(blocks[i], scale_factor=1.05), run_time=0.6)

        ## zoom out and logical stacks;
        # logically linked stack: 0 - [1, 2] x3 - 3
        order = [0, 1, 2, 1, 2, 1, 2, 3]
        chunks = VGroup(*[VGroup(layer_groups[i].copy(), blocks[i].copy()) for i in order]).arrange(RIGHT, buff=0.7)
        l_lines = VGroup(
            Line(chunks[0].get_left() + LEFT * 0.5, chunks[0].get_left()),
            *[Line(chunks[k].get_right(), chunks[k+1].get_left()) for k in range(len(chunks)-1)],
            Line(chunks[-1].get_right(), chunks[-1].get_right() + RIGHT * 0.5),
        ).set_color(GREY_D)
        logical = VGroup(chunks, l_lines).scale(0.8).move_to(UP * 5.2)

        # block 1 -> ORANGE, block 2 -> GREEN
        chunk_colors = {0: GREY_B, 1: ORANGE, 2: GREEN, 3: GREY_B}

        # logical depth: 6, 12, ..., 48 above each chunk
        chunk_labels = VGroup(
            *[
                Text(f"{6 * (k + 1)}", font_size=28).set_color(chunk_colors[i]).next_to(c, UP, buff=0.2)
                for k, (c, i) in enumerate(zip(chunks, order))
            ]
        )

        # each logical chunk -> its original block
        dashes = VGroup(
            *[
                DashedLine(c.get_bottom(), [blocks[i].get_x(), layer_labels.get_top()[1] + 0.15, 0], dash_length=0.15).set_color(GREY_C if i in (0, 3) else chunk_colors[i])
                for c, i in zip(chunks, order)
            ]
        )

        chunk_groups = [VGroup(l_lines[k], chunks[k], chunk_labels[k]) for k in range(len(chunks))]
        chunk_groups[-1].add(l_lines[-1])
        self.playw(
            self.cf.animate.reorient(0, 0, 0, (-0.11, 1.28, 0.00), 13.59),
            LaggedStart(*[AnimationGroup(FadeIn(g), Create(d)) for g, d in zip(chunk_groups, dashes)], lag_ratio=0.15),
            run_time=1.5
        )

        # one loop pass = chunks k, k+1 (block 1, block 2)
        def flash_pass(k, wait=1):
            self.playw(
                LaggedStart(*[c.animate(rate_func=there_and_back).set_color(chunk_colors[i]) for c, i in zip(chunks[k:k+2], order[k:k+2])], lag_ratio=0.5),
                wait=wait,
            )

        # old timing: [12 18 24] 2s + wait 1, [30 36 42] 2s + wait 6 = 11s -> each pass 1.5s, same 11s
        ## 12 18
        flash_pass(1, wait=0.25)

        ## 24 30
        flash_pass(3, wait=0.25)

        ## 36 42
        flash_pass(5, wait=6)

        self.embed()
        ## 6(0), 12(1), 18(2), 24(1), 30(2), 36(1), 42(2), 48(3)
        # top: logical chunks in order, bottom: original block (loops repeat), layer-by-layer aligned
        run_colors = {0: YELLOW, 1: ORANGE, 2: GREEN, 3: YELLOW}
        # highlight copies above blocks (z=3) so block fill doesn't dim the colour
        def get_hl(ls, color):
            return VGroup(*[l.copy().set_fill(color, 0).set_stroke(color, 0) for l in ls]).set_z_index(3)

        for c, i in zip(chunks, order):
            hl_top, hl_bot = get_hl(c[0], run_colors[i]), get_hl(layer_groups[i], run_colors[i])
            self.play(
                LaggedStart(
                    *[
                        AnimationGroup(
                            top.animate(rate_func=there_and_back).set_fill(opacity=1).set_stroke(opacity=1),
                            bot.animate(rate_func=there_and_back).set_fill(opacity=1).set_stroke(opacity=1),
                        )
                        for top, bot in zip(hl_top, hl_bot)
                    ],
                    lag_ratio=0.7,
                ),
                run_time=0.9,
            )
            self.remove(hl_top, hl_bot)
        self.wait()

class LoopGoods(InteractiveScene, Scene2D):
    def construct(self):

        ## setting
        # model = (layer_groups, blocks, lines), n blocks x 6 layers
        def get_model(n):
            lgs = VGroup(
                *[
                    VGroup(
                        *[Rectangle(width=0.07, height=1.2).set_fill(GREY_B, 1).set_stroke(GREY_B, 1) for _ in range(6)]
                    ).arrange(RIGHT, buff=0.08)
                    for _ in range(n)
                ]
            ).arrange(RIGHT, buff=0.94)
            bs = VGroup(*[SurroundingRectangle(lg, buff=0.07).set_fill(BLUE_E, 1).set_stroke(BLUE_C, 2) for lg in lgs])
            ls = VGroup(
                Line(bs[0].get_left() + LEFT * 0.4, bs[0].get_left()),
                *[Line(bs[i].get_right(), bs[i+1].get_left()) for i in range(n-1)],
                Line(bs[-1].get_right(), bs[-1].get_right() + RIGHT * 0.4),
            ).set_color(GREY_D)
            lgs.set_z_index(1).set_opacity(0.5)
            bs.set_z_index(2).set_opacity(0.5)
            return VGroup(lgs, bs, ls)

        def get_loop(b):
            r, l = b.get_right()[0] + 0.12, b.get_left()[0] - 0.12
            y = b.get_bottom()[1] - 0.3
            return BrokenLine([r, b.get_y(), 0], [r, y, 0], [l, y, 0], [l, b.get_y(), 0]).set_color(GREY_D)

        def get_gpu(bs):
            l, r = bs.get_left()[0] - 0.2, bs.get_right()[0] + 0.2
            t, b = bs.get_top()[1] + 0.2, bs.get_bottom()[1] - 0.5
            box = Rectangle(width=r - l, height=t - b).move_to([(l + r) / 2, (t + b) / 2, 0]).set_stroke(GREY_C, 1.5)
            txt = Text("GPU", font_size=16).set_color(GREY_B).next_to(box, UP, buff=0.06).align_to(box, LEFT)
            return VGroup(box, txt)

        def get_server(gpus):
            box = SurroundingRectangle(gpus, buff=0.12).set_stroke(GREY_C, 1.5)
            txt = Text("Server", font_size=16).set_color(GREY_B).next_to(box, UP, buff=0.06).align_to(box, LEFT)
            return VGroup(box, txt)

        # highlight copies above blocks (z=3), same as LoopTF
        def get_hl(ls, color):
            return VGroup(*[l.copy().set_fill(color, 0).set_stroke(color, 0) for l in ls]).set_z_index(3)

        def hl_anim(h):
            return h.animate(rate_func=there_and_back).set_fill(opacity=1).set_stroke(opacity=1)

        run_colors = {0: YELLOW, 1: ORANGE, 2: GREEN, 3: YELLOW}
        def run_block(i, run_time):
            hl = get_hl(loop_tf[0][i], run_colors[i])
            self.play(LaggedStart(*[hl_anim(h) for h in hl], lag_ratio=0.3), run_time=run_time)
            self.remove(hl)

        # standard model (top): 8 blocks = 48 layers
        big = get_model(8).move_to(UP * 2.3)
        gpus = VGroup(*[get_gpu(VGroup(*big[1][k:k+2])) for k in range(0, 8, 2)])
        servers = VGroup(get_server(gpus[:2]), get_server(gpus[2:]))

        # loopTF (bottom): 4 blocks = 24 layers, blocks 1, 2 loop together
        loop_tf = get_model(4).align_to(big, LEFT).set_y(-1.2)
        loop_tf[0][0].set_opacity(0.2)
        loop_tf[0][-1].set_opacity(0.2)
        loop_tf[1][0].set_opacity(0.2)
        loop_tf[1][-1].set_opacity(0.2)
        loops = VGroup(get_loop(VGroup(*loop_tf[1][1:3])))
        loop_all = VGroup(loop_tf, loops)
        # loop unit (blocks 1, 2) inside one GPU
        loop_gpus = VGroup(get_gpu(VGroup(loop_tf[1][0])), get_gpu(VGroup(*loop_tf[1][1:3])), get_gpu(VGroup(loop_tf[1][3])))
        loop_server = get_server(loop_gpus)

        self.cf.move_to(loop_all).set_height(4.5)
        self.addw(loop_all, wait=12.26)

        ## standard model: 4 blocks
        self.play(FadeOut(loop_all), run_time=0.5)
        self.cf.move_to(ORIGIN).set_height(9)
        big_parts = [VGroup(big[2][k], big[0][k], big[1][k]) for k in range(8)]
        big_parts[-1].add(big[2][-1])
        self.playw(LaggedStart(*[FadeIn(p) for p in big_parts[:4]], lag_ratio=0.3), run_time=1.2, wait=1.24)

        ## model grows: 8 blocks (48 layers)
        self.playw(LaggedStart(*[FadeIn(p) for p in big_parts[4:]], lag_ratio=0.3), run_time=1.4, wait=0.9)

        ## one GPU can't hold it
        self.playw(FadeIn(gpus[0]), run_time=0.6, wait=1.12)

        ## split over 4 GPUs
        self.playw(LaggedStart(*[FadeIn(g) for g in gpus[1:]], lag_ratio=0.3), run_time=1.0, wait=2.46)

        ## server 1
        self.playw(FadeIn(servers[0]), run_time=0.6, wait=1.3)

        ## server 2: model spans 2 servers
        self.playw(FadeIn(servers[1]), run_time=0.6, wait=3.48)

        ## forward pass through all 48 layers
        hl = get_hl([l for lg in big[0] for l in lg], YELLOW)
        self.play(LaggedStart(*[hl_anim(h) for h in hl], lag_ratio=0.3), run_time=3.3)
        self.remove(hl)
        self.wait(2.64)

        ## communication cost: GPU links, server link -> RED
        gpu_w, server_w = 6, 9
        self.playw(big[2][2].animate.set_stroke(RED, gpu_w), big[2][6].animate.set_stroke(RED, gpu_w), run_time=0.5, wait=0.68)
        self.playw(big[2][4].animate.set_stroke(RED, server_w), run_time=0.5, wait=5.56)

        ## loopTF below
        self.playw(FadeIn(loop_all), run_time=0.8, wait=1.54)

        ## same depth, aligned run: 8 blocks vs 0,1,2,1,2,1,2,3
        order = [0, 1, 2, 1, 2, 1, 2, 3]
        for k, i in enumerate(order):
            hl_top, hl_bot = get_hl(big[0][k], YELLOW), get_hl(loop_tf[0][i], YELLOW)
            self.play(
                LaggedStart(*[AnimationGroup(hl_anim(t), hl_anim(b)) for t, b in zip(hl_top, hl_bot)], lag_ratio=0.3),
                run_time=0.4,
            )
            self.remove(hl_top, hl_bot)
        self.wait(4.52)

        ## loopTF: 3 GPUs (loop unit in one), 1 server
        self.playw(LaggedStart(*[FadeIn(g) for g in loop_gpus], lag_ratio=0.3), run_time=0.8, wait=0.26)
        self.playw(FadeIn(loop_server), run_time=0.6, wait=0.82)

        ## the loop runs inside one GPU: [1, 2] x2
        for _ in range(2):
            run_block(1, 0.5)
            run_block(2, 0.5)
        self.wait(2.26)

        ## loopTF communication: 2 GPU links, no server link, none inside the loop
        line_w = loop_tf[2][1].get_stroke_width()
        self.playw(*[loop_tf[2][k].animate.set_stroke(RED, gpu_w) for k in (1, 3)], run_time=0.5, wait=2.04)

        ## part 2: loopTF to center + effective depth
        # effective layers: 6 + 6k + 6k + 6
        def get_depth(k, m):
            return Text(f"{12 + 12 * k} layers", font_size=24).set_color(GREY_B).next_to(m, RIGHT, buff=0.3)

        depth = get_depth(3, loop_tf)
        shift = np.array([-(depth.get_width() + 0.3) / 2, 0.2, 0]) - loop_tf.get_center()
        depth.shift(shift)
        depth_title = Text("Effective depth", font_size=24).set_color(GREY_C).next_to(depth, UP, buff=0.12).align_to(depth, LEFT)
        loop_all.generate_target()
        for k in (1, 3):
            loop_all.target[0][2][k].set_stroke(GREY_D, line_w)
        loop_all.target.shift(shift)
        self.playw(
            FadeOut(VGroup(big, gpus, servers, loop_gpus, loop_server)),
            MoveToTarget(loop_all),
            run_time=1.0,
            wait=2.32,
        )
        self.playw(FadeIn(VGroup(depth_title, depth)), run_time=0.6, wait=4.96)

        ## no loop: 0,1,2,3 -> 24 layers
        self.play(loops.animate.set_stroke(opacity=0.15), run_time=0.3)
        for i in [0, 1, 2, 3]:
            run_block(i, 0.3)
        new_depth = get_depth(1, loop_tf)
        self.playw(FadeTransform(depth, new_depth), run_time=0.6, wait=0.4)
        depth = new_depth

        ## loop: 0,1,2,1,2,1,2,3 -> 48 layers
        self.play(loops.animate.set_stroke(opacity=1), run_time=0.3)
        for i in order:
            run_block(i, 0.2)
        new_depth = get_depth(3, loop_tf)
        self.playw(FadeTransform(depth, new_depth), run_time=0.6, wait=0.66)
        depth = new_depth

        ## loop count xk: x2, x3
        def get_counts(k):
            return VGroup(*[Text(f"×{k}", font_size=18).set_color(GREY_B).next_to(l, DOWN, buff=0.08) for l in loops])

        # FadeTransform replaces the mobject -> pass the current ones, get the new (counts, depth)
        def set_loops(counts, depth, k, wait):
            new_counts, new_depth = get_counts(k), get_depth(k, loop_tf)
            self.playw(FadeTransform(counts, new_counts), FadeTransform(depth, new_depth), run_time=0.5, wait=wait)
            return new_counts, new_depth

        counts = get_counts(3)
        self.wait(0.36)
        self.playw(FadeIn(counts), run_time=0.5, wait=0.72)
        counts, depth = set_loops(counts, depth, 2, 0.32)
        counts, depth = set_loops(counts, depth, 3, 0.42)

        ## separate models: 24, 36, 48 layers
        # 24, 36, 48 layers = loop x1, x2, x3
        models = VGroup(
            *[VGroup(m := get_model(n), get_depth(k, m)) for k, n in zip((1, 2, 3), (4, 6, 8))]
        ).arrange(DOWN, buff=0.6, aligned_edge=LEFT).scale(0.92).move_to(ORIGIN)
        loop_set = VGroup(loop_all, counts, depth_title, depth)
        self.playw(FadeOut(loop_set), run_time=0.4, wait=0.14)
        self.playw(LaggedStart(*[FadeIn(m) for m in models], lag_ratio=0.3), run_time=1.2, wait=3.26)
        self.playw(FadeOut(models), run_time=0.5, wait=0.85)

        self.embed()
        ## one loopTF, adjust per task: x1, x2, x3
        self.playw(FadeIn(loop_set), run_time=0.6, wait=1.25)
        counts, depth = set_loops(counts, depth, 1, 0.66)
        counts, depth = set_loops(counts, depth, 2, 0.68)
        counts, depth = set_loops(counts, depth, 3, 5.5)

class LoopBad(InteractiveScene, Scene2D):
    def construct(self):
        ## setting
        # model = (layer_groups, blocks, lines), same look as LoopGoods
        def get_model(n):
            lgs = VGroup(
                *[
                    VGroup(
                        *[Rectangle(width=0.07, height=1.2).set_fill(GREY_B, 1).set_stroke(GREY_B, 1) for _ in range(6)]
                    ).arrange(RIGHT, buff=0.08)
                    for _ in range(n)
                ]
            ).arrange(RIGHT, buff=0.94)
            bs = VGroup(*[SurroundingRectangle(lg, buff=0.07).set_fill(BLUE_E, 1).set_stroke(BLUE_C, 2) for lg in lgs])
            ls = VGroup(
                Line(bs[0].get_left() + LEFT * 0.4, bs[0].get_left()),
                *[Line(bs[i].get_right(), bs[i+1].get_left()) for i in range(n-1)],
                Line(bs[-1].get_right(), bs[-1].get_right() + RIGHT * 0.4),
            ).set_color(GREY_D)
            lgs.set_z_index(1).set_opacity(0.5)
            bs.set_z_index(2).set_opacity(0.5)
            return VGroup(lgs, bs, ls)

        def get_loop(b):
            r, l = b.get_right()[0] + 0.12, b.get_left()[0] - 0.12
            y = b.get_bottom()[1] - 0.3
            return BrokenLine([r, b.get_y(), 0], [r, y, 0], [l, y, 0], [l, b.get_y(), 0]).set_color(GREY_D)

        def get_hl(ls, color):
            return VGroup(*[l.copy().set_fill(color, 0).set_stroke(color, 0) for l in ls]).set_z_index(3)

        def hl_anim(h):
            return h.animate(rate_func=there_and_back).set_fill(opacity=1).set_stroke(opacity=1)

        def run(layers, color, run_time):
            hl = get_hl(layers, color)
            self.play(LaggedStart(*[hl_anim(h) for h in hl], lag_ratio=0.3), run_time=run_time)
            self.remove(hl)

        loop_tf = get_model(4)
        loop_tf[0][0].set_opacity(0.2)
        loop_tf[0][-1].set_opacity(0.2)
        loop_tf[1][0].set_opacity(0.2)
        loop_tf[1][-1].set_opacity(0.2)
        layers, blocks, lines = loop_tf
        loop = get_loop(VGroup(blocks[1], blocks[2]))  # loop unit: blocks 1, 2 (layers 6~17)
        loop_all = VGroup(loop_tf, loop)

        full_center = loop_all.get_center()
        self.cf.move_to(full_center).set_height(4.5)
        self.addw(loop_all, wait=16.58)

        ## loop unit feeding its output back
        self.playw(self.cf.animate.move_to(VGroup(blocks[1], blocks[2], loop)).set_height(3.2), run_time=1.0, wait=0.84)
        run(VGroup(*layers[1], *layers[2]), ORANGE, 0.5)
        self.playw(loop.animate(rate_func=there_and_back).set_color(ORANGE), run_time=0.5, wait=1.02)

        ## feedback -> unstable
        self.playw(loop.animate.set_color(RED), run_time=0.5, wait=5.84)

        ## loopTF has the same concern
        self.playw(self.cf.animate.move_to(full_center).set_height(4.5), run_time=1.0, wait=2.4)

        ## training loopTF as-is: unstable (external material)
        self.wait(4.96)

        ## two tricks to fix it
        self.playw(loop.animate.set_color(GREY_D), run_time=1.0, wait=4.9)

        ## unroll the loop unit: chain 0, [1 2], [1 2], [1 2] goes up, shared unit goes below the middle
        bw, h = blocks[0].get_width(), blocks[0].get_height()
        inner, gap = lines[2].get_length(), 1.8  # gap inside a unit / between units
        uw = 2 * bw + inner
        chain_y = 1.4
        left = -(bw + inner + 3 * uw + 2 * gap) / 2
        b0_pos = np.array([left + bw / 2, chain_y, 0])
        u_pos = [np.array([left + bw + inner + uw / 2 + k * (uw + gap), chain_y, 0]) for k in range(3)]
        shared_pos = np.array([u_pos[1][0], chain_y - h - 1.1, 0])

        # new lines: in, 0 -> unit, [loop input -> plus -> next unit], out
        half_b, half_u = RIGHT * bw / 2, RIGHT * uw / 2
        pluses = VGroup(
            *[
                VGroup(Circle(radius=0.18).set_stroke(GREY, 2).set_fill(BLACK, 1), Text("+", font_size=24).set_color(GREY))
                .move_to((u_pos[k] + u_pos[k + 1]) / 2)
                for k in (0, 1)
            ]
        ).set_z_index(1)
        in_line = Line(b0_pos - half_b + LEFT * 0.4, b0_pos - half_b)
        x_line = Line(b0_pos + half_b, u_pos[0] - half_u)
        loop_in = VGroup(*[Line(u_pos[k] + half_u, p.get_center()) for k, p in zip((0, 1), pluses)])
        post = VGroup(*[Line(p.get_center(), u_pos[k + 1] - half_u) for k, p in zip((0, 1), pluses)])
        out_line = Line(u_pos[2] + half_u, u_pos[2] + half_u + RIGHT * 0.4)
        VGroup(in_line, x_line, loop_in, post, out_line).set_color(GREY_D)

        # unit = (layers 1, block 1, layers 2, block 2, inner line)
        shared = VGroup(layers[1], blocks[1], layers[2], blocks[2], lines[2])
        units = VGroup(*[shared.copy() for _ in range(3)])
        # each unit wrapped in one box -> dashes from unit boxes' bottom to shared box's top
        shared_box = SurroundingRectangle(shared, buff=0.15).move_to(shared_pos).set_stroke(ORANGE, 1.5)
        unit_boxes = VGroup(*[shared_box.copy().move_to(t) for t in u_pos])
        dashes = VGroup(
            *[DashedLine(b.get_bottom(), shared_box.get_top(), dash_length=0.1) for b in unit_boxes]
        ).set_color(ORANGE)
        # shared unit + its copies: ORANGE boxes
        for m, t in [(shared, shared_pos), *zip(units, u_pos)]:
            m.generate_target()
            m.target.move_to(t)
            m.target[1].set_stroke(ORANGE)
            m.target[3].set_stroke(ORANGE)
        self.add(units)
        self.playw(
            LaggedStart(
                AnimationGroup(
                    FadeOut(VGroup(layers[3], blocks[3]), shift=RIGHT * 2),
                    FadeOut(loop),
                    VGroup(layers[0], blocks[0]).animate.move_to(b0_pos),
                    ReplacementTransform(lines[0], in_line),
                    ReplacementTransform(lines[1], x_line),
                    ReplacementTransform(lines[3], VGroup(loop_in, post)),
                    ReplacementTransform(lines[4], out_line),
                    MoveToTarget(shared),
                    *[MoveToTarget(u) for u in units],
                ),
                AnimationGroup(FadeIn(VGroup(shared_box, unit_boxes)), LaggedStart(*[ShowCreation(d) for d in dashes], lag_ratio=0.2)),
                lag_ratio=0.7,
            ),
            self.cf.animate.move_to(UP * 0.3).set_height(8.4),
            run_time=1.8,
            wait=2.14,
        )
        lines = VGroup(in_line, x_line, out_line)
        unit_layers = [VGroup(*u[0], *u[2]) for u in units]

        ## trick 1: input injection (skip-like)
        # input injection: h_{t+1} = f(h_t + x), x = block 0 output -> same x into every plus
        x_pt = interpolate(lines[1].get_start(), lines[1].get_end(), 2 / 3)
        skip_y = units.get_top()[1] + 0.35
        skips = VGroup(
            *[
                VGroup(
                    BrokenLine(x_pt, [x_pt[0], skip_y, 0], [p.get_x(), skip_y, 0]),
                    Line([p.get_x(), skip_y, 0], p.get_top()).add_tip(width=0.14, length=0.14),
                )
                for p in pluses
            ]
        ).set_color(GREY_C)
        self.playw(FadeIn(pluses), ShowCreation(skips), run_time=0.8, wait=4.04)

        ## like skip connection
        self.playw(skips.animate(rate_func=there_and_back).set_color(YELLOW), run_time=0.8, wait=10.26)

        ## trick 2: hide loop input at the start (weight x0)
        weights = VGroup(
            *[
                VGroup(Tex(r"\times", font_size=20), DecimalNumber(0, num_decimal_places=1, font_size=20))
                .arrange(RIGHT, buff=0.05)
                .set_color(GREY_B)
                .next_to(l, DOWN, buff=0.12)
                .set_x((b.get_right()[0] + p.get_left()[0]) / 2)  # between unit box and plus
                for l, b, p in zip(loop_in, unit_boxes, pluses)
            ]
        )
        self.playw(loop_in.animate.set_stroke(opacity=0.1), FadeIn(weights), run_time=0.5, wait=2.02)

        ## only previous layer output -> each iteration
        self.playw(
            VGroup(lines[1], skips).animate(rate_func=there_and_back).set_color(YELLOW), run_time=0.8, wait=1.18
        )
        for ul in unit_layers:
            run(ul, ORANGE, 0.4)
        self.wait(0.32)

        ## loop input revealed gradually: weight 0 -> 1
        w = ValueTracker(0)
        for wt in weights:
            wt[1].add_updater(lambda m: m.set_value(w.get_value()))
        loop_in.add_updater(lambda m: m.set_stroke(opacity=0.1 + 0.9 * w.get_value()))
        self.playw(w.animate.set_value(1), run_time=4.2, rate_func=linear, wait=4.24)
        for wt in weights:
            wt[1].clear_updaters()
        loop_in.clear_updaters()

        self.embed()
        ## both inputs: unit -> loop input -> unit
        for k, ul in enumerate(unit_layers):
            run(ul, ORANGE, 0.4)
            if k < 2:
                self.play(loop_in[k].animate(rate_func=there_and_back).set_color(ORANGE), run_time=0.3)
        self.wait(1.8)
