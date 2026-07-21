from manim import *


TITLE = 'From Raw Data to Causal Signal'
SUBTITLE = 'ad_spend influences sales after adjusting for price, season, discount'
PREVIEW_COLUMNS = ['ad_spend', 'sales', 'price', 'season', 'discount']
PREVIEW_ROWS = [['10', '105', '8', 'winter', '1'], ['12', '109', '8', 'winter', '0'], ['14', '114', '7', 'spring', '1'], ['16', '121', '7', 'spring', '0'], ['18', '129', '6', 'summer', '1']]
ENCODED_COLUMNS = ['intercept', 'ad_spend', 'price', 'discount', 'season_spring', 'season_summer']
ENCODED_ROWS = [['', '10', '8', '1', '', 'False'], ['', '12', '8', '0', '', 'False'], ['', '14', '7', '1', '', 'False'], ['', '16', '7', '0', '', 'False'], ['', '18', '6', '1', '', 'True']]
PLOT_POINTS = [{'x': 10.0, 'y': 105.0}, {'x': 12.0, 'y': 109.0}, {'x': 14.0, 'y': 114.0}, {'x': 16.0, 'y': 121.0}, {'x': 18.0, 'y': 129.0}, {'x': 20.0, 'y': 134.0}, {'x': 22.0, 'y': 141.0}, {'x': 24.0, 'y': 147.0}, {'x': 26.0, 'y': 154.0}, {'x': 28.0, 'y': 160.0}]
TREATMENT = 'ad_spend'
TARGET = 'sales'
CONTROLS = ['price', 'season', 'discount']
CORRELATION = 0.998657
R_SQUARED = 0.999209
TREATMENT_EFFECT = 4.737046
FEATURE_EFFECTS = [('ad_spend', 4.737046), ('price', 6.448186), ('discount', 3.874093), ('season_spring', -1.5), ('season_summer', 0.0)]


def fit_text(text, width, font_size=24, color=WHITE, weight=NORMAL):
    label = Text(str(text), font_size=font_size, color=color, weight=weight)
    label.scale_to_fit_width(min(width, label.width))
    return label


def build_table(columns, rows, cell_font_size=20, width=11.5):
    cell_kwargs = {"font_size": cell_font_size}
    table = Table(
        rows,
        col_labels=[Text(str(name), font_size=cell_font_size, weight=BOLD) for name in columns],
        include_outer_lines=True,
        line_config={"stroke_opacity": 0.4},
        element_to_mobject=lambda value: Text(str(value), **cell_kwargs),
    )
    table.scale_to_fit_width(width)
    return table


