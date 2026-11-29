from manimlib import *
from raenimgl import *
from random import seed
from PIL import Image

seed(41)
np.random.seed(41)


def patchify(path, size=60, p=20, width=2):
    # center-crop to square, resize to size x size, split into (size/p)^2 patches
    n = size // p
    arr = np.array(Image.open(path).convert("RGB"))
    h, w = arr.shape[:2]
    s = min(h, w)
    arr = arr[(h - s) // 2 : (h + s) // 2, (w - s) // 2 : (w + s) // 2]
    arr = np.array(Image.fromarray(arr).resize((size, size)))
    # (n, n, p, p, 3): patches[i, j] is the patch at row i, column j
    patches = arr.reshape(n, p, n, p, 3).swapaxes(1, 2)

    img = VGroup()
    for i in range(n):
        for j in range(n):
            patch = VGroup(
                *[
                    Pixel(width / size, fill_color=rgb_to_color(c / 255))
                    for c in patches[i, j].reshape(-1, 3)
                ]
            ).arrange_in_grid(p, p, buff=0)
            img.add(patch)
    img.arrange_in_grid(n, n, buff=0)

    # pixel (r, c) of arr, looked up through its patch
    def px(r, c):
        return img[(r // p) * n + c // p][(r % p) * p + c % p]

    return img, arr, px

class intro(InteractiveScene, Scene2D):
    def construct(self):
        
        ## intro
        tf_box = Rectangle(width=4.5, height=1.9).set_fill(BLACK, opacity=0.8)
        tf_text = Words("Vision Transformer", font_size=24, font=MONO_FONT).align(tf_box, UR, buff=0.1)
        tf_text.words[0].set_opacity(0)

        tf = VGroup(tf_box, tf_text).shift(LEFT*2.5)

        self.playw(FadeIn(tf))

        ## 1, 2 step: pretrain, downstream task
        step1 = Text("1. Pretrain", font_size=32).set_color(ORANGE)
        step2 = Text("2. Downstream Task", font_size=32).set_color(GREEN)
        steps = VGroup(step1, step2).arrange(DOWN, aligned_edge=LEFT, buff=0.75).next_to(tf, RIGHT, buff=1.5)
        self.playw(FadeIn(step1))
        self.playw(FadeIn(step2))

        ## rwiggle step2
        self.playw(RWiggle(step2, amp=0.2, speed=5, run_time=4))


        ## fade in vision by set opacity to 1
        self.play(tf_text.words[0].animate.set_opacity(1))
        self.playw(FlashUnder(tf_text.words[0]), wait=0.5)

        ## ol
        ol = self.overlay
        self.add(step1.set_z_index(ol.z_index+1))
        self.playw(FadeIn(ol, run_time=1), RWiggle(step1, amp=0.4, speed=2, run_time=4), wait=4)

        ## ntp
        ntp = Words("Next Token Prediction", font_size=24).set_color(ORANGE).next_to(step1, UP, aligned_edge=LEFT).set_z_index(ol.z_index+1)
        self.playw(FadeIn(ntp, shift=UP*0.3), wait=0.4)

        ## pop word-wise
        self.playwl(*[item.animate(rate_func=there_and_back).shift(UP*0.3) for item in ntp.words], lag_ratio=0.4)

        ## fadeout ol and ntp
        self.playw(FadeOut(ol, run_time=1), FadeOut(ntp, run_time=1), wait=0.5)


        ## ntp words
        input_words = Words("Einstein is a physicist ...", font_size=24).set_color(GREY_B)
        for iw in input_words.words:
            iw.rotate(PI/2)
        input_words.words.arrange(RIGHT, aligned_edge=UP).next_to(tf, DOWN)
        output_words = Words("Einstein is a physicist ...", font_size=24).set_color(GREY_B)
        for ow in output_words.words:
            ow.rotate(PI/2)
        output_words.words.arrange(RIGHT, aligned_edge=DOWN)
        output_words.words.next_to(tf_box, UP)
        visiont = tf_text.words[0]
        self.play(FadeIn(VGroup(input_words, output_words)), FadeOut(visiont))

        lines = VGroup()
        for iw, ow in zip(input_words.words[:-1], output_words.words[1:]):
            line = Line(iw.get_top(), ow.get_bottom(), stroke_width=2, buff=0.1)
            lines.add(line)
        self.playw(FadeIn(lines.set_z_index(-1)), wait=2.5)

        ## fadeout words and fadein img
        self.play(FadeOut(VGroup(input_words, output_words, lines), run_time=0.5), FadeIn(visiont, run_time=0.5))

        img = ImageMobject("ggilggil.png").scale(0.5).next_to(step1, UP)
        self.playw(FadeIn(img))

        ## 1d: input_words, output_words, lines
        self.playw(FadeIn(VGroup(input_words, output_words, lines)), FadeOut(visiont), wait=0.5)
        for iw, l, ow in zip(input_words.words[:-1], lines, output_words.words[1:]):
            self.play(Flash(iw.get_top(), line_length=0.15), Flash(ow.get_top(), line_length=0.15), l.animate(rate_func=there_and_back).set_color(YELLOW))
        self.wait(0.5)

        ## wiggle img
        self.playw(img.animate(rate_func=there_and_back).scale(1.2))

        ## arrows
        arr_h = Arrow(LEFT, RIGHT, thickness=2).scale(0.6).next_to(img, UP, aligned_edge=LEFT, buff=0.15).shift(RIGHT*0.1)
        arr_v = Arrow(UP, DOWN, thickness=2).scale(0.6).next_to(img, LEFT, aligned_edge=UP, buff=0.15).shift(DOWN*0.1)
        self.playw(FadeIn(arr_h), FadeIn(arr_v), wait=3)

class howMAE(InteractiveScene, Scene2D):
    def construct(self):


        ## cross line
        cross_line = DashedLine(UP * 6, DOWN * 6).set_color(GREY_D)
        self.add(cross_line)
        LO = LEFT * 7.11111111111111 / 2
        RO = RIGHT * 7.11111111111111 / 2

        ## left: MAE, right: BERT
        mae_title = Text("MAE", font_size=36).set_color(GREEN_B).move_to(LO).shift(UP*3)
        bert_title = Text("BERT", font_size=36).set_color(GREEN_B).move_to(RO).shift(UP*3).set_opacity(0.2)
        self.add(mae_title, bert_title)

        ## mae
        mae_box = Rectangle(width=5, height=1.6).move_to(LO).set_fill(BLACK, opacity=0.8)
        mae_text = Text("MAE", font_size=24).align(mae_box, UR, buff=0.1)
        mae = VGroup(mae_box, mae_text)
        patches, arr, px = patchify("ggilggil.png")
        patches.scale(0.6).arrange(RIGHT, buff=0.1).next_to(mae, DOWN)
        self.playw(FadeIn(mae.set_z_index(1)), FadeIn(patches, run_time=0.5))
        output = patches.copy().next_to(mae, UP)

        ## masked
        mask_idx = [1, 4, 6]
        masked = VGroup(
            *[
                DashedVMobject(SurroundingRectangle(patches[i], buff=0, color=GREY_C))
                for i in mask_idx
            ]
        )
        self.playw(*[FadeTransform(patches[i], masked[j]) for j, i in enumerate(mask_idx)], wait=3)
        j = 0
        patches = VGroup(*[patches[i] if i not in mask_idx else masked[(j:=j+1)-1] for i in range(len(patches))])

        ## output
        for i, o in enumerate(output):
            if i not in mask_idx:
                o.set_color(GREY_D)
        self.play(*[Transformr(patches.copy(), output)])

        ## arrows
        arrow_groups = VGroup()
        for mi in mask_idx:
            arrows = VGroup(
                *[Arrow(patches[i], output[mi], thickness=1, buff=0.05) for i in range(len(patches))]
            )
            arrow_groups.add(arrows)
        self.playw(*[FadeIn(arrows) for arrows in arrow_groups], wait=2)

        ## img
        self.cf.save_state()
        img = ImageMobject("ggilggil.png").scale(0.6).next_to(mae, LEFT, buff=1)
        self.playw(self.cf.animate.reorient(-90, 36, 90, (-5.75, -0.02, -0.24), 7.00), wait=0.5)
        arr_h = Arrow(LEFT, RIGHT, thickness=1.5, buff=0.05).scale(0.5).next_to(img, UP, aligned_edge=LEFT, buff=0.07).shift(RIGHT*0.05).set_color(RED)
        arr_v = Arrow(UP, DOWN, thickness=1.5, buff=0.05).scale(0.5).next_to(img, LEFT, aligned_edge=UP, buff=0.07).shift(DOWN*0.05).set_color(RED)
        self.play(FadeIn(img))
        self.playw(FadeIn(arr_h), FadeIn(arr_v), wait=3)

        ## restore camera and bert
        bert_box = Rectangle(width=5, height=1.6).move_to(RO).set_fill(BLACK, opacity=0.8)
        bert_text = Text("BERT", font_size=24).align(bert_box, UR, buff=0.1)
        bert = VGroup(bert_box, bert_text).set_z_index(1)

        bert_input = Words("Feynman is a excellent physicist that revolutionized quantum mechanics ...", font_size=22)
        for bi in bert_input.words:
            bi.rotate(PI/2)
        bert_input.words.arrange(RIGHT, aligned_edge=UP).next_to(bert, DOWN)
        self.playw(self.cf.animate.restore(), FadeOut(img), FadeIn(bert), bert_title.animate.set_opacity(1), FadeIn(bert_input))

        ## idx
        mask_idx_bert = [1, 4, 7]
        masked_bert = VGroup(
            *[
                DashedVMobject(SurroundingRectangle(bert_input.words[i], buff=0, color=GREY_C))
                for i in mask_idx_bert
            ]
        )
        self.play(*[FadeTransform(bert_input.words[i], masked_bert[j]) for j, i in enumerate(mask_idx_bert)])
        j = 0
        # bw = VGroup(*[bert_input.words[i] if i not in mask_idx_bert else masked_bert[(j:=j+1)-1] for i in range(len(bert_input.words))])
        bw = bert_input.copy()

        ## bert output
        bw_output = bw.copy().words.arrange(RIGHT, aligned_edge=DOWN).next_to(bert, UP)
        for i, bwo in enumerate(bw_output):
            if i not in mask_idx_bert:
                bwo.set_color(GREY_D)
        self.play(FadeIn(bw_output), run_time=0.5)

        ## bert arrow_groups
        arrow_groups_bert = VGroup()
        for mi in mask_idx_bert:
            arrows = VGroup(
                *[Arrow(bert_input.words[i], bw_output[mi], thickness=1, buff=0.05) for i in range(len(bert_input.words))]
            )
            arrow_groups_bert.add(arrows)
        self.playw(*[FadeIn(arrows) for arrows in arrow_groups_bert], wait=5)

class howDownStream(InteractiveScene, Scene2D):
    def construct(self):

        ## start: MAE | BERT (end state of howMAE)
        LO = LEFT * 7.11111111111111 / 2
        RO = RIGHT * 7.11111111111111 / 2
        cross_line = DashedLine(UP * 6, DOWN * 6).set_color(GREY_D)
        mae_title = Text("MAE", font_size=36).set_color(GREEN_B).move_to(LO).shift(UP*3)
        bert_title = Text("BERT", font_size=36).set_color(GREEN_B).move_to(RO).shift(UP*3)

        # mae
        mae_box = Rectangle(width=6, height=1.6).move_to(LO).set_fill(BLACK, opacity=0.8)
        mae_text = Text("MAE", font_size=24).align(mae_box, UR, buff=0.1)
        mae = VGroup(mae_box, mae_text).set_z_index(1)
        patches, arr, px = patchify("ggilggil.png")
        patches.scale(0.6).arrange(RIGHT, buff=0.1).next_to(mae, DOWN)
        output = patches.copy().next_to(mae, UP)
        mask_idx = [1, 4, 6]
        for i, o in enumerate(output):
            if i not in mask_idx:
                o.set_color(GREY_D)
        masked = VGroup(
            *[
                DashedVMobject(SurroundingRectangle(patches[i], buff=0, color=GREY_C))
                for i in mask_idx
            ]
        )
        j = 0
        patches = VGroup(*[patches[i] if i not in mask_idx else masked[(j:=j+1)-1] for i in range(len(patches))])
        arrow_groups = VGroup(
            *[
                VGroup(*[Arrow(patches[i], output[mi], thickness=1, buff=0.05) for i in range(len(patches))])
                for mi in mask_idx
            ]
        )

        # bert
        bert_box = Rectangle(width=6, height=1.6).move_to(RO).set_fill(BLACK, opacity=0.8)
        bert_text = Text("BERT", font_size=24).align(bert_box, UR, buff=0.1)
        bert = VGroup(bert_box, bert_text).set_z_index(1)
        bert_input = Words("Feynman is a excellent physicist that revolutionized quantum mechanics ...", font_size=22)
        for bi in bert_input.words:
            bi.rotate(PI/2)
        bert_input.words.arrange(RIGHT, aligned_edge=UP).next_to(bert, DOWN)
        bw_output = bert_input.copy().words.arrange(RIGHT, aligned_edge=DOWN).next_to(bert, UP)
        mask_idx_bert = [1, 4, 7]
        for i, bwo in enumerate(bw_output):
            if i not in mask_idx_bert:
                bwo.set_color(GREY_D)
        masked_bert = VGroup(
            *[
                DashedVMobject(SurroundingRectangle(bert_input.words[i], buff=0, color=GREY_C))
                for i in mask_idx_bert
            ]
        )
        bert_visible = VGroup(*[w for i, w in enumerate(bert_input.words) if i not in mask_idx_bert], masked_bert)
        arrow_groups_bert = VGroup(
            *[
                VGroup(*[Arrow(bert_input.words[i], bw_output[mi], thickness=1, buff=0.05) for i in range(len(bert_input.words))])
                for mi in mask_idx_bert
            ]
        )

        self.addw(
            cross_line, mae_title, bert_title,
            mae, patches, output, arrow_groups,
            bert, bert_visible, bw_output, arrow_groups_bert,
            wait=0.1
        )

        ## cls token
        mae_cls = Text("[CLS token]", font_size=22).rotate(PI/2).next_to(patches, LEFT, aligned_edge=UP, buff=0.1).set_color(YELLOW)
        bert_cls = Text("[CLS token]", font_size=22).rotate(PI/2).next_to(bert_input.words, LEFT, aligned_edge=UP).set_color(YELLOW)
        self.playw(FadeIn(mae_cls, shift=RIGHT*0.2), FadeIn(bert_cls, shift=RIGHT*0.2), wait=2)

        ## circumscribe CLS tokens
        self.play(Circumscribe(mae_cls))
        self.playw(Circumscribe(bert_cls), wait=1.5)

        ## arrows from CLS tokens
        arrows_mae_cls = VGroup(
            *[Arrow(mae_cls.get_top(), output[mi], thickness=1, buff=0.05).set_color(YELLOW) for mi in mask_idx]
        )
        self.play(*[GrowArrow(a) for a in arrows_mae_cls], arrow_groups.animate.set_opacity(0.4))
        arrows_bert_cls = VGroup(
            *[Arrow(bert_cls.get_top(), bw_output[mi], thickness=1, buff=0.05).set_color(YELLOW) for mi in mask_idx_bert]
        )
        self.playw(*[GrowArrow(a) for a in arrows_bert_cls], arrow_groups_bert.animate.set_opacity(0.4), wait=2)

        ## arrows to be red
        self.playw(arrows_mae_cls.animate.set_color(PURE_RED), arrows_bert_cls.animate.set_color(PURE_RED), wait=1.8)
        self.playw(mae_cls.animate.set_color(PURE_RED), bert_cls.animate.set_color(PURE_RED))

        ## ol and clstoken over the ol
        ol = self.overlay
        self.add(mae_cls.set_z_index(ol.z_index+1), bert_cls.set_z_index(ol.z_index+1))
        self.play(FadeIn(ol))
        self.playw(RWiggle(mae_cls, amp=0.2, speed=4.0), RWiggle(bert_cls, amp=0.2, speed=4.0), run_time=4, wait=5)

        ## fadeout ol
        self.playw(FadeOut(ol), wait=3)

        ## bounce arrow three times
        for _ in range(7):
            arr1, arr2, arr3 = arrows_mae_cls
            arr1.save_state(), arr2.save_state(), arr3.save_state()
            arr1.scale(1.1).set_stroke(width=10), arr2.scale(1.1).set_stroke(width=10), arr3.scale(1.1).set_stroke(width=10)
            self.play(Restore(arr1), Restore(arr2), Restore(arr3), rate_func=rush_from, run_time=0.5)
        self.wait(0.7)

        ## mae output to predict
        to_predict = VGroup(
            *[output[mi] for mi in mask_idx]
        )
        self.playw(*[item.animate(rate_func=there_and_back, run_time=2).set_color(PURE_RED) for item in to_predict], wait=5)

        ## highlight bert1
        self.playw(Flash(bert_title.get_corner(UL)))

        ## camera shift RIGHT
        self.cf.save_state()
        bert_title.save_state()
        self.playw(self.cf.animate.shift(RIGHT*15), bert_title.animate.shift(RIGHT*12))

        ## New Origin
        NO = RIGHT*15

        bert2_box = Rectangle(width=7, height=2.5).move_to(NO + UP * 0.75)
        bert2_text = Text("BERT", font_size=22).align(bert2_box, UR, buff=0.1)
        bert2 = VGroup(bert2_box, bert2_text)
        self.playw(FadeIn(bert2))

        # cls token and sentence 1 and sentence 2 for next sentence prediction
        cls_token = Text("[CLS Token]", font_size=22).rotate(PI/2).set_color(GREEN)
        sentence1 = Words("Richard Feynman is a physicist.", font_size=22, font=MONO_FONT)
        for word in sentence1.words:
            word.rotate(PI/2)
        sentence2 = Words("He is a super nice physicist.", font_size=22, font=MONO_FONT)
        for word in sentence2.words:
            word.rotate(PI/2)
        sep_token = Text("[SEP Token]", font_size=22).rotate(PI/2).set_color(ORANGE)
        sentence1.words.arrange(RIGHT, aligned_edge=UP)
        sentence2.words.arrange(RIGHT, aligned_edge=UP)
        bert2_input = VGroup(cls_token, *sentence1.words, sep_token, *sentence2.words).arrange(RIGHT, aligned_edge=UP).next_to(bert2, DOWN)
        self.playw(FadeIn(bert2_input))

        ## next Sentence prediction
        b2i_sr = DashedVMobject(SurroundingRectangle(bert2_input, color=YELLOW_B), num_dashes=50)
        self.play(FadeIn(b2i_sr), run_time=0.75)
        nsp_text = Words("Next Sentence Prediction", font_size=24).set_color(YELLOW_B).next_to(b2i_sr, RIGHT, aligned_edge=UP)
        self.playwl(*[FadeIn(ntw) for ntw in nsp_text.words], lag_ratio=0.4, wait=2)


        ## link
        sentence1.save_state()
        sentence2.save_state()
        st1t = sentence1.generate_target()
        st2t = sentence2.generate_target()
        for w1 in st1t.words:
            w1.rotate(-PI/2)
        st1t.words.arrange(RIGHT, buff=0.2)
        for w2 in st2t.words:
            w2.rotate(-PI/2)
        st2t.words.arrange(RIGHT, buff=0.2)
        VGroup(st1t, st2t).arrange(DOWN, buff=0.5).move_to(NO + UP * 0.75)
        self.playw(MoveToTarget(sentence1), MoveToTarget(sentence2), wait=4)

        ## restore
        self.play(Restore(sentence1), Restore(sentence2))
        cls_arrow = Arrow(cls_token.get_top(), cls_token.get_top() + UP * 3.2, thickness=2, buff=0.1)
        self.play(GrowArrow(cls_arrow), run_time=0.5)
        continuous = Text("Next sentence or not", font_size=24).next_to(cls_arrow, UP, buff=0.1)
        self.playw(FadeIn(continuous))

        self.embed()
        ## self.cf restore
        self.playw(Restore(self.cf), Restore(bert_title))
        self.playw(Flash(mae_cls.get_corner(UL), color=PURE_RED), wait=1.5)

class avgPooling(InteractiveScene, Scene2D):
    def construct(self):

        ## mae: flattened patches below, no mask
        mae_box = Rectangle(width=5, height=1.6).move_to(DOWN * 0.6).set_fill(BLACK, opacity=0.8)
        mae_text = Text("MAE", font_size=24).align(mae_box, UR, buff=0.1)
        mae = VGroup(mae_box, mae_text).set_z_index(1)
        patches, arr, px = patchify("ggilggil.png")
        patches.scale(0.6).arrange(RIGHT, buff=0.1).next_to(mae, DOWN)
        output = patches.copy().next_to(mae, UP)
        self.addw(mae, patches, wait=0.2)

        ## output and arrows
        # 0.2s "그냥 하나의 벡터로 줄이기 위해서"
        self.play(Transformr(patches.copy(), output))
        arrows = VGroup(
            *[Arrow(patches[i], output[j], thickness=1, buff=0.05) for j in range(len(output)) for i in range(len(patches))]
        ).set_opacity(0.4)
        self.playw(FadeIn(arrows), run_time=0.8, wait=1.3)

        ## brace on patch axis
        # 3.3s "패치 개수 축으로"
        brace = Brace(output, UP, buff=0.1).set_color(GREY_B)
        self.playw(GrowFromCenter(brace), run_time=0.6, wait=0.55)

        ## avg pooling
        # 4.45s "평균냈다는 의미입니다": each output flies into one slot, pooled = real pixel-wise mean
        n = arr.shape[0] // 20
        mean = arr.reshape(n, 20, n, 20, 3).swapaxes(1, 2).reshape(n * n, 400, 3).mean(axis=0)
        pooled = output[0].copy().move_to(UP * 1.8)
        for pixel, c in zip(pooled, mean):
            pixel.set_fill(rgb_to_color(c / 255))
        flying = output.copy()
        self.play(
            LaggedStart(*[Transform(f, pooled.copy()) for f in flying], lag_ratio=0.1),
            run_time=1.3,
        )
        self.remove(flying)
        self.add(pooled)
        self.wait(0.32)

        ## fadeout brace
        # 6.07s "ViT에서는 이렇게"
        self.playw(FadeOut(brace), run_time=0.5, wait=1.11)

        ## output rect
        # 7.68s "패치 전체 Transformer layer 출력 결과를"
        out_rect = SurroundingRectangle(output, buff=0.08, color=YELLOW)
        self.playw(ShowCreation(out_rect), run_time=0.6, wait=2.15)

        ## rect to pooled
        # 10.43s "평균낸 벡터로"
        pooled_rect = SurroundingRectangle(pooled, buff=0.08, color=YELLOW)
        self.playw(ReplacementTransform(out_rect, pooled_rect), run_time=0.7, wait=0.46)

        self.embed()
        ## downstream task
        # 11.59s "downstream task에 사용했다고 합니다"
        task_arrow = Arrow(pooled_rect.get_top(), pooled_rect.get_top() + UP * 1.0, thickness=2, buff=0.1)
        task = Text("Downstream Task", font_size=24).set_color(GREEN).next_to(task_arrow, UP, buff=0.1)
        self.play(GrowArrow(task_arrow), run_time=0.5)
        self.playw(FadeIn(task), run_time=0.6, wait=1.5)
