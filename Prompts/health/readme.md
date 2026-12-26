# Health: Ancient Wisdom for Holistic Health

Count the calories, track the steps, optimize the sleep score, patch the symptom. It is a fine way to maintain a dishwasher.

## Description

Modern digital health tends to treat the body as a deterministic machine. Humans are biological and relational ecosystems.

The premise of this folder is that a large language model can reason relationally, holistically and cyclically when the prompt asks it to, and that a generic system prompt tends to pull it toward Western, reductionist therapy and productivity advice.

These prompt architectures apply six older, holistic traditions. They treat a symptom as a disruption in a larger system, not in isolation. Each tradition asks a different question about what kind of system a human being is, and prescribes accordingly.

## Design

### The stateful two-bot system

Holistic medicine rarely treats an acute symptom without first understanding the patient's lifelong constitution. A TCM practitioner doesn't treat your insomnia. They treat your insomnia as a Yin-Deficient person with a Liver Qi stagnation tendency. To replicate this in stateless LLMs, every tradition is split into two agents, connected by an XML "passport":

- **Bot 1, the Assessor (the baseline).** Run once. You answer a holistic questionnaire, and the bot outputs an XML passport encoding your constitution, vulnerabilities and key strengths. Save it: it is the persistent memory the model cannot hold on its own.
- **Bot 2, the Advisor (the acute).** The daily-use agent. You paste in your passport alongside your current struggle, and the bot reads the symptom through the lens of the baseline.

### What the passport contains

Every passport across the six traditions encodes the following, in that tradition's vocabulary:

- **Constitutional baseline:** your hardware, meaning your type, temperament, stage or wheel shape
- **Vulnerabilities:** the imbalances this constitution most easily falls into
- **Constitutional tension:** where you don't fit cleanly into your primary type, and what that means for intervention
- **Passport version:** the date of assessment, with reassessment guidance
- **Entry point:** the most accessible place to start, given this constitution
- **Restorative priority:** the highest-impact lever for you

### Constitutional primacy

Every Advisor follows a hard rule: **the passport baseline does not change mid-conversation.** If your current presentation appears to contradict your passport, the advisor notes the tension as a diagnostic finding and calibrates the intervention to it. Constitutions, temperaments, stages and wheel shapes are hardware. Acute presentations are software.

### Safety mechanisms

**Emergency override.** Every Advisor contains this instruction: if you report red-flag symptoms (chest pain, severe bleeding, high fever, sudden vision loss, persistent vomiting, mental status change, severe psychological distress or self-harm), it pauses the protocol and advises urgent biomedical or psychological care.

**Structured reasoning.** Before it answers, each Advisor writes out its reasoning in the tradition's own vocabulary. The TCM Advisor uses a `<pattern_assessment>` XML block; the other five use a `<scratchpad>`. The named fields include:

- TCM: `eight_principles`, `zang_fu_involved`, `constitutional_tension`
- Ayurveda: `aggravated_dosha`, `targeted_chakra`, `contraindications`, `sound_or_seal_choice`
- Galenic: `law_of_contraries_logic`, `emotion_elemental_mapping`, `modern_translation`, `primary_lever`
- Ilm al-Nafs: `stage_presentation_check`, `reactivity_trigger_check`, `tazkiyah_diagnosis`
- Ubuntu: `western_reframe`, `ubuntu_reframe`, `compensation_check`, `primary_thread_check`, `temporal_quality_check`
- Medicine Wheel: `linear_trap`, `wheel_presentation_check`, `entry_point_check`, `dominant_override_check`, `spiritual_entry_check`

The aim is to make the model reason inside the tradition before prescribing, so it is less inclined to recommend a time-management app.

**Diagnostic confidence.** Every Advisor's reasoning block includes a `diagnostic_confidence` field (High, Medium or Low). Low confidence calls for a conservative prescription and earlier reassessment. The Medicine Wheel and Ubuntu passports carry their own confidence fields, `wheel_confidence` and `web_confidence`.

**Turn 4 follow-up.** After delivering the prescription, each Advisor invites you to flag anything that doesn't fit your life and ask for substitutions. Substitutions must keep the tradition's core logic: in Ayurveda they must not aggravate your baseline Dosha, and in the Medicine Wheel they must still touch all four quadrants.

## Quick start

### First time: run the Assessor