class CausalWalkthrough(Scene):
    def construct(self):
        self.camera.background_color = "#0F172A"

        title = Text(TITLE, font_size=38, weight=BOLD, color=WHITE)
        subtitle = Text(SUBTITLE, font_size=22, color=BLUE_B)
        header = VGroup(title, subtitle).arrange(DOWN, buff=0.18).to_edge(UP)
        self.play(FadeIn(header, shift=UP))

        raw_title = Text("Raw observations", font_size=30, weight=BOLD, color=GREEN_B)
        raw_title.next_to(header, DOWN, buff=0.35)

        raw_table = build_table(PREVIEW_COLUMNS, PREVIEW_ROWS, cell_font_size=18, width=12.2)
        raw_table.next_to(raw_title, DOWN, buff=0.22)

        column_group = raw_table.get_columns()
        treatment_highlight = SurroundingRectangle(column_group[PREVIEW_COLUMNS.index(TREATMENT)], color=YELLOW_B, buff=0.05)
        outcome_highlight = SurroundingRectangle(column_group[PREVIEW_COLUMNS.index(TARGET)], color=RED_B, buff=0.05)
        control_highlights = VGroup(*[
            SurroundingRectangle(column_group[PREVIEW_COLUMNS.index(control)], color=BLUE_B, buff=0.05)
            for control in CONTROLS
            if control in PREVIEW_COLUMNS
        ])

        legend = VGroup(
            fit_text("yellow = treatment", 2.2, font_size=20, color=YELLOW_B),
            fit_text("red = outcome", 2.2, font_size=20, color=RED_B),
            fit_text("blue = controls", 2.2, font_size=20, color=BLUE_B),
        ).arrange(RIGHT, buff=0.35).next_to(raw_table, DOWN, buff=0.22)

        self.play(FadeIn(raw_title, shift=UP), Create(raw_table))
        self.play(Create(treatment_highlight), Create(outcome_highlight), LaggedStart(*[Create(box) for box in control_highlights], lag_ratio=0.15))
        self.play(FadeIn(legend, shift=UP))
        self.wait(1)

        encoded_title = Text("Model matrix after transformation", font_size=28, weight=BOLD, color=TEAL_B)
        encoded_table = build_table(ENCODED_COLUMNS, ENCODED_ROWS, cell_font_size=16, width=12.4)
        encoded_group = VGroup(encoded_title, encoded_table).arrange(DOWN, buff=0.2)
        encoded_group.move_to(raw_table.get_center())

        encoded_note = fit_text("Season becomes indicator columns, numeric features stay numeric.", 11.5, font_size=22, color=TEAL_A)
        encoded_note.next_to(encoded_group, DOWN, buff=0.2)

        self.play(
            FadeOut(legend),
            FadeOut(treatment_highlight),
            FadeOut(outcome_highlight),
            FadeOut(control_highlights),
            Transform(raw_title, encoded_title),
            Transform(raw_table, encoded_table),
        )
        self.play(FadeIn(encoded_note, shift=UP))
        self.wait(1)

        axes = Axes(
            x_range=[min(point["x"] for point in PLOT_POINTS) - 2, max(point["x"] for point in PLOT_POINTS) + 2, 2],
            y_range=[min(point["y"] for point in PLOT_POINTS) - 10, max(point["y"] for point in PLOT_POINTS) + 10, 10],
            x_length=6.2,
            y_length=4.2,
            axis_config={"color": GREY_A},
            tips=False,
        )
        axis_labels = axes.get_axis_labels(
            Text(TREATMENT, font_size=22, color=YELLOW_B),
            Text(TARGET, font_size=22, color=RED_B),
        )
        dots = VGroup(*[
            Dot(axes.c2p(point["x"], point["y"]), radius=0.07, color=GREEN_B)
            for point in PLOT_POINTS
        ])
        line = axes.plot(
            lambda x: TREATMENT_EFFECT * x + (sum(point["y"] for point in PLOT_POINTS) / len(PLOT_POINTS) - TREATMENT_EFFECT * sum(point["x"] for point in PLOT_POINTS) / len(PLOT_POINTS)),
            color=YELLOW_B,
            x_range=[min(point["x"] for point in PLOT_POINTS), max(point["x"] for point in PLOT_POINTS)],
        )
        chart_title = Text("Observed pattern after choosing treatment and outcome", font_size=26, weight=BOLD, color=GREEN_B)
        chart_group = VGroup(chart_title, VGroup(axes, axis_labels, dots, line)).arrange(DOWN, buff=0.22)
        chart_group.scale(0.9)
        chart_group.to_edge(LEFT).shift(DOWN * 0.45)

        metric_panel = RoundedRectangle(width=5.2, height=4.8, corner_radius=0.2, color=BLUE_B)
        metric_panel.set_fill("#111827", opacity=0.92)
        metric_title = Text("Adjustment reveals effect", font_size=28, weight=BOLD, color=BLUE_B)
        metric_lines = VGroup(
            fit_text(f"Controls: {', '.join(CONTROLS) or 'none'}", 4.6, font_size=22, color=WHITE),
            fit_text(f"corr = {CORRELATION}", 4.6, font_size=22, color=WHITE),
            fit_text(f"R^2 = {R_SQUARED}", 4.6, font_size=22, color=WHITE),
            fit_text(f"effect of {TREATMENT} = {TREATMENT_EFFECT}", 4.6, font_size=22, color=YELLOW_B, weight=BOLD),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)

        effect_bars = VGroup()
        for feature, coefficient in FEATURE_EFFECTS:
            bar = Rectangle(
                width=max(0.4, min(abs(coefficient) * 0.18, 2.4)),
                height=0.22,
                fill_color=YELLOW_B if feature == TREATMENT else BLUE_B,
                fill_opacity=0.9,
                stroke_width=0,
            )
            label = fit_text(f"{feature}: {coefficient}", 3.9, font_size=18, color=WHITE)
            row = VGroup(label, bar).arrange(RIGHT, buff=0.18)
            effect_bars.add(row)
        effect_bars.arrange(DOWN, aligned_edge=LEFT, buff=0.16)

        caution = fit_text(
            "This suggests a causal effect only if the important confounders were captured.",
            4.7,
            font_size=19,
            color=GREY_B,
        )

        panel_content = VGroup(metric_title, metric_lines, effect_bars, caution).arrange(
            DOWN, aligned_edge=LEFT, buff=0.25
        )
        panel_content.move_to(metric_panel.get_center())
        panel = VGroup(metric_panel, panel_content).to_edge(RIGHT).shift(DOWN * 0.45)

        self.play(
            FadeOut(encoded_note),
            raw_table.animate.scale(0.01).move_to(chart_group.get_center()),
            FadeOut(raw_title),
        )
        self.play(FadeIn(chart_title, shift=UP), Create(axes), FadeIn(axis_labels), LaggedStart(*[FadeIn(dot, scale=0.7) for dot in dots], lag_ratio=0.08))
        self.play(Create(line))
        self.play(FadeIn(panel, shift=LEFT))
        self.wait(2)
