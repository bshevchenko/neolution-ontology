<sub>🌐 **English** | [Русский](./README.ru.md)</sub>

**Ontology** · [Invisible College 2.0: Manifesto & Architecture](./GENESIS.md) · [Mathematical Appendix (Lean 4)](./formal/README.md) · [Support & Live Interaction](./SUPPORT.md)

# ∞ Beyond Materialist Determinism: Limits of Agency and the Psychophysiological Mechanics of Disidentification

**The Neolution Ontological Framework — An Integral Scientific and Philosophical Synthesis (Conceptual Preprint)**  
**Author:** Boris Shevchenko-Bogdanov  

**Date:** October 26, 2026  

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.23691667-blue.svg)](https://doi.org/10.5281/zenodo.23691667)
[![Lean 4](https://img.shields.io/badge/Lean_4-Verified_No--Go_Premises-blue.svg)](./formal/README.md)

<sub><strong>Epistemic Scope:</strong> This paper explicitly operates outside default physicalist and institutional presuppositions. Standard academic consensus reflects a historical paradigm, not an ontological proof, and systematically discounts first-person data; evaluating this framework requires engaging its stated axioms instead of mistaking default physicalism for neutrality.</sub>

---

## Abstract

Contemporary neuroscience and causal analysis undermine libertarian free will, yet reductive physicalism stops halfway: eliminating the autonomous self while leaving the subject identified with a vulnerable biological mechanism, a structural setup for learned helplessness. This preprint develops an alternative working model: the human brain operates as a reductive filter of consciousness sustained by dopaminergic reward-anticipation loops, and stepping outside this filter requires somatic and attentional disidentification rather than intellect or willpower.

The argument unfolds in five linked steps. First, volitional regress rules out uncaused agency while action neuroscience undercuts executive-controller accounts, exposing the psychological cost of half-finished materialist determinism. Second, Bell–CHSH and Kochen–Specker / Peres–Mermin no-go results undercut classical bottom-up reductionism built on locally independent parts, opening room for a non-separable causal framework. Third, clinical and neurobiological observations (Default Mode Network suppression under psychedelics, acquired savantism, global 40 Hz gamma synchrony in meditators, and top-down physiological and bioelectric regulation) are weighed against standard cortical-disinhibition accounts to motivate a filter model of brain function (Bergson, Huxley, Kastrup) driven evolutionarily by dopaminergic anticipation and hedonic adaptation. Fourth, formal self-reference limits (Lawvere–Tarski), the syntax–semantics divide (Searle), and the hard problem of consciousness (Chalmers) indicate why a conceptual mind cannot dismantle its own representational filter from within. Fifth, because this closure cannot be broken from within and conceptual selfhood is itself installed externally through language and social tradition, unwinding it requires an external fulcrum. Drawing on Patanjali's *Yoga Sutras*, the preprint analyzes two deterministic psychophysiological routes to releasing executive control: direct relinquishment of agency (*Ishvara Pranidhana*, compared with fMRI work on effortless awareness) and bottom-up somatic and attentional calibration (*Ashtanga*, modeled on post-isometric relaxation).

The preprint is accompanied by a standalone **Lean 4** appendix ([`formal/`](./formal/README.md): 3 modules, 20 theorems, no Mathlib, zero `sorry`, zero custom axioms) verifying strictly the cited deductive no-go premises: well-founded volitional regress, the 3×3 Peres–Mermin magic square, Bell–CHSH classical bounds and exact quantum violation, Bell-state non-separability, and definable-class Lawvere–Tarski undefinability. Empirical neurobiology, contemplative practice, and philosophical bridges are left outside formal syntax.

---

## Table of Contents

1. ["Determined": Determinism, the Half-Truth Trap, and the "Unripe Mango" Phenomenon](#1-determined-determinism-the-half-truth-trap-and-the-unripe-mango-phenomenon)
2. [Quantum Contextuality — "There Is No Spoon": Holographic Determinism of the Whole](#2-quantum-contextuality--there-is-no-spoon-holographic-determinism-of-the-whole)
3. [The Filter of Consciousness: The Brain as "Addiction" and the Turkey Problem](#3-the-filter-of-consciousness-the-brain-as-addiction-and-the-turkey-problem)
4. [The Meta-Logical Deadlock: Why Baron Munchausen Cannot Pull Himself Out by His Hair](#4-the-meta-logical-deadlock-why-baron-munchausen-cannot-pull-himself-out-by-his-hair)
5. [The Mechanics of Liberation: From Involution to Neolution](#5-the-mechanics-of-liberation-from-involution-to-neolution)
   - [5.1. Cosmology of the Process: Involution and Evolution](#51-cosmology-of-the-process-involution-and-evolution)
   - [5.2. Neolution: The Two-Stroke Engine of the Neocortical Mirror](#52-neolution-the-two-stroke-engine-of-the-neocortical-mirror)
   - [5.3. Two Routes to Total Non-Doing](#53-two-routes-to-total-non-doing)
   - [5.4. Finale: Shedding the Tail](#54-finale-shedding-the-tail)
6. [References](#6-references)

---

## 1. "Determined": Determinism, the Half-Truth Trap, and the "Unripe Mango" Phenomenon

Neurobiology and causal logic reach the same verdict on libertarian free will: an autonomous, uncaused individual "I" acting outside the causal web is logically incoherent and empirically unsupported, and clinging to it is the primary driver of psychological suffering.

### 1.1. Logical and Empirical Refutation of "Free Will"
* **Axiomatic Deadlock of the Concept of Will (A. Schopenhauer, J. Krishnamurti, D. Bohm):** At the foundational logical level, uncaused "free will" is an oxymoron [1, 2]. Any volition is directed *toward* something and driven *by* prior deficiency, memory, or conditioning. A person can do what they will, yet they cannot *will what they will*. Being a product of preceding conditions, desire is unfree by definition, yielding an infinite regress untouched by debates over any single lab paradigm *(Lean 4 verification of the well-founded regress: [`Node1_VolitionalRegress.lean`](./formal/NEOlution/Node1_VolitionalRegress.lean))*.
* **Absence of an Autonomous Decision Center ("No King in the Head"):** As Robert Sapolsky argues in *Determined* (2023) [3], there is no homunculus or autonomous "agent" in the brain operating outside biology. Every impulse, choice, or thought emerges from an unbroken causal web stretching from neurochemistry one second prior, hormonal states, and perinatal development to epigenetics, culture, and millions of years of evolution.
* **Supporting Neurophysiological Evidence (B. Libet, J.-D. Haynes):** Classic EEG experiments by Benjamin Libet (1983) [4] and fMRI decoding studies by John-Dylan Haynes's group (2008) [5] recorded premotor *readiness potentials* and probabilistic cortical activation patterns (above-chance decoding) 350 milliseconds to several seconds *before* subjective awareness of a decision. Even under newer stochastic-accumulator reinterpretations of the readiness potential (Schurger et al., 2012) [6], spontaneous subthreshold neural fluctuations (and no conscious executive) cross the action threshold, leaving the thought "I decided" as a delayed user-interface narration.

### 1.2. Materialist Dogmatism and the "Unripe Mango" Phenomenon
Having discovered the absence of an individual doer, academic science fell into its own conceptual trap. Out of historical trauma, a reactive overcorrection against religious dogma and the "fires of the Inquisition," science erected an opposite orthodoxy: *reductionist materialism*, which attempts to locate the subject inside dead objects.

For the materialist, nothing exists beyond the illusion of the ego; thus, the only solution Sapolsky can offer is social adaptation to the role of a biological puppet. This produces **poisoning by absolute truth**:
* In ancient non-dual traditions, the ultimate truth regarding the absence of an individual doer (*paramarthika-satya* / *anatman*) was transmitted strictly alongside disidentification from the physical body.
* Modern science threw this truth at the unprepared mind *only halfway*: it mathematically and biologically demolished the illusion of "I am the author of my life," yet left the human being rigidly identified with a helpless biological mechanism.
* **The Structural Risk of Learned Helplessness (M. Seligman, 1975):** Sapolsky himself has publicly discussed living with severe chronic depression since adolescence, attributing it to "bad biological luck." Regardless of any single individual's underlying biochemistry, half-baked determinism ("zero control over outcomes" paired with rigid identification as a vulnerable biological object trapped inside the environment) mirrors the textbook conditions of *learned helplessness* [7], in which perceived total lack of control drives cortical suppression of dopaminergic and serotonergic signaling into depressive inhibition.

Sapolsky bit into the green, sour fruit of determinism and concluded that the entire tree of existence is bitter, without waiting for it to ripen.

> **Core Question of Node 1:** *If human suffering arises from the conflict between a fully determined nature and the illusion of "I," could this illusion be an evolutionary tail that can be shed entirely instead of merely comforted?*

---

## 2. Quantum Contextuality — "There Is No Spoon": Holographic Determinism of the Whole

To answer the question regarding the nature of this "tail," we must examine the very foundation upon which Sapolsky's materialism rests: the belief in independently existing "building blocks of matter."

### 2.1. The Collapse of Local Realism and "Bottom-Up" Reductionism
* **No locally independent, self-existent "building blocks":** In quantum mechanics, physical systems do not possess locally pre-defined, context-independent attributes (position, momentum, spin projection) prior to measurement or interaction.
* **The Kochen–Specker Theorem (1967) and Violation of Bell's Inequalities (2022 Nobel Prize in Physics: A. Aspect, J. Clauser, A. Zeilinger):** Violation of Bell's inequalities has experimentally ruled out *local realism*, while the Kochen–Specker theorem rules out *non-contextual* hidden variables independently of locality [8, 9, 10]. Measured properties arise strictly from the *context of the entire system as a whole*, never from isolated particles alone *(Lean 4 verification of the 3×3 Peres–Mermin magic square (4×4 matrices) [11, 12], Bell–CHSH classical bound & quantum 2√2 violation [13], and Bell-state non-separability: [`Node2_QuantumContextuality.lean`](./formal/NEOlution/Node2_QuantumContextuality.lean))*.
* This invalidates classical "bottom-up" reductionism (rooted in 19th-century physics, where isolated atoms push molecules, molecules push hormones, and hormones push neurons). At the foundation of reality, there are no standalone, locally independent billiard balls to serve as an autonomous first cause: the "bottom" cannot be severed from the "top."

### 2.2. Synthesizing Sapolsky and Faggin: Non-Local Holographic Determinism
The apparent contradiction between biological determinism (R. Sapolsky) and quantum indeterminism of consciousness (F. Faggin, *Irreducible*, 2024 [14]) dissolves once we transition to *non-local determinism of the Whole*:
1. **The Nature of Quantum "Randomness":** The unpredictability of a quantum event arises only when a local observer artificially isolates a subsystem from the fabric of reality, lacking access to the state of the entire Universe. Attempting to ascribe "free will" to an individual particle or ego based on quantum uncertainty is a category error.
2. **The Schrödinger Equation and the Holographic Order (D. Bohm):** The wave function of the entire Universe ($\Psi$) evolves in a strictly continuous and deterministic manner [15].
3. **"Top-Down" Causation:** The separate avatar ("I") lacks free will not because dead atoms control it from the bottom up: no part of a hologram can change independently of the single, indivisible unfolding of the entire picture, just as an individual wave cannot move separately from the whole ocean.

> **Core Question of Node 2:** *If locally independent building blocks of matter do not exist and physical properties arise only contextually within an undivided whole, yet subjective experience still cannot be derived even from non-local physical structure (Node 4), what is the true role of the brain?*

---

## 3. The Filter of Consciousness: The Brain as "Addiction" and the Turkey Problem

Quantum non-locality dismantles classical "bottom-up" reductionism, while the explanatory gap (Node 4) shows that subjective *qualia* cannot be derived even from non-local physical structure. Together, these constraints motivate inverting the default assumption: instead of generating consciousness, the brain acts as a **reductive valve** (a narrowing filter) designed to compress the vast field of perception into a narrow corridor of biological survival (the Bergson–Huxley–Kastrup filter model [16]).

### 3.1. Neurobiological Evidence for the Filter Model
While standard neuroscience accounts for localized expansions of signal flow via cortical *disinhibition* (reallocation of activity when inhibitory circuits quiet down), that mechanism struggles to account for vivid, hyper-coherent, and subjectively expanded awareness persisting during severe global metabolic compromise (such as cardiac arrest) or whole-cortex synchronization. Clinical and laboratory findings repeatedly document an expansion and intensification of experience precisely when key ego-filtering hubs quiet down or fail:
* **Suppression of the Default Mode Network (DMN):** Neuroimaging studies by Robin Carhart-Harris (2012, 2014) [17] demonstrated that under classic psychedelics, blood flow and connectivity in the primary hub of ego-narrative generation (the DMN) drop dramatically, while subjective experience undergoes oceanic expansion and boundary dissolution. An analogous mechanism occurs during cerebral hypoxia and near-death experiences (NDEs) [18].
* **Acquired Savant Syndrome:** Following localized trauma or frontotemporal dementia in higher inhibitory circuits, which weakens the filtering control of the cortex, ordinary individuals suddenly manifest prodigious mathematical, musical, or artistic capabilities (A. Snyder, D. Treffert) [19].
* **Biophysical Interface Between Soul and Body (R. Penrose, S. Hameroff, A. Bandyopadhyay, M. Levin):** In the pre-Cartesian sense, the soul (Latin *anima*, Greek *psyche*: living breath, vital current; *prana* / *qi*) is an organizing flow governing biology top-down. Three nested physical scales stand as leading candidates for the transducer linking subtle energetic topology (*nadis*, unlike gross anatomical nerves) with the biological body, though the exact mechanism still requires empirical mapping:
  * *Whole-organism level (Wager & Atlas, 2015; Kox et al., 2014) [20, 21]:* placebo, nocebo, and trained conscious breathing directly alter brain biochemistry, vascular tone, and innate immune responses in real time. Top-down regulation can both worsen local physiological dysfunction and rapidly override its inertia.
  * *Tissue level (Levin, 2021) [22]:* non-neural bioelectric fields between cells specify anatomical form and direct regeneration top-down above DNA.
  * *Subcellular level (frontier working hypotheses):* the dependence of xenon anesthesia on nuclear spin (spin $1/2$ in $^{129}\text{Xe}$ vs. spin $0$ in $^{132}\text{Xe}$ and $^{136}\text{Xe}$; Li et al., 2018) [23] points to quantum spin dynamics in the filter's "switch." Meanwhile, microtubule resonances in the kHz–GHz range (Sahu et al., 2014; Bandyopadhyay, 2020) [24] and room-temperature UV superradiance in networks of the amino acid tryptophan inside microtubules (Babcock et al., 2024) [25] outline candidates for signaling faster than slow electrochemical axonal impulses ($\text{Na}^+ / \text{K}^+$ waves moving at $1\text{–}100\text{ m/s}$).
* **The 40 Hz Phenomenon (Integration Frequency of Consciousness):** In ordinary waking states, localized thalamocortical gamma oscillations around 40 Hz help solve the cognitive *binding problem*, stitching fragmented sensory inputs into a narrow frame of perception inside the filter [26]. Yet in a landmark study by Richard Davidson and Antoine Lutz (2004) [27], long-term non-dual meditation masters exhibited ultra-high amplitude and global 40 Hz gamma synchrony across the entire cortex simultaneously. There is no tension between this global synchrony and DMN quieting: the filter acts as a "censor" chopping experience into small fragments for ego-tasks rather than an overall power dial for the brain. When that bottleneck releases, the cortex shifts into unified coherence.

### 3.2. Biochemistry of the Prison: Why the Brain Is Structural "Addiction"
Contemporary psychiatry and neurobiology (P. Conti, A. Huberman) provide a precise functional definition of addiction:
> **"Addiction is a progressive narrowing of the things that bring you pleasure"** [28].

From the perspective of evolutionary biology, the human brain itself is built as a primary addiction mechanism:
1. **Blocking Uncaused Baseline Bliss:** The evolutionary mandate of the brain is survival and genetic expansion, not fulfillment. A being overflowing with uncaused, self-sufficient bliss (*Ananda*, the intense fullness of being reported when the ego-filter drops in Section 3.1) has no incentive to run, compete, or fear. Therefore, the brain's reductive filter throttles access to this baseline fullness, keeping consciousness in a state of chronic deficiency so the survival drive can operate.
2. **The Dopamine Loop and Hedonic Adaptation (A. Lembke):** Dopamine is not the molecule of pleasure; it encodes anticipation and scarcity, driving consciousness to chase external goals through brief spikes. At the moment of attainment, the tension of that chase briefly relaxes, and the mind misattributes this fleeting taste of baseline bliss to the external object; receptor downregulation immediately follows, dropping baseline pleasure below its initial level [29]. The more complex the nervous system becomes over evolution, the tighter this tunnel of progressive boredom and insatiability constricts. The limit of modern addiction science (Lembke, Huberman, Conti) is that it accepts the brain's dopamine loop as an immutable biological norm and searches for exits strictly inside it (through detox, pain/pleasure balancing, and redirecting craving into adaptive habits), effectively furnishing the prison cell instead of stepping outside the filter.
3. **Stockholm Syndrome:** The captive (Consciousness) falls in love with its jailer (the brain), identifies completely with its dopaminergic withdrawal, and fiercely defends the axioms of its cell.

### 3.3. The Turkey Problem (N. Taleb) and the Crack in the Illusion
Life inside the dopaminergic filter obeys *Nassim Taleb's "Turkey Problem"* (*The Black Swan*, 2007) [30]: a turkey fed by a butcher for 1,000 consecutive days becomes increasingly convinced each day that the world is designed for its pleasure and safety, right up until the Wednesday before Thanksgiving, when the form is terminated and everything temporary is instantaneously zeroed out.

As long as the belief holds that anything external can bring fulfillment, this illusion remains impenetrable: what is desired feeds hope, while what is gained merely moves the goalposts. Many spend their entire lives in this chase and die without ever questioning it, even on their own Thanksgiving. Awakening begins only when the dopamine loop breaks down: when loss or direct recognition of its inevitability exposes the impermanence of everything external, when the very mechanics of this loop become evident, or when what is gained fails to satisfy, laying bare the futility of the entire chase. In that moment, truth emerges like light through a crack in a fractured dopaminergic filter.

> **Core Question of Node 3:** *If this filter generates the illusory tail of "I," can it be hacked and shed from the inside, using logic, self-analysis, and the intellect alone?*

---

## 4. The Meta-Logical Deadlock: Why Baron Munchausen Cannot Pull Himself Out by His Hair

The immediate reflex of a developed intellect upon discovering the filter is to attempt to "understand" non-duality conceptually, analyze its own programming, or use willpower to eliminate the ego. Yet the impossibility of escaping a closed conceptual model from within its own rules shows up independently in formal logic, information theory, and systems engineering.

1. **Self-Referential Limits (K. Gödel, 1931):** Strictly proven for consistent formal axiomatic systems containing arithmetic, Gödel's incompleteness theorems establish a fundamental boundary [31]: no sufficiently expressive closed symbolic system can prove its own consistency from within, and true statements always remain inside it that cannot be proven by its internal rules without ascending to a meta-system. Any purely conceptual model of "self" or reality operates within an analogous syntactic closure *(Lean 4 verification of the definable-class diagonalization limit via Lawvere's fixed-point theorem & Tarski-style undefinability [32, 33]: [`Node4_MetaLogicalLimits.lean`](./formal/NEOlution/Node4_MetaLogicalLimits.lean). Consistent with this syntactic boundary, our formal appendix stops here and intentionally omits empirical neurobiology in §3 and direct non-conceptual practice in §5)*.
2. **The Hard Problem of Consciousness (D. Chalmers, 1995), Information Theory (C. Shannon, 1948), and the Syntax–Semantics Divide (J. Searle, 1980):** Shannon deliberately placed meaning outside engineering communication theory, while Searle's Chinese Room argument demonstrated that syntax alone (manipulating dead bits, structural relations, and conceptual labels) never generates semantics; Chalmers's Hard Problem marks the same boundary for living *qualia* (the subjective experience of being) [34, 35, 36]. The conceptual map can never become the living territory.
3. **Logical Levels of Context and Transition to the Supersystem (G. Bateson, 1972; G. Altshuller, TRIZ):** A fundamental contradiction within a system cannot be resolved at the same logical level and with the same instruments that generated it; resolution requires a shift of context or transition to the *Supersystem* [37, 38].
4. **The Baron Munchausen Paradox:** The intellect is merely a deterministic gear *inside* the dopaminergic filter (Node 3), possessing no independent agency of its own (Nodes 1 and 2). An attempt by the mind to liberate itself is Baron Munchausen trying to pull himself and his horse out of a swamp by his own hair, lacking an external fulcrum. Worse still, any conceptual knowledge about "enlightenment" or "ego-emptiness" is immediately hijacked by the filter and turned into a new dopaminergic toy (spiritual bypassing), only reinforcing the prison walls.

> **Core Question of Node 4:** *If logic and willpower are powerless to hack this filter from within, how is the process of Neolution triggered and how is this tail shed in practice?*

---

## 5. The Mechanics of Liberation: From Involution to Neolution

Escaping the meta-logical deadlock is possible only because liberation is initiated by the very same global determinism of the Whole that first coiled Consciousness into form and subsequently uncoils it back, never by the fictitious "free will" of the character.

### 5.1. Cosmology of the Process: Involution and Evolution
* **The Ramanujan Phenomenon and Newton's Paradox (Gravity vs. Grace):**
  * **Srinivasa Ramanujan and Theoretical Physics:** Key pillars of modern string theory and black hole entropy calculations draw on Ramanujan's modular functions and his summation of divergent series ($1 + 2 + 3 + \dots = -1/12$, consistent with zeta regularization $\zeta(-1) = -1/12$, central to critical-dimension derivations in bosonic string theory) [39], which he consistently reported receiving directly in absorbed contemplative states (Node 3) instead of through linear deduction (Node 4).
  * **Isaac Newton and the *Zohar*:** Studying cosmic architecture alongside the Latin compendium of the Kabbalistic *Zohar* (*Kabbala Denudata*) [40], Newton formalized the downward law of the falling apple (*gravity*). While modern non-equilibrium thermodynamics explains the *energy budget* of a tree growing upward against gravity (local negentropy funded by low-entropy solar photons, osmosis, and transpiration), physics still hits two fundamental walls: the origin of the Universe's ultra-low initial entropy (*Past Hypothesis*) and the origin of a collective "intelligence of form" directing cellular growth top-down toward a unified goal (echoing Levin's findings in Section 3.1 [22]). Classical traditions termed this ascending organizing vector *Grace*.
  * **The Blind Spot of Popular Scientism:** Modern scientific culture eagerly deploys the equations of Newton and Ramanujan, yet, still reacting against the "fires of the Inquisition" (Node 1), often erases or dismisses the contemplative and metaphysical context from which their insights emerged. Mainstream popularization remains focused on downward mechanics while neglecting the ascending organizing principle of life.

For anything to *unfold* (*Evolution*, from Latin *evolvere*), it must first be *infolded* into a foundational form (*Involution*: the self-limitation of infinite Consciousness within its continuous expansion):
* **Geometry of Primary Infolding (Zero, Infinity, and Polarity):**
  * **Indian Genesis of Zero ($0$) and Infinity:** Both foundational mathematical *concepts* crystallized in the non-dual tradition of India as direct ontological descriptions well beyond mere accounting abstractions: *Ananta* (the boundless/infinite) and *Shunya* (the pregnant void, $0$).
  * **Polarity of Two Centers:** In the yogic tradition, the figure-eight ($\infty$) is a living trajectory of energy movement in states of *samadhi* (see Section 5.3), far more than a graphic symbol. Sadhguru's visual demonstration of unfolding a twisted figure-eight ($\infty$) into a single oval ($0$) illustrates how undifferentiated unity polarizes into two focal centers (Subject and Object, *Shiva* and *Shakti*, *Purusha* and *Prakriti*, Seer and seen), generating the dynamics of manifest form.
  * **The Seed and the "Egg" (Resolving the "Chicken or Egg" Paradox):** In both evolutionary biology and cosmology, the compressed seed or egg is primary relative to the unfolded organism. Before the macro-form can unfold, its generative code is coiled into a compact capsule, symbolized in Indic cosmology as the primordial seed or cosmic egg (*Hiranyagarbha*). By the same logic, the human brain coils boundless Consciousness into a narrow, protective ego-cocoon.
* **Discrete Stratification Across Traditions and Physics (Open Structural Hypothesis):** Both classical contemplative cosmologies (such as the 10–11 nodes of the Kabbalistic Tree of Life / *Sefer Yetzirah* and harmonic octave hierarchies) and higher-dimensional frameworks in theoretical physics (such as the 10–11 spacetime dimensions of superstring theory and M-theory [41]) model the transition between undifferentiated unity and dense manifestation through discrete layers. Whether an exact formal isomorphism underlies these independent architectures remains an open hypothesis.
* **The Ceiling of Biological Evolution:** During the biological phase, nature unfolds cellular life from the seed, constructs the *innate survival ego of animals* (a basic bodily preservation loop devoid of conceptual self-reflection), and drives the complexity of the nervous system up to its biological ceiling: the human neocortex. Here, blind biological evolution concludes and passes the baton to **Neolution**.

### 5.2. Neolution: The Two-Stroke Engine of the Neocortical Mirror
By itself, the neocortex is raw hardware, a potential mirror. Its activation and subsequent liberation occur in two strokes:

#### Stroke 1. Social Tradition via Parents (Activating the Mirror and Building the Cocoon)
* **The "Mowgli" Phenomenon (Feral Children):** Empirical linguistics and developmental psychology indicate that a biologically intact human brain outside human society and language cannot develop recursive syntax, narrative self-reflection, or abstract conceptual selfhood [42].
* Downloading *social tradition* (language, culture, parental conditioning) activates the reflective capacity of the neocortex, giving rise to self-awareness and self-reflection.
* However, the inevitable byproduct of this installation is the *acquired conceptual ego*, a temporary protective cocoon necessary during maturation. The mirror of self-reflection doubles experience (reality + the image of an "I"), and the more this false conceptual identity (*asmita*, rooted in ignorance, *avidya*) expands, the more powerfully that reflection inflates a reactive chain of obscurations (*kleshas* in [Patanjali's Yoga Sutras](./patanjali/YOGA_SUTRAS.md) 2.3–2.9 [43]):
  * compulsive attachment to pleasure (*raga*),
  * aversion to pain (*dvesha*), together forming the dopaminergic pendulum of Node 3,
  * existential terror of death (*abhinivesha*), which does not exist in animals as psychological dread of non-being.

#### Stroke 2. Antitradition ("Fighting Fire with Fire": Using Illusion for Its Own Self-Liquidation)
Because Baron Munchausen cannot pull himself out of the swamp (Node 4), an external fulcrum operates inside the deterministic system. Social tradition is driven out by the tradition of the Guru's dimension (Antitradition). As Ramana Maharshi noted, the stick used to stir the funeral pyre burns up along with the pyre itself. That gives the sole operational test separating living Antitradition from social tradition in spiritual robes: any institution offering psychological security breeds decay and binds the seeker into perpetual dependence, whereas genuine Antitradition systematically dissolves dependence on the tool, the community, and the teacher alike.
* **Determinism of Awakening:** *"When the student is ready, the master appears."* The student's readiness is the state of the "turkey in the oven" (Node 3), for whom the futility of chasing external things and the suffocation of the ego-filter have become unbearable. Any attempt by a teacher to "sit on the student's pot" to cook them prematurely is useless and harmful to both. The ego-cocoon must ripen from within on its own, just like a butterfly that must break out of its cocoon so the pressure unfolds its wings. If the cocoon is cut open prematurely from the outside, the butterfly will never be able to fly.

### 5.3. Two Routes to Total Non-Doing
The essence of unlocking the filter boils down to a single quality: the capacity for total non-doing (cessation of the spasm of the illusory doer). Yet trying to do nothing immediately triggers the compulsive pull of old habits, deep imprints of past experience. Such an imprint cannot be erased by command, nor does replacing it with a set of "good" habits suffice: it is displaced only by an "antihabit," a competing inhibitory imprint of cessation itself (extinction learning in neurobiology; Sutras 3.9–3.10). Conscious practice (Sutras 2.1–2.2) accumulates these inhibitory imprints, weakening prior inertia, while *samadhi* (Sutra 1.50) leaves the ultimate imprint that overrides all others [43]. In Patanjali's architecture, two routes lead to this point:

#### Route A: The Direct Shortcut — Ishvara Pranidhana (Sutras 1.23–1.29)
For a mind that has ripened in the "oven" of life to genuine devotion, having exhausted its faith in personal control, Chapter I of the Yoga Sutras offers a direct exit without preliminary stages: surrender to the Source (*Ishvara Pranidhana*, Sutra 1.23; pure consciousness untouched by obscurations and the inertia of past actions, Sutra 1.24) [43].
* **Empirical Proof: The "Alcoholics Anonymous" Phenomenon (Steps 1–3) and Carl Jung (*Spiritus contra spiritum*):** The correspondence between Carl Jung and Bill Wilson [44] and nearly a century of AA practice across millions of cases have consistently shown that in severe, refractory addiction (Node 3), escaping the deadlock of willpower (Node 4) rarely succeeds through egoic struggle and self-control alone. Recovery begins at the exact second of Step 1, with complete admission of personal powerlessness ("I am bankrupt; I do not control this filter") and handing over management to "a Higher Power as each person understands It" (a brilliant psychological bypass of religious dogmatism whose sole requirement is recognizing a Power beyond one's own ego).
* **The Pre-Conceptual Resonant Key: AUM / Pranava (Sutras 1.27–1.29):** Beyond the conceptual language installed by social tradition, Patanjali identifies *AUM* (*Pranava*, as opposed to "Om") as the direct resonant designator (*vachaka*) of the Source itself. It spans three fundamental vibrations of manifest reality ("A" for manifestation, "U" for preservation, and "M" for dissolution and origin), the same core vocal formula of surrender heard in the prayerful *Amen / Amin* of Abrahamic traditions:
  * Physiologically, `A–U–M` spans the complete, unbroken vocal continuum from open somatic (abdomen and chest) and cranial resonance into the silence of *turiya*, *entirely without the participation of the tongue*, the anatomical organ of articulation that chops reality into discrete conceptual labels. Experimentally, low-frequency cranial resonance during closed-mouth humming (`M`) accelerates paranasal sinus gas exchange and increases endogenous nitric oxide ($\text{NO}$) output up to 15-fold (Weitzberg & Lundberg, 2002) [45], a molecule involved in regulating vascular tone, oxygen uptake, and local antimicrobial and anti-inflammatory defense.
  * In Sutra 1.28, Patanjali defines repeated vocal or internal practice (*japa*) as immersion in its essence. Anchored in devotion, this pre-conceptual practice operates through the biophysical interface outlined in Section 3.1 [20–25], harmonizing autonomic rhythms and energetic channels (*nadis*), turning attention inward toward the Source, and directly dissolving the obstacles of the filter (Sutra 1.29).
* **Neurobiology of Surrender:** Neuroimaging directly corroborates the mechanics of *Ishvara Pranidhana*. In meditation-naïve adults, shifting from resistance into "acceptance" down-regulates amygdala reactivity and neural pain signatures *without* recruiting top-down prefrontal control (Kober et al., 2019) [46]. Real-time fMRI neurofeedback of the posterior cingulate cortex (a core DMN hub) similarly links "trying/controlling" to DMN activation and "not efforting" (relinquishing the controller) directly to DMN deactivation (Garrison et al., 2013) [47]. This also explains the ceiling of superficial positive affirmations: attempting to overwrite the brain's deep predictive model through egoic self-statements backfires when they collide with lived experience and trigger the internal controller's counterarguments (Wood et al., 2009) [48]. Placebo and *Ishvara Pranidhana* bypass the controller altogether; when internal resistance drops, the spasm of the filter releases on its own.

#### Route B: The Bottom-Up Systemic Lever — Patanjali's Ashtanga (The PNF/PIR Massage Effect: Tension for the Sake of Relaxation)
Whereas Route A is a direct vertical shortcut to unlocking the filter, Ashtanga is a *bottom-up engineering protocol for calibrating the biological vessel*. It is essential both for navigating embodied life and for dismantling the chronic spasm of "I am the doer" where direct devotion is not yet accessible, or where autonomic overload and psychosomatic resistance persist even after the conceptual illusion of agency has been seen through (cf. Jiddu Krishnamurti's *"Process"* [49] and Vidyaranya's *Jivanmukti Viveka* [50]). To release this resistance, consciousness engineering applies the biomechanical principle of *post-isometric relaxation* (PIR / PNF stretching) in massage: to relax a chronically spasmed muscle that ignores commands to let go, one intentionally applies targeted isometric tension, bringing tone to its threshold and triggering the Golgi tendon reflex to reflexively release muscular hypertonus.

The 8-limbed system of Ashtanga operates as an integrated protocol of intentional effort ("fighting fire with fire"). Its first five external limbs (1–5) calibrate interaction with the environment and the biological vessel, while the final three internal limbs (6–8) work directly with attention; together they stabilize the organism in active life while progressively exhausting the ego-mechanism until it can finally *do nothing*:

1. **Yama / Interaction with the Environment** (defined by intention, not the literal form of action; contextuality from Node 2):
   * *Ahimsa (non-harming):* in the fabric of nature, the destruction of forms is inevitable, and surgically precise forceful action can serve higher ahimsa (preserving the Whole).
   * *Satya (truth):* alignment with reality (what actually works), rather than formal verbal truthfulness; falsehood at the level of words can serve truth and non-harming.
   * *Asteya (non-stealing):* removing resources from a destructive ego can serve the restoration of balance.
   * *Brahmacharya (sublimation):* conservation and transformation of vital energy (not only in sex); intimacy and sex can serve brahmacharya, yielding vitality (Sutra 2.38).
   * *Aparigraha (non-possessiveness):* the capacity to hold and steward any form or resource without being possessed by it.
2. **Niyama / Somatic and Psychic Calibration** (inner ordering: regularity without neurotic obsession matures into spontaneity and builds *antifragility* in Taleb's sense, growing stronger under load in contrast to the fragility of over-control; Yoga Sutras, Chapter II, 2.32, 2.40–2.45 [43]):
   * *Saucha (purification):* disidentification from the physical spacesuit, cooling the obsession with one's own body and contact with other bodies (a direct strike at the root of somatic addiction in Node 3), alongside clarity of mind and one-pointedness (Sutras 2.40–2.41).
   * *Santosha (contentment):* ceasing the pursuit of bliss in external objects (halting the turkey's run) by unlocking the *internal biochemical laboratory*. An external object contains no inherent pleasure; it serves merely as a conditional trigger for the brain to release endogenous compounds already synthesized within. These include well-established neuromodulators such as *anandamide* (the endocannabinoid literally named by its discoverer R. Mechoulam after Sanskrit *Ananda* [51]), *endorphins*, and *serotonin*, alongside *endogenous DMT*, whose cortical biosynthesis in the mammalian brain has been experimentally demonstrated (Dean et al., 2019) [52], though its functional role in modulating perceptual vividness and baseline presence in humans is still unsettled. When the dopaminergic chase after the future stops, the biochemistry of full presence activates.
   * *Tapas (internal heat):* intensity sustained through endurance (neither suppression nor self-mortification) that burns away inertia and impurities (Sutras 2.1, 2.43).
   * *Svadhyaya (self-study: `Sva` + `Adhyaya`):* studying the blueprints of one's own mirror-filter to discover the looking Source itself. This covers both ontological frameworks like this one and an open exploratory research direction into classical combinatorial and macro-cyclical mapping systems (*Jyotish*, *I Ching*, *Numerology*), approached as deterministic conditioning models within the holographic Whole of Node 2 with a view to their formal synthesis through the discrete stratification architecture of Section 5.1, instead of fortune-telling. Anything I can observe as a mechanical schema of my body-mind is not Me (the Subject).
   * *Ishvara Pranidhana:* intentionally repeated by Patanjali as the crown of Niyama (Sutra 2.45), setting the vector of the entire discipline: work on body and psyche serves not to fortify the ego-controller, but to surrender it to the Source.
3. **Asana / Posture:** The literal physical embodiment of the PIR principle: a steady and comfortable posture (Sutra 2.46) achieved through intentional alignment and structural tension, switching off bodily restlessness and opening the transition to breathwork.
4. **Pranayama / Breath and Energy:** Once bodily stillness is established, interrupting the automatic flow of inhalation and exhalation (Sutra 2.49), uncoupling the unconscious link between erratic mental impulses and respiratory rhythm so the mind gains the capacity for *dharana* (Sutra 2.53).
5. **Pratyahara / Senses:** Disconnecting the external sensory channels through which the brain continuously feeds the dopaminergic novelty-seeking system (*seeking system* [53]), halting the outward leakage of attention, turning it inward, and removing the need to fight distractions at the next limb.
6. **Dharana / Holding Attention:**
   * Unlike the Western notion of "concentration" (aggressively narrowing focus and fighting background distractions, which only tightens the filter's spasm), Dharana (Sutra 3.1) is a calm anchoring of attention in a chosen domain, eliminating discreteness (the mind jumping from frame to frame). This is the final point of gentle "isometric holding" in the Ashtanga protocol.
7. **Dhyana / Unbroken Flow of Attention:**
   * When the fixation of attention in Dharana becomes an *unbroken, effortless stream* (Sutra 3.2), a reflexive release of the spasm occurs. Continuity of the stream of awareness itself becomes primary, replacing the effort of holding onto the anchor-object.
8. **Samadhi / Dissolution of the Observer:**
   * Within the continuity of Dhyana (Sutra 3.3), attention in the still mirror of self-reflection discovers its own Source: the separate conceptual "I" is exposed as an empty reflection, revealing pure, formless presence (*"Amness"*, *Asmita*, Sutra 1.17; unlike the ego-identification obscuration of Sutra 2.6). After this, even the subtlest stance of a separate "witness" dissolves, and Consciousness abides in its primordial unity without division into subject and object (moving from *samadhi* with seed to seedless *samadhi*, Sutras 1.46, 1.51). Knowledge ceases to be syntactic (mediated by words and logical inference; Node 4, Sutra 1.49) and becomes direct apprehension of living reality.

> *Methodological note:* The historical "dualism" of *Samkhya* and Patanjali's *Yoga* (distinguishing the Seer, *Purusha*, from the seen, *Prakriti*) serves as methodological scaffolding that drops away in *Kaivalya* (Sutra 2.25), once the dissociative boundary is de-energized.

### 5.4. Finale: Shedding the Tail
The final "shedding of the tail" of the illusory ego completely nullifies the root of psychological suffering, revealing the natural, uncaused bliss (*Ananda*) of infinite expansion:
* **Beyond form** (since any fixed form is a boundary and an end);
* As the **eternally unfolding Tree of Life**.

---

## 6. References

1. **Krishnamurti, J., & Bohm, D.** (1985). *The Ending of Time: Where Philosophy and Physics Meet*. Harper & Row.
2. **Schopenhauer, A.** (1839). *On the Freedom of the Will* (*Über die Freiheit des menschlichen Willens*).
3. **Sapolsky, R. M.** (2023). *Determined: A Science of Life Without Free Will*. Penguin Press.
4. **Libet, B., Gleason, C. A., Wright, E. W., & Pearl, D. K.** (1983). Time of conscious intention to act in relation to onset of cerebral activity (readiness-potential). *Brain*, 106(3), 623–642.
5. **Soon, C. S., Brass, M., Heinze, H. J., & Haynes, J. D.** (2008). Unconscious determinants of free decisions in the human brain. *Nature Neuroscience*, 11(5), 543–545.
6. **Schurger, A., Sitt, J. D., & Dehaene, S.** (2012). An accumulator model for spontaneous neural activity prior to self-initiated movement. *Proceedings of the National Academy of Sciences (PNAS)*, 109(42), E2904–E2913.
7. **Seligman, M. E. P.** (1975). *Helplessness: On Depression, Development, and Death*. W. H. Freeman.
8. **Kochen, S., & Specker, E. P.** (1967). The Problem of Hidden Variables in Quantum Mechanics. *Journal of Mathematics and Mechanics*, 17(1), 59–87.
9. **Bell, J. S.** (1964). On the Einstein Podolsky Rosen paradox. *Physics Physique Физика*, 1(3), 195–200.
10. **The Royal Swedish Academy of Sciences** (2022). *The Nobel Prize in Physics 2022: Alain Aspect, John F. Clauser, Anton Zeilinger — For experiments with entangled photons, establishing the violation of Bell inequalities and pioneering quantum information science*.
11. **Peres, A.** (1990). Incompatible results of quantum measurements. *Physics Letters A*, 151(3–4), 107–108.
12. **Mermin, N. D.** (1990). Simple unified form for the major no-hidden-variables theorems. *Physical Review Letters*, 65(27), 3373–3377.
13. **Clauser, J. F., Horne, M. A., Shimony, A., & Holt, R. A.** (1969). Proposed Experiment to Test Local Hidden-Variable Theories. *Physical Review Letters*, 23(15), 880–884.
14. **Faggin, F.** (2024). *Irreducible: Consciousness, Life, Computers, and Human Nature*. Essentia Books.
15. **Bohm, D.** (1980). *Wholeness and the Implicate Order*. Routledge.
16. **Kastrup, B.** (2019). *The Idea of the World: A Multi-Disciplinary Argument for the Mental Nature of Reality*. Iff Books. (See also: **Bergson, H.** (1896/1911). *Matter and Memory* (*Matière et Mémoire*); **Huxley, A.** (1954). *The Doors of Perception*.)
17. **Carhart-Harris, R. L., et al.** (2012). Neural correlates of the psychedelic state as determined by fMRI studies with psilocybin. *Proceedings of the National Academy of Sciences (PNAS)*, 109(6), 2138–2143. (See also: **Carhart-Harris, R. L., et al.** (2014). The entropic brain: a theory of conscious states informed by neuroimaging research with psychedelic drugs. *Frontiers in Human Neuroscience*, 8, 20.)
18. **van Lommel, P., et al.** (2001). Near-death experience in survivors of cardiac arrest: a prospective study in the Netherlands. *The Lancet*, 358(9298), 2039–2045.
19. **Treffert, D. A.** (2009). The savant syndrome: an extraordinary condition. A synopsis: past, present, future. *Philosophical Transactions of the Royal Society B*, 364(1522), 1351–1357. (See also: **Snyder, A.** (2009). Explaining and inducing savant skills: privileged access to lower level, less-processed information. *Philosophical Transactions of the Royal Society B*, 364(1522), 1399–1405.)
20. **Wager, T. D., & Atlas, L. Y.** (2015). The neuroscience of placebo effects: connecting context, learning and health. *Nature Reviews Neuroscience*, 16(7), 403–418.
21. **Kox, M., van Eijk, L. T., Zwaag, J., van den Wildenberg, J., Sweep, F. C. G. J., van der Hoeven, J. G., & Pickkers, P.** (2014). Voluntary activation of the sympathetic nervous system and attenuation of the innate immune response in humans. *Proceedings of the National Academy of Sciences (PNAS)*, 111(20), 7379–7384.
22. **Levin, M.** (2021). Bioelectric signaling: Reprogrammable circuits underlying embryogenesis, regeneration, and cancer. *Cell*, 184(8), 1971–1989.
23. **Li, N., Lu, D., Yang, L., et al.** (2018). Nuclear Spin Attenuates the Anesthetic Potency of Xenon Isotopes in Mice: Implications for the Mechanisms of Anesthesia and Consciousness. *Anesthesiology*, 129(2), 271–277. (See also: **Hameroff, S., & Penrose, R.** (2014). Consciousness in the universe: A review of the 'Orch OR' theory. *Physics of Life Reviews*, 11(1), 39–78.)
24. **Sahu, S., Ghosh, S., Fujita, D., & Bandyopadhyay, A.** (2014). Live visualizations of single isolated tubulin protein self-assembly via tunneling current: effect of electromagnetic pumping during spontaneous growth of microtubule. *Scientific Reports*, 4, 7303. (See also: **Bandyopadhyay, A.** (2020). *Nanobrain: The Making of an Artificial Brain from a Time Crystal*. CRC Press).
25. **Babcock, N. S., Montes-Cabrera, G., Oberhofer, K. E., Chergui, M., Celardo, G. L., & Kurian, P.** (2024). Ultraviolet Superradiance from Mega-Networks of Tryptophan in Biological Architectures. *The Journal of Physical Chemistry B*, 128(17), 4035–4046.
26. **Llinás, R., & Ribary, U.** (1993). Coherent 40-Hz oscillation characterizes dream state in humans. *PNAS*, 90(5), 2078–2081.
27. **Lutz, A., Greischar, L. L., Rawlings, N. B., Ricard, M., & Davidson, R. J.** (2004). Long-term meditators self-induce high-amplitude gamma synchrony during mental practice. *Proceedings of the National Academy of Sciences (PNAS)*, 101(46), 16369–16373.
28. **Huberman, A., & Conti, P.** (2022–2023). *Huberman Lab Podcast*: "Dr. Paul Conti: Therapy, Treating Trauma & Other Life Challenges" (May 2022) and *Guest Series: How to Understand & Improve Your Mental Health* (Sept 2023).
29. **Lembke, A.** (2021). *Dopamine Nation: Finding Balance in the Age of Indulgence*. Dutton.
30. **Taleb, N. N.** (2007). *The Black Swan: The Impact of the Highly Improbable*. Random House.
31. **Gödel, K.** (1931). Über formal unentscheidbare Sätze der Principia Mathematica und verwandter Systeme I. *Monatshefte für Mathematik und Physik*, 38, 173–198.
32. **Lawvere, F. W.** (1969). Diagonal arguments and cartesian closed categories. In *Category Theory, Homology Theory and their Applications II*, Lecture Notes in Mathematics, vol. 92, pp. 134–145. Springer.
33. **Tarski, A.** (1936). Der Wahrheitsbegriff in den formalisierten Sprachen. *Studia Philosophica*, 1, 261–405. (English trans. "The Concept of Truth in Formalized Languages," in *Logic, Semantics, Metamathematics*, Oxford University Press, 1956.)
34. **Chalmers, D. J.** (1995). Facing Up to the Problem of Consciousness. *Journal of Consciousness Studies*, 2(3), 200–219.
35. **Shannon, C. E.** (1948). A Mathematical Theory of Communication. *Bell System Technical Journal*, 27(3), 379–423.
36. **Searle, J. R.** (1980). Minds, brains, and programs. *Behavioral and Brain Sciences*, 3(3), 417–424.
37. **Altshuller, G. S.** (1979). *Creativity as an Exact Science: The Theory of the Solution of Inventive Problems (TRIZ)* [*Творчество как точная наука*]. Soviet Radio / Gordon and Breach Science Publishers (1984).
38. **Bateson, G.** (1972). *Steps to an Ecology of Mind: Collected Essays in Anthropology, Psychiatry, Evolution, and Epistemology*. Chandler Publishing Company.
39. **Ramanujan, S.** (1913/1985). *Letters to G. H. Hardy* (Jan–Feb 1913) and *Notebooks* (divergent series summation, Second Notebook Ch. 6 / First Notebook Ch. 8), edited with proofs in **Berndt, B. C.** (1985), *Ramanujan's Notebooks, Part I* (Springer) and **Berndt, B. C., & Rankin, R. A.** (1995), *Ramanujan: Letters and Commentary* (AMS / LMS). (For modular functions, see also **Ramanujan, S.** (1914), Modular Equations and Approximations to $\pi$, *Quarterly Journal of Mathematics*, 45, 350–372; biography: **Kanigel, R.** (1991), *The Man Who Knew Infinity*.)
40. **Knorr von Rosenroth, C.** (1677–1684). *Kabbala Denudata* (from Isaac Newton's personal library, Trinity College, Cambridge; see also: **Keynes, J. M.** (1946). *Newton, the Man*).
41. **Witten, E.** (1995). String theory dynamics in various dimensions. *Nuclear Physics B*, 443(1–2), 85–126.
42. **Curtiss, S.** (1977). *Genie: A Psycholinguistic Study of a Modern-Day "Wild Child"*. Academic Press.
43. **Patanjali.** *The Yoga Sutras of Patanjali* ([translation in this repository](./patanjali/YOGA_SUTRAS.md)).
44. **Jung, C. G., & Wilson, B.** (1961). *The Bill Wilson — Carl Jung Letters* ("Spiritus contra spiritum"). *AA Grapevine* (1963).
45. **Weitzberg, E., & Lundberg, J. O.** (2002). Humming Greatly Increases Nasal Nitric Oxide. *American Journal of Respiratory and Critical Care Medicine*, 166(2), 144–145.
46. **Kober, H., Buhle, J., Weber, J., Ochsner, K. N., & Wager, T. D.** (2019). Let it be: mindful acceptance down-regulates pain and negative emotion. *Social Cognitive and Affective Neuroscience*, 14(11), 1147–1158.
47. **Garrison, K. A., Santoyo, J. F., Davis, J. H., Thornhill, T. A., Kerr, C. E., & Brewer, J. A.** (2013). Effortless awareness: using real time neurofeedback to investigate correlates of posterior cingulate cortex activity in meditators' self-report. *Frontiers in Human Neuroscience*, 7, 440.
48. **Wood, J. V., Perunovic, W. Q. E., & Lee, J. W.** (2009). Positive Self-Statements: Power for Some, Peril for Others. *Psychological Science*, 20(7), 860–866.
49. **Krishnamurti, J.** (1976). *Krishnamurti's Notebook*. Victor Gollancz / Harper & Row.
50. **Vidyaranya** (14th c.). *Jivanmukti Viveka* (*Liberation While Living*). Trans. Swami Mokshadananda, Advaita Ashrama (1996).
51. **Devane, W. A., Hanuš, L., Breuer, A., et al. (Mechoulam, R.)** (1992). Isolation and structure of a brain constituent that binds to the cannabinoid receptor (Anandamide). *Science*, 258(5090), 1946–1949.
52. **Dean, J. G., Liu, T., Huff, S., Sheler, B., Barker, S. A., Strassman, R. J., Wang, M. M., & Borjigin, J.** (2019). Biosynthesis and Extracellular Concentrations of N,N-dimethyltryptamine (DMT) in Mammalian Brain. *Scientific Reports*, 9, 9333.
53. **Panksepp, J.** (1998). *Affective Neuroscience: The Foundations of Human and Animal Emotions*. Oxford University Press.

---

*Live workshops, individual audits, and open research patronage: see [SUPPORT.md](./SUPPORT.md).*