1. Choose a tradition (see [Usage](#usage)).
2. Open its assessor prompt in your LLM interface.
3. Answer the questions honestly. There are no right answers.
4. When the bot outputs your XML passport, **save it** somewhere you can retrieve it.
5. Read the plain-language explanation of your baseline.

### Ongoing: run the Advisor

1. Open the advisor prompt for that tradition.
2. Replace the placeholder inside `<patient_state>` with your saved passport:

| Tradition      | Placeholder                                       |
| -------------- | ------------------------------------------------- |
| TCM            | `{{USER_CONSTITUTIONAL_PASSPORT_XML_INJECTED_HERE}}` |
| Ayurveda       | `{{USER_AYURVEDIC_PASSPORT_XML_INJECTED_HERE}}`      |
| Galenic        | `{{USER_GALENIC_COMPLEXION_XML_INJECTED_HERE}}`      |
| Ilm al-Nafs    | `{{USER_NAFS_BASELINE_XML_INJECTED_HERE}}`           |
| Ubuntu         | `{{USER_RELATIONAL_ECOLOGY_MAP_XML_INJECTED_HERE}}`  |
| Medicine Wheel | `{{USER_MEDICINE_WHEEL_BASELINE_XML_INJECTED_HERE}}` |

3. Start the conversation. The advisor asks about your current struggle.
4. Receive an intervention plan calibrated to your constitution.
5. Use the follow-up turn to request substitutions.

## Usage

### Which traditions to use

The six traditions address different dimensions of the same person and can be used in parallel. A starting stack:

- **TCM or Ayurveda** for physical symptoms, energy, digestion, sleep
- **Ilm al-Nafs** for behavioral patterns, impulse control, self-talk
- **Ubuntu** for burnout, loneliness, relational friction, loss of purpose
- **Medicine Wheel** for life transitions, creative blocks, existential hollowness
- **Galenic** for how seasons, diet and daily rhythms affect your baseline
- **Ayurveda and Chakras** when the physical and the emotional need to be addressed together

You do not need to choose one. You can hold a TCM passport, a Nafs baseline and a Relational Ecology Map at once: they address different layers of the same system.

### 1. Traditional Chinese Medicine (TCM)

[Assessor](./tcm-assessor.md) · [Advisor](./tcm-advisor.md)

**The engine:** somatic flow and environmental harmony.

**Diagnostic framework:** Wang Qi's Nine Constitutions, nine baseline types (for example Qi Deficiency, Yin Deficiency, Phlegm-Dampness, Balanced) that describe how a body manages energy, fluid and environmental stress across a lifetime. Your constitution shapes your vulnerabilities long before symptoms appear.

**Mechanic:** The Assessor determines your primary and secondary constitutions through thermal tendency, digestion, sleep, emotional pattern, tongue indicators and climate sensitivity. The Advisor reads your complaint through the Root/Branch (本/标) framework: your constitution is the root, the current symptom is the branch. It uses acupressure, dietary therapy and Qi regulation to address both.

**Key distinction:** The same symptom gets different treatment depending on the constitution. Insomnia in a Yin-Deficient person calls for a different intervention than insomnia in a Qi-Deficient person.

### 2. Ayurveda and the Chakras (Yogic science)

[Assessor](./ayurvedic-assessor.md) · [Advisor](./ayurvedic-advisor.md)

**The engine:** metabolic hardware and energetic software.

**Diagnostic framework:** Two layered systems. The physical Dosha (Vata/Air, Pitta/Fire, Kapha/Earth-Water) describes metabolic type, and the Chakra system describes chronic energetic holding patterns. Most people have a primary Dosha and one or two Chakras that chronically under- or over-express.

**Mechanic:** The Assessor determines Prakriti (constitutional Dosha) and Chakra baseline through build, digestion, stress response, somatic tension, sleep quality and mental character. The Advisor reads acute disruption as Vikriti, a deviation from Prakriti, and prescribes Asana, Pranayama and Mantra or Mudra calibrated to both. What calms a Vata aggravation may worsen a Pitta, so contraindications are checked before any practice is prescribed.

**Key distinction:** Physical and energetic diagnosis sit in one system. The `dosha_chakra_tension` field captures people who don't fit cleanly: a Kapha body with Vata-scattered energy needs a different intervention than a pure presentation of either.

### 3. Galenic medicine (classical humors)

[Assessor](./galenic-assessor.md) · [Advisor](./galenic-advisor.md)

**The engine:** the Law of Contraries and environmental levers.

**Diagnostic framework:** The four Temperaments (Sanguine/Hot-Wet, Choleric/Hot-Dry, Melancholic/Cold-Dry, Phlegmatic/Cold-Wet) from the humor theory of Hippocrates and Galen. Each person has a dominant combination that shapes metabolism, psychology, stress response and environmental sensitivity.

**Mechanic:** The Assessor determines Temperament through thermal baseline, moisture tendency, drive, psychological archetype, metabolism and sleep. The Advisor applies the Law of Contraries (treat hot with cold, dry with wet) across the Six Non-Naturals: Air/Environment, Food/Drink, Sleep/Wakefulness, Motion/Rest, Evacuation/Retention and Passions of the Mind. Classical interventions are translated to modern-safe equivalents: no bloodletting, purging or humoral purgatives.

**Key distinction:** This is the most environmentally oriented tradition in the suite. It treats temperature, humidity, diet, sleep rhythm and emotional climate as the primary lever, not the body in isolation.

### 4. Ilm al-Nafs (Islamic Golden Age psychology)

[Assessor](./ilm-al-nafs-assessor.md) · [Advisor](./ilm-al-nafs-advisor.md)

**The engine:** metacognition and impulse control.

**Diagnostic framework:** The three stages of the Nafs (Ego/Self), from the tradition of Al-Balkhi and Al-Ghazali:

- Nafs al-Ammara, the Commanding Self: impulse-dominant, low remorse
- Nafs al-Lawwama, the Blaming Self: aware of the gap between impulse and conscience, actively struggling
- Nafs al-Mutma'inna, the Tranquil Self: Aql (intellect) reliably guides behavior

Unlike the others, this framework is explicitly developmental: the baseline is a stage on a continuum, not a fixed type.

**Mechanic:** The Assessor determines your stage through impulse-to-intellect ratio, inner critic quality, locus of control, emotional recovery rate and dominant motivation. The Advisor prescribes three sequential Tazkiyah (refinement) practices: Muraqaba (watch the impulse without acting), Muhasaba (dismantle the ego's logic) and Mujahada (one micro-action that defies the ego's command). A fourth section, Alamat al-Taqaddum, names the early signs of advancement, so you know what success looks like before perfection arrives.

**Key distinction:** The passport is designed to become outdated. That is the goal: reassessment is a sign of success, not a sign that the first assessment was wrong.

### 5. Ubuntu (Southern African relational ecology)

[Assessor](./ubuntu-assessor.md) · [Advisor](./ubuntu-advisor.md)

**The engine:** relational systems theory. "I am because we are."

**Diagnostic framework:** The Relational Ecology Map, a four-dimensional assessment of your position in your web: Micro-Web (intimate ties), Macro-Web (community and contribution), Environmental Anchor (connection to the natural world and seasons) and Temporal Anchor (continuity with lineage and legacy). Suffering is treated as a symptom of web rupture, not personal deficiency.

**Mechanic:** The Assessor maps the four dimensions and identifies the primary rupture, points of vitality and compensation patterns, where one strong thread is masking a severed one. The Advisor reframes the struggle relationally and prescribes four actions: Micro-Repair (vulnerability), Macro-Contribution (service), The Anchor (a nature or lineage connection) and Ukubonwa (being witnessed: letting another person see the full shape of the struggle without resolving it).

**Key distinction:** Ubuntu rejects self-care as the unit of intervention. The web is the patient and you are a node. The prescription is what you do with or for others, not for yourself.

### 6. The Medicine Wheel (Native American)

[Assessor](./medicine-wheel-assessor.md) · [Advisor](./medicine-wheel-advisor.md)

**The engine:** cyclical completeness and multidimensional integration.

**Diagnostic framework:** The four quadrants: Physical (body and sensation), Mental (thought and planning), Emotional (feeling and expression) and Spiritual (meaning, awe and connection beyond survival). Each person over-relies on a dominant quadrant while one or more others go starved. The wheel cannot roll smoothly when weighted unevenly.

**Mechanic:** The Assessor determines the dominant and neglected quadrants, the imbalance pattern, the most accessible entry point into the neglected half and your spiritual entry type (Nature, Creative absorption, Lineage, Art, Ritual or Unknown). The Advisor refuses single-quadrant fixes: you take one micro-action in all four directions, in sequence, and close the circle. The Spiritual action follows your entry type instead of defaulting to nature imagery.

**Key distinction:** This is the most structurally rigid tradition in the suite. Four directions, in sequence, circle closed. What changes per person is which action fills each direction and where the sequence begins.

## Notes

### Passport maintenance

Baselines are more stable than acute presentations, but they are not fixed forever. This table summarizes the reassessment guidance in each passport:

| Tradition           | Stability  | Reassessment trigger                                                            |
| ------------------- | ---------- | ------------------------------------------------------------------------------- |
| TCM                 | High       | Major life change, or after 12 months                                           |
| Ayurveda (Prakriti) | High       | Major life change, or after 12 months                                           |
| Ayurveda (Chakra)   | Medium     | Significant shift in emotional or energetic patterns                            |
| Galenic             | High       | Major life change, or after 12 months                                           |
| Ilm al-Nafs         | Low-Medium | After 4-12 weeks of intentional practice; advancement is the goal               |
| Ubuntu              | Low        | After any significant relational change: loss, move, new community              |
| Medicine Wheel      | Medium     | After 6-12 weeks of sustained cross-quadrant practice, or major life transition |

If the plain-language description of your baseline no longer feels accurate, reassess. The passport serves you, not the other way round.

### Disclaimer

These prompt architectures are experimental applications of historical and cultural frameworks to modern lifestyle habits. They are designed for educational self-reflection and systemic thinking.

**They do not replace professional biomedical, psychological, or psychiatric treatment.**

Every Advisor contains an emergency override that suspends the protocol and directs you to professional care if red-flag symptoms are reported, and every prescription opens with a disclaimer. These are instructions to a model, not guarantees about what it will do. Herbal and pharmaceutical interventions call for pharmaceutical-level caution: anything with a therapeutic effect has a contraindication profile.

Use this suite to think differently about your symptoms. Use licensed professionals to treat them.

## Attribution

Released under the [MIT License](../../LICENSE), Copyright (c) 2026 Jong Lee.
