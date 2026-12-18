# Sources

Each line says what the skill took from it.

## Read on 2026-10-10

- [Visual Hierarchy in UX: Definition](https://www.nngroup.com/articles/visual-hierarchy-ux-definition/),
    NN/g.
    The definition, three sizes at most, two large elements, grouping by
    proximity and common region, and the squint test
- [The Principles of Visual Design](https://www.nngroup.com/articles/principles-visual-design/),
    NN/g.
    Scale, hierarchy, balance, contrast, and Gestalt as the five levers
- [Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/),
    NN/g.
    The definition, the primary and secondary split, staged disclosure, and the
    two-level ceiling
- [The Principle of Common Region](https://www.nngroup.com/articles/common-region/),
    NN/g.
    Whitespace before borders, and the question to ask before adding a box
- [F-Shaped Pattern of Reading on the Web](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/),
    NN/g.
    The F-pattern is the default when a page gives no strong cues, the first words
    on the left of a line get the most fixations, and front-loading
- [Tooltip Guidelines](https://www.nngroup.com/articles/tooltip-guidelines/), NN/g.
    Never task-critical, hover and focus, consistent across instances
- [10 Usability Heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/),
    NN/g.
    Visibility of status, match the reader's language, recognition over recall,
    shortcuts for experts, minimalist design, help in context
- [Laws of UX](https://lawsofux.com/). Jakob, Fitts, Hick, Miller, Doherty, Tesler,
    Von Restorff, serial position, peak-end, Zeigarnik, goal gradient, the Gestalt laws,
    chunking, selective attention
- [Refactoring UI](https://www.refactoringui.com/), Wathan and Schoger.
    The chapter
    list is the rule list: hierarchy is everything, size isn't everything, de-emphasize to
    emphasize, labels are a last resort, start with too much white space, establish a
    spacing system, use fewer borders, don't rely on color alone
- [How we redesigned the Linear UI](https://linear.app/now/how-we-redesigned-the-linear-ui),
    Linear.
    Fewer chromatic elements, darker neutral text, aligned chrome, density in
    navigation, display and text faces
- [Sentry issue details](https://docs.sentry.io/product/issues/issue-details/).
    The
    shape of an evidence page: header with counts and workflow controls, filters, a
    trend graph with tags beside it, one recommended event with first and last one click
    away, then stackable sections (stack trace, breadcrumbs, trace, replay, tags)
- [incident.io AI SRE](https://incident.io/ai-sre).
    Every hypothesis links to its
    sources, a confidence beside each finding, an adversarial check before sharing, a
    timeline of the investigation, and the reader can ask it questions in place
- Honeycomb BubbleUp (docs moved; the pattern is the one to keep): select the
    outliers on a heatmap and get, per attribute, a histogram of selected against
    baseline, ranked by how much they differ, each drilling to the raw events

## Read on 2026-12-17

Reading path and alignment

- [Zigzag Image–Text Layouts Make Scanning Less Efficient](https://www.nngroup.com/articles/zigzag-page-layout/),
    NN/g.
    Readers scanned efficiently when text and images were vertically aligned and
    stumbled on zig-zag layouts.
    The study reports no fixation counts, so the cost is qualitative
- [Text Scanning Patterns: Eyetracking Evidence](https://www.nngroup.com/articles/text-scanning-patterns-eyetracking/),
    NN/g.
    The definitions of spotted, layer-cake, and commitment
- [Label Placement in Forms](http://www.uxmatters.com/mt/archives/2006/07/label-placement-in-forms.php),
    UXmatters on Penzo's 2006 eyetracking study.
    Labels above fields took about 50 ms to reach the field and labels beside it about
    500 ms. No sample size is given
- [Website Forms Usability](https://www.nngroup.com/articles/web-form-design/), NN/g.
    Labels above fields, and one column, because more columns break the downward path
- [Proximity Principle](https://www.nngroup.com/articles/gestalt-proximity/), NN/g.
    Proximity beats color and shape as a grouping cue, and related items placed far
    apart get missed

Grading and comparing

- [Parallel and Iterative Design](https://www.nngroup.com/articles/parallel-and-iterative-design/),
    NN/g.
    The best of four parallel designs scored 56% above their average, the merge of
    their best ideas 70%, and the merge after one iteration 152%
- [Parallel Design](https://www.nngroup.com/articles/parallel-design/), NN/g.
    Independent designers, then a merge. Parallel cost 73% more than iterating alone
- [Severity Ratings for Usability Problems](https://www.nngroup.com/articles/how-to-rate-the-severity-of-usability-problems/),
    NN/g.
    The 0 to 4 scale, rated independently, and the mean of three raters because one
    rater is too unreliable
- [How to Conduct a Heuristic Evaluation](https://www.nngroup.com/articles/how-to-conduct-a-heuristic-evaluation/),
    NN/g.
    Three to five evaluators working alone, then consolidated
- [Design Critiques](https://www.nngroup.com/articles/design-critiques/), NN/g.
    Agree on the objectives before feedback, and tie each comment to a goal
- [Behaviorally anchored rating scales](https://en.wikipedia.org/wiki/Behaviorally_anchored_rating_scales).
    Anchors built from real incidents and kept only where experts agree on them, which
    is how rubric.md's anchors were chosen
- [Cohen's kappa](https://en.wikipedia.org/wiki/Cohen%27s_kappa).
    The agreement bands exist, but the page warns they lack evidence, so rubric.md uses
    within-one-point agreement on a small set instead

States, tokens, and motion

- [Response Times: The 3 Important Limits](https://www.nngroup.com/articles/response-times-3-important-limits/)
    and [Skeleton Screens 101](https://www.nngroup.com/articles/skeleton-screens/),
    NN/g.
    0.1, 1, and 10 s. Nothing under 1 s, a skeleton for a page load, a spinner for one
    module, a progress bar past 10 s
- [Empty states](https://carbondesignsystem.com/patterns/empty-states-pattern/), Carbon,
    and
    [Empty state](https://atlassian.design/foundations/content/designing-messages/empty-state),
    Atlassian.
    No data, user action, and error as the kinds, a short title, and one
    action
- [Design Tokens Format Module 2025.10](https://www.designtokens.org/tr/2025.10/format/),
    DTCG.
    Stable as a community group report (not a W3C standard), with
    `{group.token}` aliases
- [Design Systems 101](https://www.nngroup.com/articles/design-systems-101/), NN/g.
    A library entry carries its states, and token tiers make a system easy to theme
- [Executing UX Animations: Duration and Motion](https://www.nngroup.com/articles/animation-duration/),
    NN/g.
    About 100 ms for feedback, 200 to 300 ms for larger changes, a drag by 500 ms
- [Animation from Interactions (WCAG 2.3.3)](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)
    and
    [prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion).
    Motion from interaction can be turned off

In-house evidence (claude.ai links open only for Kyle)

- [HQ next](https://claude.ai/artifact/EEz5Durcohx84ig6cXxggg).
    Variants for the HQ shell, and the self-graded hybrid (4.65 against 3.28 to 3.78)
    that a newcomer scored 3
- [IRM navigation review](https://claude.ai/artifact/FzYoAEJy9BpA2FciPPodKg).
    Four shells compared by actions per story against the shortest path
- [HQ Interface Plan](https://claude.ai/artifact/4zgybnZVyKje6n1UkdNicX) and
    [Daily review audit](https://claude.ai/artifact/NaSVZFg3Vo61sc8sWQ3tRf).
    Pass or fail tests per page, and the defects rubric.md uses as anchors
- [Downtime timeline options](https://claude.ai/artifact/H7cAMBcfokPczpJ4tBeXs7).
    A deliberate spread from mild to rich, then a combination of two
- [Supplier portal character review](https://claude.ai/artifact/XFBQp1qzSMwEpEvMhMLrFa),
    2026-12-18.
    The 27-finding audit behind deslop.md and web.md, three home directions mapped to
    stages of one visit, and three guided flows with their hard-branch second screens,
    sized from prod aggregates
- #product-triage, 2026-10-18 to 2026-12-17.
    The UI bugs and fixes behind rubric.md's anchors, each linked where it is used
